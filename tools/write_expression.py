from .fraction_types import Fraction
from .solver import Memo, create_key, Mode

def write_expression(nums: list[Fraction], target: Fraction, additive_memo: Memo, multiplicative_memo: Memo, mode: Mode) -> str:
    """
    Given a filled memoization dictionary and a target, returns the expression that achieves the target from the numbers in nums.
    Raises an error if no such expression can be found in the memoization dictionary.
    """
    if len(nums) == 1:
        if target.denominator == 1:
            return str(target.numerator)
        else:
            return f"({str(target)})"

    mode_memo = additive_memo if mode == "additive" else multiplicative_memo
    other_mode: Mode = "multiplicative" if mode == "additive" else "additive"
    pos_op = " + " if mode == "additive" else " * "
    neg_op = " - " if mode == "additive" else " / "

    for step in mode_memo[create_key(nums)]:
        if step.number == target:
            pos_parts = []
            neg_parts = []
            for i in range(len(step.constituents)):
                expr = write_expression(
                    nums=step.ingredients[i],
                    target=step.constituents[i],
                    additive_memo=additive_memo,
                    multiplicative_memo=multiplicative_memo,
                    mode=other_mode,
                )
                if mode == "multiplicative" and len(step.ingredients[i]) > 1:
                    expr = f"({expr})"
                if step.inverted[i]:
                    neg_parts.append(expr)
                else:
                    pos_parts.append(expr)
            result = pos_op.join(pos_parts)
            if neg_parts:
                result += neg_op + neg_op.join(neg_parts)
            return result

    raise ValueError(f"Could not find expression for {target} from {nums} in mode {mode}.")