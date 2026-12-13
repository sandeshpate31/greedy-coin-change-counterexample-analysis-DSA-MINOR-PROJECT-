# Viva Question Bank - Case Study 65 (Greedy Coin Change Counterexample Analysis)

**Q1. What is the problem in one line?**
Find out when "always take the largest coin" gives the minimum number of coins, and when it does not.

**Q2. Give a counterexample.**
Coins {1,3,4}, amount 6. Greedy: 4+1+1 = 3 coins. Optimal: 3+3 = 2 coins.

**Q3. What is a canonical coin system?**
A system where greedy is optimal for every amount (USD {1,5,10,25}, INR, Euro, powers of two).

**Q4. How did you find the smallest counterexample?**
Build the DP table once up to a limit, compare with greedy for every amount, return the first mismatch. For systems that contain 1 the limit is c[n-1] + c[n] (Kozen & Zaks, 1994).

**Q5. Why is the DP always optimal?**
Optimal substructure: the best way to pay `a` ends with some coin `c`, and the rest `a - c` must itself be paid optimally, so `dp[a] = 1 + min dp[a-c]`.

**Q6. Why does greedy fail?**
Greedy commits to the largest coin without looking ahead; the locally best choice (4) can leave a remainder (2) that needs more coins than a different first choice (3+3).

**Q7. Time and space complexity?**
Greedy `O(n log n)` (sort) + `O(n)`, space `O(n)`. DP `O(A*n)` time, `O(A)` space. BFS oracle is exponential in the worst case and is used only for amounts <= 60.

**Q8. Your correctness invariants?**
I1 value conservation, I2 optimal <= greedy, I3 greedy remainder < coin, I4 DP Bellman property, I5 valid denominations only; plus validation rules V1-V5.

**Q9. How did you validate against an independent oracle?**
A BFS shortest-path over amounts (different formulation from DP) agrees with DP on all 366 (system, amount) pairs in the demo and all 488 pairs in the unit tests.

**Q10. What happens without a 1-coin, e.g. {3,4}, A=6?**
Greedy takes 4, is stuck with 2, and fails; the optimal answer is 3+3. This is the `GREEDY_FAILS` status.

**Q11. Boundary cases tested?**
Amount 0, amount equal to a coin, single coin (feasible and infeasible), unsorted input, amount 100,000, and eight invalid-input types.

**Q12. What did the benchmark show?**
Greedy takes about 0.002 ms regardless of A (10 ops for INR). DP grows linearly with A (43 ms at A=100,000 for INR; 899,121 operations). For the non-canonical Demo-B system greedy is wrong for 20% of amounts, so speed does not matter if the answer is wrong.

**Q13. Is the timing reliable?**
Same machine and interpreter, one warm-up, garbage collector disabled, 7 repeats, median reported (min and mean also stored in the CSV). Small numbers (microseconds) are noisy, so conclusions rely on the operation counts as well.

**Q14. Recommendation?**
Use greedy only after proving the coin system canonical (run the counterexample search once). Otherwise use DP; the extra O(A*n) cost is small for realistic amounts.

**Q15. Limitations?**
Unlimited coin supply assumed; counterexample bound is proven only for systems containing 1; wall-clock timings are machine-dependent.

**Q16. Could you speed up the canonical test?**
Yes - Pearson (1994) gives an O(n^3) polynomial algorithm; this project uses the simpler bounded DP search with complexity O(limit * n).
