"""
================================================================================
MODULE: src/cli.py
PROJECT: Case Study No. 65 - Greedy Coin Change Counterexample Analysis
STUDENT: Sandesh Pate | Roll Number: 25
PROGRAM: MCA (2026-2028) - Generative AI & AI/ML
COURSE: Data Structures and Algorithm | School of Future Tech, ITM Skills University
--------------------------------------------------------------------------------
PURPOSE OF THIS FILE:
Provides a clean, ANSI-formatted Terminal User Interface (CLI) with both:
  1. Automated Demonstration Mode (`python3 -m src.cli --demo`)
  2. Interactive Menu Mode (`python3 -m src.cli`)
Functions inside this module:
  - banner()                  -> Displays formatted project & student header
  - parse_coins_input()       -> Safely parses comma/bracket/space-separated coins
  - parse_positive_int()      -> Safely parses integer input with optional default
  - print_table()             -> Renders aligned ASCII tables in the terminal
  - run_demo_scenarios()      -> Evaluates 5 canonical, non-canonical & failure cases
  - run_benchmark()           -> Measures runtime (us), primitive ops & peak memory (B)
  - run_counterexample_scanner() -> Scans [1, 3, 4] and displays exact counterexamples
  - interactive_mode()        -> Menu loop (Options 1 to 5) for live viva testing
================================================================================
"""

import re
import sys
import time
import tracemalloc
from typing import List
from src.algorithms import (
    InvalidInputError,
    greedy_coin_change,
    dp_coin_change,
    find_counterexamples,
    compute_kozen_zaks_bound,
)

# ANSI color codes for clean terminal formatting
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BLUE = "\033[94m"
BOLD = "\033[1m"
RESET = "\033[0m"


def banner() -> None:
    """
    FUNCTION: banner()
    WORKING: Prints the institutional header and student metadata banner in the terminal.
    """
    print(f"{CYAN}{BOLD}" + "=" * 84)
    print("  ITM SKILLS UNIVERSITY | SCHOOL OF FUTURE TECH | MCA (2026-2028)")
    print("  COURSE: DATA STRUCTURES AND ALGORITHM | CASE STUDY NO. 65")
    print("  PROJECT: GREEDY COIN CHANGE COUNTEREXAMPLE ANALYSIS")
    print("  STUDENT: SANDESH PATE | ROLL NUMBER: 25")
    print("=" * 84 + f"{RESET}\n")


def parse_coins_input(raw: str) -> List[int]:
    """
    FUNCTION: parse_coins_input(raw)
    WORKING:
      Extracts integer coin values from user strings regardless of brackets or delimiters
      (e.g., '[1, 5, 10, 25]' or '1, 5, 10, 25' or '1 5 10 25').
      Rejects empty inputs, negative/zero numbers, or duplicate denominations.
    """
    nums = re.findall(r"-?\d+", raw)
    if not nums:
        raise InvalidInputError("No coin denominations entered. Example: 1, 3, 4")
    coins = [int(n) for n in nums]
    if any(c <= 0 for c in coins):
        raise InvalidInputError("All coin denominations must be positive integers (> 0).")
    if len(set(coins)) != len(coins):
        raise InvalidInputError("Duplicate coin denominations are not allowed.")
    return sorted(coins)


def parse_positive_int(raw: str, default: int = None) -> int:
    """
    FUNCTION: parse_positive_int(raw, default=None)
    WORKING:
      Extracts a positive integer from user input. If input is blank and a default
      value is provided, returns the default value cleanly.
    """
    cleaned = raw.strip()
    if not cleaned and default is not None:
        return default
    nums = re.findall(r"-?\d+", cleaned)
    if not nums:
        raise InvalidInputError("Please enter a valid positive integer.")
    val = int(nums[0])
    if val <= 0:
        raise InvalidInputError("Value must be strictly greater than 0.")
    return val


def print_table(headers: List[str], rows: List[List[object]]) -> None:
    """
    FUNCTION: print_table(headers, rows)
    WORKING:
      Dynamically computes column widths and prints a bordered, aligned ASCII table.
    """
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, val in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(val)))

    sep = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"
    header_str = (
        "|"
        + "|".join(f" {BOLD}{CYAN}{h.ljust(col_widths[i])}{RESET} " for i, h in enumerate(headers))
        + "|"
    )

    print(sep)
    print(header_str)
    print(sep)
    for row in rows:
        row_str = "|" + "|".join(f" {str(val).ljust(col_widths[i])} " for i, val in enumerate(row)) + "|"
        print(row_str)
    print(sep + "\n")


