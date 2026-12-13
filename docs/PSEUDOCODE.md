# Pseudocode (written before implementation)

```
GREEDY-CHANGE(coins, A)                      // primary approach
  validate(coins, A)
  sort coins in descending order             // O(n log n)
  remaining <- A ; used <- empty map
  for each c in coins:                       // n iterations
      if remaining >= c:
          used[c] <- remaining DIV c
          remaining <- remaining MOD c       // invariant I3: remaining < c
  if remaining = 0 return used else return FAIL(remaining)
```
Time `O(n log n)` for the sort + `O(n)` for the loop; auxiliary space `O(n)`.

```
DP-CHANGE(coins, A)                          // baseline: always optimal
  validate(coins, A) ; sort coins ascending
  dp[0] <- 0 ; dp[1..A] <- INFINITY
  for a <- 1 to A:
      for each c in coins with c <= a:
          if dp[a-c] + 1 < dp[a]:            // optimal substructure (I4)
              dp[a] <- dp[a-c] + 1 ; choice[a] <- c
  if dp[A] = INFINITY return IMPOSSIBLE
  rebuild coins by walking choice[] from A down to 0
```
Time `O(A * n)`; auxiliary space `O(A)`.

```
BFS-ORACLE(coins, A)                         // independent check, small A only
  frontier <- {0} ; depth <- 0
  while frontier not empty:
      depth <- depth + 1
      for each s in frontier, each c in coins:
          if s + c = A return depth
          if s + c < A and unseen: add to next frontier
  return IMPOSSIBLE
```

```
FIND-COUNTEREXAMPLE(coins)
  limit <- c[n-1] + c[n]    if 1 in coins     // Kozen-Zaks bound
           c[n-1] * c[n]    otherwise
  build dp[0..limit] once                    // O(limit * n)
  for a <- 1 to limit:
      if greedy(a) != dp[a] return a         // smallest counterexample
  return NONE                                // coin system is canonical
```
Time `O(limit * n)`.

## Worked example - why greedy fails
Coins `{1, 3, 4}`, `A = 6`.
Greedy: take 4 -> 2 left -> take 1, 1 => **3 coins** (4+1+1).
DP: `dp[6] = dp[3] + 1 = 2` => **2 coins** (3+3).
