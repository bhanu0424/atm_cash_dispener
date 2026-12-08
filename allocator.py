"""Minimum-note allocation (bounded knapsack). Pure functions, no ATM state."""

from math import gcd


def allocate(inventory, amount):
    """Return {denomination: count} using the fewest notes, or None if impossible.

    Expects validated input: positive int denominations, non-negative int
    counts and a positive int amount. The inventory is not modified.
    """
    available = {d: c for d, c in inventory.items() if c > 0}
    if not available or amount > sum(d * c for d, c in available.items()):
        return None

    # Work in units of the GCD to shrink the table (500/200/100 -> unit 100).
    unit = gcd(*available)
    if amount % unit:
        return None
    target = amount // unit

    bundles = _split_into_bundles(available)
    unreachable = float("inf")
    best = [0] + [unreachable] * target  # best[v] = fewest notes making v
    used = []  # used[i][v] = 1 if bundle i improved value v

    for denomination, size in bundles:
        value = denomination * size // unit
        taken = bytearray(target + 1)
        # Iterate downwards so each bundle is used at most once.
        for v in range(target, value - 1, -1):
            if best[v - value] + size < best[v]:
                best[v] = best[v - value] + size
                taken[v] = 1
        used.append(taken)

    if best[target] == unreachable:
        return None

    # Walk back through the bundles to recover the chosen notes.
    result = {}
    remaining = target
    for (denomination, size), taken in zip(reversed(bundles), reversed(used)):
        if taken[remaining]:
            result[denomination] = result.get(denomination, 0) + size
            remaining -= denomination * size // unit

    return dict(sorted(result.items(), reverse=True))


def _split_into_bundles(inventory):
    """Binary splitting: a count of 13 becomes bundles of 1, 2, 4 and 6.

    Any quantity from 0 to 13 can be formed from these, so the bounded problem
    becomes a 0/1 knapsack with only O(log count) items per denomination.
    """
    bundles = []
    for denomination, count in sorted(inventory.items(), reverse=True):
        size = 1
        while count > 0:
            take = min(size, count)
            bundles.append((denomination, take))
            count -= take
            size *= 2
    return bundles