def run_demo_scenarios() -> None:
    """
    FUNCTION: run_demo_scenarios()
    WORKING:
      Runs 5 benchmark scenarios demonstrating:
        1. Canonical US system [1, 5, 10, 25] -> Greedy matches DP
        2. Classic non-canonical [1, 3, 4], Amt=6 -> Greedy uses 3 coins vs DP 2 coins
        3. Custom non-canonical [1, 2, 5, 7, 10], Amt=14 -> Greedy uses 3 coins vs DP 2 coins
        4. Greedy dead-end [2, 5], Amt=6 -> Greedy fails (-1) while DP succeeds ([2, 2, 2])
        5. Large gap coins [1, 10, 21, 50], Amt=63 -> Greedy uses 5 coins vs DP 3 coins
    """
    print(f"{BLUE}{BOLD}[1] SCENARIO-SPECIFIC COUNTEREXAMPLE & CANONICAL CHECKS{RESET}")
    scenarios = [
        ("Canonical US Coins", [1, 5, 10, 25], 63),
        ("Classic Non-Canonical", [1, 3, 4], 6),
        ("Custom Non-Canonical", [1, 2, 5, 7, 10], 14),
        ("Greedy Dead-End Failure", [2, 5], 6),
        ("Large Gap Denominations", [1, 10, 21, 50], 63),
    ]

    rows = []
    for name, coins, amt in scenarios:
        g_cnt, g_list, _ = greedy_coin_change(coins, amt)
        d_cnt, d_list, _ = dp_coin_change(coins, amt)
        if g_cnt == d_cnt and g_cnt != -1:
            status = "OPTIMAL MATCH"
        elif g_cnt == -1:
            status = "GREEDY FAILED"
        else:
            status = f"SUBOPTIMAL (+{g_cnt - d_cnt})"

        rows.append([
            name,
            str(coins),
            amt,
            f"{g_cnt} {g_list}" if g_cnt != -1 else "FAIL (-1)",
            f"{d_cnt} {d_list}",
            status,
        ])

    print_table(
        ["Scenario", "Denominations", "Amt", "Greedy Output", "DP Optimal", "Verdict"],
        rows,
    )


def run_benchmark() -> None:
    """
    FUNCTION: run_benchmark()
    WORKING:
      Benchmarks Greedy vs Dynamic Programming across scaling amounts N = [10, 100, 500, 2000, 5000]
      on coin system [1, 3, 4, 15, 21]. Records:
        - Mean execution time in microseconds (us) over 50 runs
        - Primitive operation count
        - Peak auxiliary memory allocation in bytes using Python's tracemalloc
    """
    print(f"{BLUE}{BOLD}[2] MULTI-INPUT PERFORMANCE BENCHMARK (NON-CANONICAL [1, 3, 4, 15, 21]){RESET}")
    coins = [1, 3, 4, 15, 21]
    amounts = [10, 100, 500, 2000, 5000]
    rows = []

    for amt in amounts:
        # Measure Greedy runtime and memory
        tracemalloc.start()
        t0 = time.perf_counter()
        for _ in range(50):
            g_cnt, _, g_ops = greedy_coin_change(coins, amt)
        g_time = ((time.perf_counter() - t0) / 50) * 1e6
        _, g_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        # Measure DP runtime and memory
        tracemalloc.start()
        t0 = time.perf_counter()
        for _ in range(50):
            d_cnt, _, d_ops = dp_coin_change(coins, amt)
        d_time = ((time.perf_counter() - t0) / 50) * 1e6
        _, d_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        rows.append([
            amt,
            f"{g_cnt} vs {d_cnt}",
            f"{g_time:.2f} us",
            f"{d_time:.2f} us",
            f"{g_ops} vs {d_ops}",
            f"{g_peak} B vs {d_peak} B",
        ])

    print_table(
        ["Amount (N)", "Coins (G vs DP)", "Greedy Time", "DP Time", "Ops (G vs DP)", "Peak Mem (G vs DP)"],
        rows,
    )


