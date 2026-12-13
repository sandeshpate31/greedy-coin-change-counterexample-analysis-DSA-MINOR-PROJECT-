# Case Study No. 65: Greedy Coin Change Counterexample Analysis

**Student Name:** Sandesh Pate  
**Roll Number:** 25  
**Program:** MCA (2026–2028) – Generative AI & AI/ML  
**Course:** Data Structures and Algorithm  
**Institution:** School of Future Tech, ITM Skills University  

---

## 1. Project Overview
This project implements a complete algorithmic investigation and empirical benchmark for **Case Study No. 65: Greedy Coin Change Counterexample Analysis** (Topic: *Greedy choice, algorithm validation*). 

A payment system uses arbitrary coin denominations and investigates when a Greedy coin-selection rule produces an optimal minimum-coin solution (canonical coin systems such as `[1, 5, 10, 25]`) versus when it produces suboptimal coin counts (`[1, 3, 4]` for `N = 6`) or fails completely (`[2, 5]` for `N = 6`) compared to an exact Bottom-Up **Dynamic Programming (DP)** baseline. The toolkit also includes a **BFS Oracle** for independent small-scale verification and a **Counterexample Scanner** using the Kozen–Zaks bound to automatically detect non-canonical coin systems.

---

## 2. Folder Structure
```text
DSA_CaseStudy65_CoinChange_Complete/
├── README.md                                    # Full documentation, CLI guide & visual results
├── src/
│   ├── __init__.py                              # Package initializer
│   ├── algorithms.py                            # Greedy, DP, BFS Oracle & Counterexample Scanner
│   └── cli.py                                   # Clean ANSI-styled Terminal UI & Interactive Runner
├── tests/
│   └── test_coin_change.py                      # Automated unit tests for canonical, counterexample & edge cases
├── benchmarks/
│   ├── benchmark_results.json                   # Measured runtime, operation count & memory logs
│   └── complexity_comparison_chart.png          # Labelled runtime & operation scaling chart
├── graphs/
│   ├── fig1_counterexamples.png                 # Greedy vs DP coin count comparison on counterexamples
│   ├── fig2_noncanonical_study.png              # Non-canonical denomination system study
│   ├── fig3_runtime.png                         # Execution time scaling comparison (Greedy vs DP)
│   └── fig4_operations.png                      # Operation count scaling comparison
├── ScreenShots/
│   ├── 01.png                                   # Terminal CLI & Demo Output
│   ├── 02.png                                   # Canonical vs Non-Canonical Analysis
│   ├── 03.png                                   # Counterexample Scanner Execution
│   ├── 04.png                                   # Interactive Menu Mode
│   ├── 05.png                                   # Benchmark Execution Logs
│   ├── 06.png                                   # Unit Test Suite Execution
│   └── 07.png                                   # Final Summary & Verification
└── docs/
    ├── CaseStudy65_Report_SandeshPate.pdf       # Complete Algorithm Design, Benchmark & Analysis Report (PDF)
    ├── CaseStudy65_Report_SandeshPate.docx      # Editable Word Document Report (.docx)
    ├── CaseStudy65_Presentation_SandeshPate.pdf # 4-Slide Viva Presentation (PDF)
    └── CaseStudy65_Presentation_SandeshPate.pptx# 4-Slide Viva Presentation (PowerPoint)
```

---

## 3. Problem Formalization & Specification

### Input
- `coins`: List of `n` coin denominations (positive integers). Order is arbitrary; the program sorts them automatically.
- `amount`: Integer `A >= 0` to be paid exactly.

### Output
- **Greedy Answer:** Coins used, total number of coins (or `"stuck"` with the leftover remainder amount).
- **Optimal Answer (DP):** Coins used, minimum number of coins (or `"impossible"`).
- **Classification Status:**
  - `OPTIMAL` — Greedy matches the optimal DP coin count.
  - `SUBOPTIMAL` — Greedy finds a valid combination, but uses strictly more coins than DP.
  - `GREEDY_FAILS` — Greedy gets stuck with a remainder even though a valid solution exists.
  - `INFEASIBLE` — No combination of the given denominations can form `amount`.
