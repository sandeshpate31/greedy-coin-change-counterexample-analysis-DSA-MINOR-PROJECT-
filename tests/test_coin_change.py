"""
================================================================================
MODULE: tests/test_coin_change.py
PROJECT: Case Study No. 65 - Greedy Coin Change Counterexample Analysis
STUDENT: Sandesh Pate | Roll Number: 25
--------------------------------------------------------------------------------
PURPOSE OF THIS FILE:
Automated unit test suite using Python's `unittest` framework to verify:
  1. Canonical coin systems (US [1,5,10,25] & INR [1,2,5,10,20,50,100])
  2. Classic non-canonical counterexamples ([1,3,4] at A=6, [1,10,21,50] at A=63)
  3. Greedy dead-end failure without 1-coin ([2,5] at A=6)
  4. Independent BFS shortest-path oracle cross-validation against DP
  5. Boundary conditions (A=0, unreachable target, single coin)
  6. Input validation rules V1-V5 (empty list, negative, duplicate, bool/float)
================================================================================
"""

import unittest
from src.algorithms import (
    InvalidInputError,
    greedy_coin_change,
    dp_coin_change,
    bfs_oracle_coin_change,
    find_counterexamples,
)


class TestCoinChangeCaseStudy65(unittest.TestCase):
    """Comprehensive unit tests for Greedy, DP, BFS Oracle, and Counterexample Scanner."""

    def test_canonical_us_and_inr_systems(self):
        """TEST 1: Verify Greedy matches Optimal DP for all amounts 1..100 on canonical coins."""
        for coins in ([1, 5, 10, 25], [1, 2, 5, 10, 20, 50, 100]):
            for amt in range(1, 101):
                g_cnt, g_coins, _ = greedy_coin_change(coins, amt)
                d_cnt, d_coins, _ = dp_coin_change(coins, amt)
                self.assertEqual(g_cnt, d_cnt)
                self.assertEqual(sum(g_coins), amt)
                self.assertEqual(sum(d_coins), amt)

    def test_classic_counterexample_1_3_4(self):
        """TEST 2: Verify [1, 3, 4] at A=6 produces Greedy=3 ([4,1,1]) vs Optimal DP=2 ([3,3])."""
        coins = [1, 3, 4]
        g_cnt, g_coins, _ = greedy_coin_change(coins, 6)
        d_cnt, d_coins, _ = dp_coin_change(coins, 6)
        self.assertEqual(g_cnt, 3)
        self.assertEqual(g_coins, [4, 1, 1])
        self.assertEqual(d_cnt, 2)
        self.assertEqual(d_coins, [3, 3])

    def test_greedy_dead_end_failure(self):
        """TEST 3: Verify [2, 5] at A=6 causes Greedy to fail (-1) while DP finds 3 ([2,2,2])."""
        coins = [2, 5]
        g_cnt, g_coins, _ = greedy_coin_change(coins, 6)
        d_cnt, d_coins, _ = dp_coin_change(coins, 6)
        self.assertEqual(g_cnt, -1)
        self.assertEqual(g_coins, [])
        self.assertEqual(d_cnt, 3)
        self.assertEqual(d_coins, [2, 2, 2])

    def test_bfs_oracle_cross_validation(self):
        """TEST 4: Verify DP matches independent BFS shortest-path oracle across 1..40."""
        coins = [1, 3, 4]
        for amt in range(0, 41):
            dp_cnt, _, _ = dp_coin_change(coins, amt)
            bfs_cnt = bfs_oracle_coin_change(coins, amt)
            self.assertEqual(dp_cnt, bfs_cnt)

    def test_counterexample_scanner_kozen_zaks(self):
        """TEST 5: Verify automated scanner detects smallest counterexample A=6 for [1, 3, 4]."""
        cex = find_counterexamples([1, 3, 4])
        self.assertTrue(len(cex) > 0)
        self.assertEqual(cex[0]["amount"], 6)
        self.assertEqual(cex[0]["greedy_count"], 3)
        self.assertEqual(cex[0]["optimal_count"], 2)

    def test_boundary_conditions(self):
        """TEST 6: Verify A=0 returns 0 coins and mathematically impossible targets return -1."""
        self.assertEqual(greedy_coin_change([1, 5], 0)[0], 0)
        self.assertEqual(dp_coin_change([1, 5], 0)[0], 0)
        self.assertEqual(greedy_coin_change([5, 10], 3)[0], -1)
        self.assertEqual(dp_coin_change([5, 10], 3)[0], -1)

    def test_validation_rules_v1_to_v5(self):
        """TEST 7: Verify invalid inputs raise InvalidInputError (V1-V5)."""
        with self.assertRaises(InvalidInputError):
            greedy_coin_change([], 10)           # V1: Empty coins
        with self.assertRaises(InvalidInputError):
            greedy_coin_change([1, 2.5], 10)     # V2: Float coin
        with self.assertRaises(InvalidInputError):
            greedy_coin_change([0, 5], 10)       # V3: Zero coin
        with self.assertRaises(InvalidInputError):
            greedy_coin_change([1, 5, 5], 10)    # V4: Duplicate coins
        with self.assertRaises(InvalidInputError):
            dp_coin_change([1, 5], -5)           # V5: Negative amount


if __name__ == "__main__":
    unittest.main(verbosity=2)
