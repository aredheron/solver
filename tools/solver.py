from typing import Literal
from more_itertools import set_partitions
from itertools import product

from .fraction_types import Fraction, FrozenFraction

def create_key(nums: list[Fraction]) -> tuple[FrozenFraction, ...]:
    """
    Create a key for a state (list of numbers), to be used in the memoization dictionary.
    The numbers in the state are sorted in order to avoid trivial duplicate states.
    """
    return tuple(sorted([FrozenFraction(num.numerator, num.denominator) for num in nums]))

Mode = Literal["additive", "multiplicative"]

class Step:
    """
    Represents a single step in a potential solution (adding/subtracting or multiplying/dividing a set of numbers to achieve a number)
    """
    number: Fraction # the number achieved
    operation_type: Mode # "additive" or "multiplicative"
    constituents: list[Fraction] # addends or multiplicands used to achieve the number
    inverted: list[bool] # indicate whether each multiplication is inverted (subtracted instead of added, or divided instead of multiplied)
    ingredients: list[list[Fraction]] # the original numbers used to achieve each constituent (used in combination with the full Memo to recursively write the expression)

    def __init__(self, number: Fraction, operation_type: Literal["additive", "multiplicative"], constituents: list[Fraction], inverted: list[bool], ingredients: list[list[Fraction]]):
        self.number = number
        self.operation_type = operation_type
        self.constituents = constituents
        self.inverted = inverted
        self.ingredients = ingredients

def set_partitions_dedup(nums: list[Fraction]):
    seen = set()
    for partition in set_partitions(nums):
        sorted_partition = tuple(sorted(tuple(sorted(group)) for group in partition))
        if sorted_partition not in seen:
            seen.add(sorted_partition)
            yield partition

# memoization dictionary which maps achieved states to the steps used to achieve each number in the state
Memo = dict[tuple[FrozenFraction, ...], set[Step]]


def fill_memo(
    nums: list[Fraction],
    additive_memo: Memo,
    multiplicative_memo: Memo,
    mode: Mode,
) -> None:
    if mode == "additive":
        mode_memo = additive_memo
        other_memo = multiplicative_memo
        other_mode = "multiplicative"
        identity = Fraction(0, 1)
    else:
        mode_memo = multiplicative_memo
        other_memo = additive_memo
        other_mode = "additive"
        identity = Fraction(1, 1)
    
    key = create_key(nums)
    if key in mode_memo:
        # this state is already in the memo
        return
    
    
    mode_memo[key] = set()
    for partition in set_partitions_dedup(nums):
        # We partition the numbers into groups. Each possible partition corresponds to solutions where we obtain one number from each part, then add/subract or multiply/divide these numbers depending on the mode.
        num_parts = len(partition)
        if num_parts == 1:
            # Is there is only one part, this decomposition is trivial so it does not need to be considered.
            continue
        constituents = []
        for part in partition:
            # We use the memo for the other mode to determine numbers that can be obained from each part.
            if len(part) == 1:
                constituents.append(part)
            else:
                fill_memo(
                    nums=part,
                    additive_memo=additive_memo,
                    multiplicative_memo=multiplicative_memo,
                    mode=other_mode,
                )
                constituents.append([step.number for step in other_memo[create_key(part)]])
        
        # Now we find all ways to add/subtract of multiply/divide (depending on the mode) the numbers obtained from each part to get the final number.
        for combination in product(*constituents):
            for inverted in product([False, True], repeat=num_parts):
                if mode == "multiplicative":
                    if all(inverted):
                        continue
                    if any(inverted[i] and combination[i].numerator == 0 for i in range(num_parts)):
                        continue
                current = identity
                for i in range(0, num_parts):
                    if inverted[i]:
                        if mode == "multiplicative":
                            current /= combination[i]
                        else:
                            current -= combination[i]
                    else:
                        if mode == "multiplicative":
                            current *= combination[i]
                        else:
                            current += combination[i]
                if mode == "additive" and current.numerator < 0:
                    # Any reachable non-negative target can be reached without negative intermediate values.
                    # For example, instead of doing (1 - 2 - 3) * (1 - 3) = 8, we can do (2 + 3 - 1) * (3 - 1) = 8. For a general argument see the README.
                    # Filtering out negative intermediate values decreases the search space and helps us account for "trivial" duplicate solutions.
                    continue
                step = Step(
                    number=current,
                    operation_type=mode,
                    constituents=list(combination),
                    inverted=list(inverted),
                    ingredients=partition,
                )
                mode_memo[key].add(step)