- **System Canonicality Check:** Determines whether a coin system is *canonical* (Greedy is optimal for all amounts) and identifies the **smallest counterexample** if non-canonical.

### Constraints & Validation Rules (`InvalidInputError`)
- **V1:** Denominations list must be non-empty (`n >= 1`).
- **V2:** Every denomination must be a strict integer (`bool`, `float`, `str` rejected).
- **V3:** Every denomination must be strictly positive (`c > 0`).
- **V4:** All denominations must be distinct.
- **V5:** Target amount must be an integer within `0 <= A <= 1,000,000` (bounds DP table memory to $O(A)$).

### Assumptions
- Coins are interchangeable with unlimited supply; only the **total number of coins** is minimized.
- **Kozen–Zaks Bound:** When `1` is present in `coins`, the smallest counterexample is guaranteed to lie strictly below `c[n-1] + c[n]`. When `1` is absent, the scanner searches up to `c[n-1] * c[n]`.
- Timings are measured on a single machine and Python interpreter with garbage collection disabled during measurement (median of 7 repeats after 1 warm-up run).

### Correctness Invariants (Verified at Runtime & in Unit Tests)
| ID | Invariant Description |
| :--- | :--- |
| **I1** | Sum of `denomination × count` equals `amount` for every feasible solution. |
| **I2** | `optimal_count <= greedy_count`; if Greedy is feasible, then `amount` is guaranteed feasible. |
| **I3** | After Greedy processes coin `c`, the remaining amount is strictly `< c` (loop invariant). |
| **I4** | DP optimal substructure: `dp[0] = 0` and `dp[a] <= dp[a - c] + 1` for all valid `c <= a`. |
| **I5** | Greedy uses only valid input denominations with strictly positive counts. |

---

## 4. Pseudocode & Complexity Analysis

### Primary Approach: `GREEDY-CHANGE(coins, A)`
- **Time Complexity:** $O(n \log n)$ for sorting + $O(n)$ single pass = **$O(n \log n)$**
- **Auxiliary Space:** **$O(n)$**
```text
GREEDY-CHANGE(coins, A)
  validate(coins, A)
  sort coins in descending order             // O(n log n)
  remaining <- A ; used <- empty map
  for each c in coins:                       // n iterations
      if remaining >= c:
          used[c] <- remaining DIV c
          remaining <- remaining MOD c       // invariant I3: remaining < c
  if remaining = 0 return used else return FAIL(remaining)
```

### Exact Baseline: `DP-CHANGE(coins, A)`
- **Time Complexity:** **$O(A \cdot n)$**
- **Auxiliary Space:** **$O(A)$**
```text
DP-CHANGE(coins, A)
  validate(coins, A) ; sort coins ascending
  dp[0] <- 0 ; dp[1..A] <- INFINITY
  for a <- 1 to A:
      for each c in coins with c <= a:
          if dp[a-c] + 1 < dp[a]:            // optimal substructure (I4)
              dp[a] <- dp[a-c] + 1 ; choice[a] <- c
  if dp[A] = INFINITY return IMPOSSIBLE
  rebuild coins by walking choice[] from A down to 0
```

### Independent Verification & Counterexample Scanner
```text
BFS-ORACLE(coins, A)                         // independent check for small A
  frontier <- {0} ; depth <- 0
  while frontier not empty:
      depth <- depth + 1
      for each s in frontier, each c in coins:
          if s + c = A return depth
          if s + c < A and unseen: add to next frontier
  return IMPOSSIBLE

FIND-COUNTEREXAMPLE(coins)                   // Time: O(limit * n)
  limit <- c[n-1] + c[n]    if 1 in coins     // Kozen-Zaks bound
           c[n-1] * c[n]    otherwise
  build dp[0..limit] once                    // O(limit * n)
  for a <- 1 to limit:
      if greedy(a) != dp[a] return a         // smallest counterexample
  return NONE                                // coin system is canonical
```

