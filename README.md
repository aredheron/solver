# Arithmetic Expression Solver

Given a set of positive integers and a non-negative target, this solver finds arithmetic expressions using `+`, `-`, `*`, `/` that achieve the target. For example, given the numbers `3, 3, 8, 8` and the target `24`, it finds the expression `8 / (3 - 8 / 3) = 24`.

## How it works

### Alternating additive and multiplicative decomposition

Any arithmetic expression using `+`, `-`, `*`, `/` can be decomposed into a tree that alternates between **additive** layers (adding and subtracting terms) and **multiplicative** layers (multiplying and dividing factors). For example:

```
(2 + 3) * 4 - 1 * (5 - 6)
```

At the top level, this is an additive expression: it adds `(2 + 3) * 4` and subtracts `1 * (5 - 6)`. Each of those terms is a multiplicative expression. The factors within each multiplicative expression are themselves additive expressions (like `2 + 3` and `5 - 6`), and so on.

The solver exploits this structure by recursively searching over all **set partitions** of the input numbers. In additive mode, it partitions the numbers into groups, obtains a value from each group using multiplicative mode, then tries all ways of adding and subtracting those values. In multiplicative mode, it does the same with multiplication and division. The two modes alternate as the recursion deepens.

This approach finds all distinct expressions up to trivial equivalence. The laws of arithmetic that create trivially equivalent expressions are:

- **Commutativity** of `+` and `*`: handled by sorting numbers within each state, so `a + b` and `b + a` are not explored separately.
- **Associativity** of `+` and `*`: handled by considering all set partitions, so `(a + b) + c` and `a + (b + c)` are both captured as partitions into groups `{a, b}, {c}` vs `{a}, {b, c}`, without duplicating the flat form `a + b + c` (which is a three-way partition `{a}, {b}, {c}`).
- **Interaction between levels**: since every `+`/`-` expression factors through the multiplicative level and every `*`/`/` expression factors through the additive level, the tree structure inherently separates these operations and avoids redundant nesting like `(a + b) + (c + d)` when `a + b + c + d` suffices.

### Filtering out negative additive intermediates

The solver skips any additive step that produces a negative intermediate value (see `solver.py`, line 109). This is justified because **any expression achieving a non-negative target using positive inputs can be rewritten so that all additive intermediate values are non-negative**, without changing the target value. This reduces the search space and eliminates a class of trivially equivalent expressions (e.g. `(1 - 2 - 3) * (1 - 3) = 8` is equivalent to `(2 + 3 - 1) * (3 - 1) = 8`).

**Argument.** Consider the expression tree alternating between additive and multiplicative nodes, with positive integers at the leaves. Suppose some additive node A has a negative value. A's parent is a multiplicative node M, and M's parent is an additive node P (or the root).

Negate A by flipping all `±` signs within it: A's value changes from `v` to `-v > 0`. This changes the sign of M's value (since one of its factors changed sign). To compensate, flip the `±` of M's contribution in P: the contribution changes from `s * M` to `(-s) * (-M) = s * M`, leaving P's value unchanged.

If multiple additive children of the same multiplicative node M are negated, each contributes a factor of `-1` to M. The combined sign change to M is `(-1)^k`. In P, M's sign is flipped `k` times, contributing `(-1)^k`. The net effect is `(-1)^(2k) = 1` — P's value is preserved.

Processing all negative additive nodes bottom-up, each fix preserves all additive node values above it. The top-level value `T >= 0` is unchanged by construction. After processing, all additive nodes produce non-negative values. ∎

### Checking uniqueness

The `check_uniqueness` module determines whether a given target has a **unique** solution from the input numbers. It walks the memoization tables and verifies that at each level, there is exactly one decomposition step that produces the required value. This is useful for puzzle generation — puzzles with a unique solution are generally considered more interesting.

### Writing expressions

The `write_expression` module converts a solution from the memoization tables back into a human-readable string. It recursively traverses the stored decomposition steps, building up the expression with appropriate operators and parentheses.

## Setup

```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Finding a solution for specific numbers

`usage/find_solution.py` takes a list of numbers and a target, and prints an expression achieving the target (if one exists).

```
python usage/find_solution.py
```

The example in the script solves `3, 3, 8, 8 → 24`, outputting `8 / (3 - 8 / 3)`. Edit the `nums` and `target` variables in the `__main__` block to try different inputs.

### Searching for puzzles

`usage/search_for_puzzles.py` searches over all combinations of numbers in a given range and size, finding sets that can reach a target. Results are saved to a JSON file in `data/`.

```
python usage/search_for_puzzles.py
```

The example in the script searches for 5-number sets drawn from 1–13 that can uniquely reach 107. Set `require_uniqueness=False` to find all solvable sets regardless of uniqueness.
