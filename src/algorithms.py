"""
================================================================================
MODULE: src/algorithms.py
PROJECT: Case Study No. 65 - Greedy Coin Change Counterexample Analysis
STUDENT: Sandesh Pate | Roll Number: 25
PROGRAM: MCA (2026-2028) - Generative AI & AI/ML
COURSE: Data Structures and Algorithm | School of Future Tech, ITM Skills University
--------------------------------------------------------------------------------
PURPOSE OF THIS FILE:
Implements the core algorithmic models required by Case Study 65:
  1. validate_inputs()        -> Enforces validation rules V1-V5 & correctness checks
  2. greedy_coin_change()     -> Primary Greedy Heuristic (O(n log n) time, O(n) space)
  3. dp_coin_change()         -> Bottom-Up Dynamic Programming Optimal Baseline (O(A*n) time, O(A) space)
  4. bfs_oracle_coin_change() -> Independent BFS Shortest-Path Oracle for small amounts
  5. find_counterexamples()   -> Automated Scanner using Kozen-Zaks bound to find counterexamples
================================================================================
"""

from collections import deque
from typing import List, Tuple, Dict, Any


class InvalidInputError(ValueError):
    """Custom exception raised when input violates Case Study 65 rules (V1-V5)."""
    pass


def validate_inputs(coins: List[int], amount: int) -> List[int]:
    """
    FUNCTION: validate_inputs(coins, amount)
    WORKING:
      Checks all 5 formal validation rules before any algorithm executes:
        - V1: Denomination list must not be empty.
        - V2: Every denomination must be a strict integer (rejects bool/float/str).
        - V3: Every denomination must be strictly positive (> 0).
        - V4: All denominations must be distinct (no duplicates).
        - V5: Target amount must be an integer within [0, 1,000,000].
    RETURNS:
      A clean, sorted list of valid denominations in ascending order.
    """
    # V1: Check non-empty list/sequence
    if not isinstance(coins, (list, tuple)) or len(coins) == 0:
        raise InvalidInputError("V1 Violation: Coin denominations list must be non-empty.")

    # V2 & V3: Check every coin is a strict int (not bool) and > 0
    for c in coins:
        if isinstance(c, bool) or not isinstance(c, int):
            raise InvalidInputError(f"V2 Violation: Denomination '{c}' must be an integer.")
        if c <= 0:
            raise InvalidInputError(f"V3 Violation: Denomination '{c}' must be strictly positive (> 0).")

    # V4: Ensure all denominations are unique
    if len(set(coins)) != len(coins):
        raise InvalidInputError("V4 Violation: Coin denominations must be distinct (no duplicates).")

    # V5: Ensure target amount is a valid integer in [0, 1_000_000]
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise InvalidInputError("V5 Violation: Target amount must be an integer.")
    if amount < 0 or amount > 1_000_000:
        raise InvalidInputError("V5 Violation: Target amount must be between 0 and 1,000,000.")

    return sorted(coins)


def greedy_coin_change(coins: List[int], amount: int) -> Tuple[int, List[int], int]:
    """
    FUNCTION: greedy_coin_change(coins, amount)
    WORKING (PRIMARY APPROACH - GREEDY HEURISTIC):
      1. Validates inputs using V1-V5.
      2. Sorts denominations in DESCENDING order (largest coin first) -> O(n log n).
      3. Iterates through each coin denomination 'c':
         - Takes as many coins of value 'c' as fit into 'remaining' (remaining // c).
         - Subtracts their total value from 'remaining' (remaining %= c).
         - Maintains Loop Invariant I3: After processing coin 'c', remaining < c.
      4. If remaining == 0, returns (total_coins, list_of_coins_used, primitive_ops).
      5. If remaining > 0 (greedy gets stuck, e.g., coins=[2,5], amount=6), returns (-1, [], ops).
    COMPLEXITY:
      Time: O(n log n) | Auxiliary Space: O(n)
    """
    valid_coins = validate_inputs(coins, amount)

    # Base case: 0 amount requires 0 coins
    if amount == 0:
        return 0, [], 1

    # Step 1: Sort descending so largest coin is tried first
    sorted_coins = sorted(valid_coins, reverse=True)
    ops = len(sorted_coins)  # Count sorting/setup operations
    remaining = amount
    chosen: List[int] = []

    # Step 2: Greedy choice loop
    for coin in sorted_coins:
        ops += 1  # Loop comparison operation
        if remaining >= coin:
            count = remaining // coin         # Maximum coins of this denomination
            chosen.extend([coin] * count)     # Record chosen coins
            remaining -= coin * count         # Update remaining balance (Invariant I3: remaining < coin)
            ops += 2                          # Division and subtraction operations
        if remaining == 0:
            break

    # Step 3: Verify Invariant I1 (Exact sum match) or detect Greedy Dead-End
    if remaining != 0:
        return -1, [], ops

    assert sum(chosen) == amount, "Invariant I1 Failed: Chosen coins do not sum to target amount."
    return len(chosen), chosen, ops