### Worked Example — Why Greedy Fails
For coins `{1, 3, 4}` and `A = 6`:
- **Greedy:** Picks `4` $\rightarrow$ remainder `2` $\rightarrow$ picks `1, 1` $\Rightarrow$ **3 coins** (`4 + 1 + 1`) — `SUBOPTIMAL`
- **DP:** `dp[6] = dp[3] + 1 = 2` $\Rightarrow$ **2 coins** (`3 + 3`) — `OPTIMAL`

---

## 5. Benchmark Graphs & Complexity Analysis

### Figure 1: Counterexample Analysis (Greedy vs. Optimal DP)
![Counterexample Analysis](graphs/fig1_counterexamples.png)

### Figure 2: Non-Canonical Coin Systems Study
![Non-Canonical Study](graphs/fig2_noncanonical_study.png)

### Figure 3: Runtime Scaling Comparison
![Runtime Comparison](graphs/fig3_runtime.png)

### Figure 4: Operation Count Scaling Comparison
![Operations Comparison](graphs/fig4_operations.png)

---

## 6. Execution Screenshots

### 01. CLI Demo & Overview
![Screenshot 01](ScreenShots/01.png)

### 02. Canonical vs. Non-Canonical Scenario Checks
![Screenshot 02](ScreenShots/02.png)

### 03. Automated Counterexample Scanner
![Screenshot 03](ScreenShots/03.png)

### 04. Interactive Menu Mode
![Screenshot 04](ScreenShots/04.png)

### 05. Multi-Input Benchmark Runner
![Screenshot 05](ScreenShots/05.png)

### 06. Automated Unit Test Suite (`unittest`)
![Screenshot 06](ScreenShots/06.png)

### 07. Testing And Unit Testing For Production
![Screenshot 07](ScreenShots/08.png)

### 08. Benchmark & Verification Summary
![Screenshot 07](ScreenShots/07.png)

---

## 7. Commands to Run

```bash
# 1. Navigate into project directory
cd DSA_CaseStudy65_CoinChange_Complete

# 2. Run automated demo, scenario checks, benchmarks & counterexample scanner
python3 -m src.cli --demo

# 3. Run interactive menu mode
python3 -m src.cli

# 4. Run full unit test suite
python3 -m unittest discover -s tests -v
```

---

## 8. Requirements Satisfaction Matrix (Case Study 65 Rubric)
| Requirement | Case Study Specification | Implementation & Deliverable | Status |
| :--- | :--- | :--- | :--- |
| **Problem Formalization** | Inputs, outputs, assumptions, constraints & 3+ correctness invariants | Documented in Report Section 1 & `src/algorithms.py` | Satisfied |
| **Algorithm Implementation** | Pseudocode + Primary Greedy & Optimal DP baseline | Implemented in `src/algorithms.py` with full coin reconstruction | Satisfied |
| **Scenario-Specific Checks** | Canonical, non-canonical counterexamples (`[1,3,4]`), and dead-end (`[2,5]`) | Tested in `tests/test_coin_change.py` & `cli.py` | Satisfied |
| **Multi-Input Benchmarks** | Repeated timings, operation counts & memory across scaling sizes | Benchmarked across $N \in [10, 5000]$ in `benchmarks/` & `graphs/` | Satisfied |
| **Complete Deliverables** | Design doc, source + tests, report with charts, 4-slide viva deck | Included in `src/`, `tests/`, `benchmarks/`, `graphs/`, and `docs/` | Satisfied |

---

## 9. GitHub Upload Commands
```bash
cd "/Users/sandeshpate/Documents/ITM PYTHON-02/Data structure MAJOR PROJCT-03/DSA_CaseStudy65_CoinChange_Complete"
git init
git add .
git commit -m "Complete DSA Case Study 65: Greedy Coin Change Counterexample Analysis"
git branch -M main
git remote add origin [https://github.com/sandeshpate31/DSA-CaseStudy65-CoinChange.git](https://github.com/sandeshpate31/DSA-CaseStudy65-CoinChange.git)
git push -u origin main
```