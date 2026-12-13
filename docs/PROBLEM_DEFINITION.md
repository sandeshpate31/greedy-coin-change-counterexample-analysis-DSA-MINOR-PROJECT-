# Problem Definition - Case Study No. 65: Greedy Coin Change Counterexample Analysis

**Topic:** Greedy choice, algorithm validation
**Problem statement (from the brief):** A payment system uses denominations and investigates when a greedy
coin-selection rule succeeds or fails compared with an optimal solution.

## Input
* `coins` - list of `n` denominations (integers). Order is arbitrary; the program sorts them.
* `amount` - integer `A >= 0` to be paid exactly.

## Output
* Greedy answer: coins used, number of coins (or "stuck" with the leftover amount).
* Optimal answer (DP): coins used, minimum number of coins (or "impossible").
* Status: `OPTIMAL`, `SUBOPTIMAL` (greedy uses more coins), `GREEDY_FAILS` (greedy gets stuck although a solution exists), `INFEASIBLE`.
* For a coin system: *canonical?* (greedy optimal for every amount) and the smallest counterexample.

## Constraints
* `1 <= n`, every denomination is a positive integer and all denominations are distinct.
* `0 <= A <= 1,000,000` (keeps the DP table `O(A)` memory bounded).
* Unlimited supply of every denomination.

## Validation rules (rejected with `InvalidInputError`)
* V1 denominations list must be non-empty
* V2 every denomination must be an integer (bool / float / str rejected)
* V3 every denomination must be strictly positive
* V4 denominations must be distinct
* V5 amount must be an integer in `[0, 1,000,000]`

## Assumptions
* Coins are interchangeable and unlimited; only the **number of coins** is minimised.
* The Kozen-Zaks bound (smallest counterexample `< c[n-1] + c[n]`) is used when `1` is a denomination.
  Without a `1` coin the bound does not apply, so the search runs to `c[n-1] * c[n]` (documented heuristic).
* Timings are measured on one machine, one Python interpreter, garbage collector disabled during timing, median of 7 repeats after one warm-up.

## Correctness invariants (checked at runtime and in tests)
| ID | Invariant |
|----|-----------|
| I1 | Sum of `denomination x count` equals the amount for every feasible answer |
| I2 | Optimal count <= greedy count; if greedy is feasible then the amount is feasible |
| I3 | After greedy handles coin `c`, the remainder is `< c` (loop invariant) |
| I4 | DP optimal substructure: `dp[0]=0` and `dp[a] <= dp[a-c] + 1` |
| I5 | Greedy uses only valid denominations with positive counts |
