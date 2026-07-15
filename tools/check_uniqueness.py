from .fraction_types import Fraction
from .solver import Memo, create_key, Mode

def solution_uniqueness(nums: list[Fraction], target: Fraction, additive_memo: Memo, multiplicative_memo: Memo, mode: Mode | None) -> bool:
    """
    Recursive function which, given filled memoization dictionaries and a target, returns True if the dictionaries offer a unique solution and False otherwise.
    Should be called with mode=None to check for uniqueness across both additive and multiplicative modes.
    """

    if len(nums) == 1:
        return True

    if mode is not None:
        mode_memo = additive_memo if mode == "additive" else multiplicative_memo
        other_mode: Mode = "multiplicative" if mode == "additive" else "additive"

        steps = [step for step in mode_memo[create_key(nums)] if step.number == target]
        if len(steps) != 1:
            return False
        step = steps[0]
        for i in range(len(step.constituents)):
            if not solution_uniqueness(step.ingredients[i], step.constituents[i], additive_memo, multiplicative_memo, other_mode):
                return False
        return True

    steps_additive = [step for step in additive_memo[create_key(nums)] if step.number == target]
    steps_multiplicative = [step for step in multiplicative_memo[create_key(nums)] if step.number == target]

    if len(steps_additive) == 1 and len(steps_multiplicative) == 0:
        return solution_uniqueness(nums, target, additive_memo, multiplicative_memo, "additive")
    elif len(steps_additive) == 0 and len(steps_multiplicative) == 1:
        return solution_uniqueness(nums, target, additive_memo, multiplicative_memo, "multiplicative")
    return False