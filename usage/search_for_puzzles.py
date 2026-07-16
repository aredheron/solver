import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from tools.fraction_types import Fraction
from find_solution import find_solution
from tools.check_uniqueness import solution_uniqueness

from itertools import combinations_with_replacement
import json
from tqdm import tqdm

def search_for_puzzles(
    min_number: int,
    max_number: int,
    num_numbers: int,
    target: int,
    require_uniqueness: bool,
) -> None:
    """
    Given a range of numbers, a size, and a target, finds all puzzles (sets of numbers within the range and given size that can achieve the target using addition, subtraction, multiplication, and division).
    If require_uniqueness is True, only puzzles with a unique solution will be returned, as an optional way to heuristically filter for difficult puzzles.
    """

    additive_memo = {}
    multiplicative_memo = {}

    solutions = {}

    hands = list(combinations_with_replacement(range(min_number, max_number + 1), num_numbers))
    num_hands = 0

    for ind in tqdm(range(len(hands)), desc="Searching for puzzles", unit="candidates"):
        num_hands += 1
        nums_int = hands[ind]
        nums = [Fraction(num, 1) for num in nums_int]
        solution = find_solution(nums, Fraction(target, 1), additive_memo, multiplicative_memo)
        if solution is not None:
            if (not require_uniqueness) or solution_uniqueness(nums, Fraction(target, 1), additive_memo, multiplicative_memo, None):
                solutions[" ".join(str(num) for num in nums_int)] = solution

    unique_modifier = " uniquely" if require_uniqueness else ""
    print(f"Of the {num_hands} sets of starting numbers searched, {len(solutions)} form a puzzle in which {target} can be reached{unique_modifier}.")

    file_name = f"data/solutions_{min_number}_{max_number}_{num_numbers}_{target}{'_unique' if require_uniqueness else ''}.json"
    os.makedirs("data", exist_ok=True)
    with open(file_name, "w") as f:
        json.dump(solutions, f)

if __name__ == "__main__":
    # example usage
    search_for_puzzles(
        min_number=1,
        max_number=13,
        num_numbers=5,
        target=107,
        require_uniqueness=True,
    )