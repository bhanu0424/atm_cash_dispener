ATM Cash Dispenser
Python 3.9 or later. Standard library only.
Run
```bash
python main.py                    # default inventory 500:8,200:10,100:20
python main.py "4:1,3:2"          # custom inventory (denomination:count)
```
Enter amounts at the prompt, or `q` to quit. The inventory lasts for the session.
Test
```bash
python -m unittest -v
```
API
```python
from atm import ATM

atm = ATM({500: 8, 200: 10, 100: 20})
atm.dispense(2700)   # {500: 5, 200: 1}
atm.inventory        # {500: 3, 200: 9, 100: 20}
atm.dispense(50)     # None (cannot dispense; inventory unchanged)
```
Invalid amounts or inventories raise `ValidationError`.
Structure
File	Responsibility
`allocator.py`	Minimum-note algorithm (pure functions)
`atm.py`	Validation and inventory state
`main.py`	Parsing, input and output
`test_atm.py`	Unit tests, including a brute-force comparison
Approach
Greedy selection fails for cases such as notes `{4: 1, 3: 2}` and amount 6, so this
is solved as a bounded knapsack with dynamic programming:
Reject amounts above the total cash, or not divisible by the GCD of the denominations.
Divide all values by the GCD to shrink the table.
Split each note count into bundles of 1, 2, 4, ... plus a remainder. Any quantity
up to the count can be formed from these bundles.
Run a 0/1 knapsack over the bundles, keeping the fewest notes for each value.
Backtrack to find the notes used.
The inventory is updated only after a complete allocation is found. If several
combinations use the same minimum number of notes, any one of them may be returned.
Complexity
`A` = amount / GCD of the denominations
`n` = number of denominations
`B` = total bundles, at most the sum of `log2(count) + 1` over all denominations
Time: `O(n log n + B * A)`. Space: `O(B * A)`, for backtracking.
This is pseudo-polynomial: cost grows with the amount. The total-cash check bounds
`A` by what the ATM holds.
Assumptions
Single user; concurrent withdrawals would need a lock around `dispense`.
Inventory is held in memory and not persisted.
A denomination with zero notes is valid.