def dp_coin_change(coins: List[int], amount: int) -> Tuple[int, List[int], int]:
    """
    FUNCTION: dp_coin_change(coins, amount)
    WORKING (OPTIMAL BASELINE - BOTTOM-UP DYNAMIC PROGRAMMING):
      1. Validates inputs using V1-V5 and sorts denominations in ASCENDING order.
      2. Creates two 1D arrays of size (amount + 1):
         - dp[a]     = minimum number of coins needed to make exact amount 'a' (initialized to INF).
         - parent[a] = last coin denomination used to achieve optimal dp[a].
      3. Base Case: dp[0] = 0 (0 coins needed for amount 0).
      4. Transition (Bellman Optimal Substructure - Invariant I4):
         For every sub-amount a from 1 to amount:
           For every coin c <= a:
             if dp[a - c] + 1 < dp[a]:
                 dp[a] = dp[a - c] + 1
                 parent[a] = c
      5. Backtracks from 'amount' down to 0 via parent[] to reconstruct exact optimal coins.
    COMPLEXITY:
      Time: O(A * n) | Auxiliary Space: O(A)
    """
    valid_coins = validate_inputs(coins, amount)

    if amount == 0:
        return 0, [], 1

    INF = amount + 1
    dp = [INF] * (amount + 1)
    parent = [-1] * (amount + 1)
    dp[0] = 0
    ops = amount + 1  # Table initialization operations

    # Build optimal subproblem solutions bottom-up
    for a in range(1, amount + 1):
        for coin in valid_coins:
            ops += 1
            if coin <= a and dp[a - coin] + 1 < dp[a]:
                dp[a] = dp[a - coin] + 1
                parent[a] = coin
                ops += 1

    # If dp[amount] remained INF, exact change is mathematically impossible
    if dp[amount] == INF:
        return -1, [], ops

    # Reconstruct the optimal coin combination by walking backwards via parent[]
    chosen: List[int] = []
    curr = amount
    while curr > 0:
        c = parent[curr]
        chosen.append(c)
        curr -= c
        ops += 1

    result_coins = sorted(chosen, reverse=True)
    assert sum(result_coins) == amount, "Invariant I1 Failed in DP reconstruction."
    return dp[amount], result_coins, ops


def bfs_oracle_coin_change(coins: List[int], amount: int) -> int:
    """
    FUNCTION: bfs_oracle_coin_change(coins, amount)
    WORKING (INDEPENDENT VALIDATION ORACLE - SHORTEST PATH BFS):
      Models coin change as an unweighted directed graph where nodes are partial sums
      0..amount and edges add one coin denomination 'c'. Breadth-First Search explores
      level-by-level (depth = number of coins), guaranteeing the shortest path (minimum coins)
      independently of Dynamic Programming. Used in tests to cross-verify DP results.
    RETURNS:
      Minimum number of coins (int), or -1 if unreachable.
    """
    valid_coins = validate_inputs(coins, amount)
    if amount == 0:
        return 0

    visited = {0}
    queue = deque([(0, 0)])  # (current_sum, coin_depth)

    while queue:
        curr_sum, depth = queue.popleft()
        for c in valid_coins:
            nxt = curr_sum + c
            if nxt == amount:
                return depth + 1
            if nxt < amount and nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, depth + 1))

    return -1


def compute_kozen_zaks_bound(coins: List[int]) -> int:
    """
    FUNCTION: compute_kozen_zaks_bound(coins)
    WORKING:
      Calculates the upper search limit for finding the smallest counterexample:
      - If 1 is in coins and len >= 2: Kozen-Zaks theorem proves the smallest
        counterexample (if any exists) is strictly less than c[n-2] + c[n-1].
      - Otherwise: uses heuristic bound c[n-2] * c[n-1] (or max_coin * 2 for single coin).
    """
    s = sorted(coins)
    if len(s) == 1:
        return s[0] * 2
    if 1 in s:
        return s[-2] + s[-1]
    return s[-2] * s[-1]


def find_counterexamples(coins: List[int], max_amount: int = None) -> List[Dict[str, Any]]:
    """
    FUNCTION: find_counterexamples(coins, max_amount=None)
    WORKING (AUTOMATED COUNTEREXAMPLE SCANNER):
      1. Validates the coin system.
      2. Sets scan range 1..max_amount (defaults to Kozen-Zaks bound if max_amount is None).
      3. For every integer amount 'amt' in 1..limit:
         - Runs greedy_coin_change(coins, amt) and dp_coin_change(coins, amt).
         - Checks Invariant I2 (dp_count <= greedy_count when both succeed).
         - Whenever greedy_count != dp_count, records a counterexample with failure mode:
             * 'GREEDY_FAILS (Dead-End)' if Greedy returns -1 while DP finds a solution.
             * 'SUBOPTIMAL' if Greedy uses strictly more coins than DP.
    RETURNS:
      List of dictionaries detailing every counterexample amount found.
    """
    valid_coins = validate_inputs(coins, 1)
    limit = max_amount if max_amount is not None else compute_kozen_zaks_bound(valid_coins)
    validate_inputs(valid_coins, limit)

    counterexamples: List[Dict[str, Any]] = []
    for amt in range(1, limit + 1):
        g_count, g_coins, _ = greedy_coin_change(valid_coins, amt)
        d_count, d_coins, _ = dp_coin_change(valid_coins, amt)

        # Invariant I2 check: Optimal DP count can never exceed a valid Greedy count
        if g_count != -1 and d_count != -1:
            assert d_count <= g_count, f"Invariant I2 Violated at amount {amt}!"

        if g_count != d_count:
            failure_type = (
                "GREEDY_FAILS (No Solution Found)"
                if g_count == -1
                else f"SUBOPTIMAL (+{g_count - d_count} extra coins)"
            )
            counterexamples.append({
                "amount": amt,
                "greedy_count": g_count,
                "greedy_coins": g_coins,
                "optimal_count": d_count,
                "optimal_coins": d_coins,
                "extra_coins": (g_count - d_count) if g_count != -1 else None,
                "type": failure_type,
            })

    return counterexamples
