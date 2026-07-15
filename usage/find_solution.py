import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from tools.fraction_types import Fraction
from tools.solver import Memo, create_key, fill_memo
from tools.write_expression import write_expression

def find_solution(
    nums: list[Fraction],
    target: Fraction,
    additive_memo: Memo,
    multiplicative_memo: Memo,
) -> str | None:
    """
    Given a list of numbers and a target, returns an expression that achieves the target from the numbers in nums, or None if no such expression exists.
    Numbers and target must be non-negative.
    This function should be called with empty memoization dictionaries, which will be filled by this function.
    """

    for num in nums:
        if num.numerator < 0:
            raise ValueError("All numbers must be positive.")
    if target.numerator < 0:
        raise ValueError("Target must be positive.")

    nums = sorted(nums)

    fill_memo(
        nums=nums,
        additive_memo=additive_memo,
        multiplicative_memo=multiplicative_memo,
        mode="additive",
    )
    fill_memo(
        nums=nums,
        additive_memo=additive_memo,
        multiplicative_memo=multiplicative_memo,
        mode="multiplicative",
    )

    for step in additive_memo[create_key(nums)]:
        if step.number == target:
            return write_expression(nums=nums, target=target, additive_memo=additive_memo, multiplicative_memo=multiplicative_memo, mode="additive")

    for step in multiplicative_memo[create_key(nums)]:
        if step.number == target:
            return write_expression(nums=nums, target=target, additive_memo=additive_memo, multiplicative_memo=multiplicative_memo, mode="multiplicative")

    return None

if __name__ == "__main__":
    # example usage
    nums = [Fraction(3, 1), Fraction(3, 1), Fraction(8, 1), Fraction(8, 1)]
    target = Fraction(24, 1)
    additive_memo = {}
    multiplicative_memo = {}
    solution = find_solution(nums, target, additive_memo, multiplicative_memo)
    print(solution)