def run_counterexample_scanner() -> None:
    """
    FUNCTION: run_counterexample_scanner()
    WORKING:
      Scans amounts 1..20 on coin system [1, 3, 4] and prints all amounts where
      Greedy fails to achieve the optimal minimum coin count.
    """
    print(f"{BLUE}{BOLD}[3] AUTOMATED COUNTEREXAMPLE SCANNER FOR [1, 3, 4] (RANGE 1..20){RESET}")
    cex = find_counterexamples([1, 3, 4], max_amount=20)
    rows = [
        [
            item["amount"],
            f"{item['greedy_count']} coins -> {item['greedy_coins']}",
            f"{item['optimal_count']} coins -> {item['optimal_coins']}",
            item["type"],
        ]
        for item in cex
    ]
    print_table(["Amount", "Greedy Selection", "DP Optimal Selection", "Failure Mode"], rows)


def interactive_mode() -> None:
    """
    FUNCTION: interactive_mode()
    WORKING:
      Displays an interactive 5-option CLI menu allowing the user or examiner to test
      predefined scenarios, run benchmarks, scan custom coin systems, or compare algorithms
      on a specific target amount.
    """
    while True:
        print(f"{YELLOW}{BOLD}INTERACTIVE MENU:{RESET}")
        print("  1. Run Predefined Counterexample & Canonical Scenarios")
        print("  2. Run Multi-Size Complexity Benchmark")
        print("  3. Scan Custom Coin System for Counterexamples")
        print("  4. Test Specific Coin System & Target Amount")
        print("  5. Exit")
        choice = input(f"{CYAN}Select option [1-5]: {RESET}").strip()
        print()

        try:
            if choice == "1":
                run_demo_scenarios()
            elif choice == "2":
                run_benchmark()
            elif choice == "3":
                raw = input("Enter coin denominations (e.g. 1,3,4 or [1,3,4]): ")
                coins = parse_coins_input(raw)
                default_bound = compute_kozen_zaks_bound(coins)
                max_raw = input(f"Enter max amount to scan [Press Enter for Kozen-Zaks bound {default_bound}]: ")
                max_a = parse_positive_int(max_raw, default=default_bound)
                cex = find_counterexamples(coins, max_a)
                if not cex:
                    print(
                        f"{GREEN}No counterexamples found for {coins} up to {max_a} "
                        f"(Canonical in range 1..{max_a}).{RESET}\n"
                    )
                else:
                    rows = [
                        [
                            c["amount"],
                            f"{c['greedy_count']} {c['greedy_coins']}" if c["greedy_count"] != -1 else "FAIL (-1)",
                            f"{c['optimal_count']} {c['optimal_coins']}",
                            c["type"],
                        ]
                        for c in cex
                    ]
                    print_table(["Amount", "Greedy", "DP Optimal", "Failure Type"], rows)
            elif choice == "4":
                raw = input("Enter coin denominations (e.g. 1,10,21,50 or [1,10,21,50]): ")
                coins = parse_coins_input(raw)
                amt_raw = input("Enter target amount (e.g. 63): ")
                amt = parse_positive_int(amt_raw)
                g_cnt, g_list, g_ops = greedy_coin_change(coins, amt)
                d_cnt, d_list, d_ops = dp_coin_change(coins, amt)
                print_table(
                    ["Algorithm", "Coin Count", "Coins Selected", "Operations"],
                    [
                        ["Greedy Heuristic", g_cnt, str(g_list), g_ops],
                        ["Dynamic Programming", d_cnt, str(d_list), d_ops],
                    ],
                )
            elif choice == "5":
                print(f"{GREEN}Exiting Case Study 65 Analyzer. Goodbye!{RESET}")
                break
            else:
                print(f"{RED}Invalid choice '{choice}'. Please enter 1, 2, 3, 4, or 5.{RESET}\n")
        except (ValueError, InvalidInputError) as err:
            print(f"{RED}Input Error: {err}{RESET}\n")


if __name__ == "__main__":
    banner()
    args_lower = [a.lower() for a in sys.argv[1:]]
    if "--demo" in args_lower or "-d" in args_lower:
        run_demo_scenarios()
        run_benchmark()
        run_counterexample_scanner()
    else:
        interactive_mode()
