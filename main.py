import os


_pairs = []


def make_pair_test(rows, m, precompute):
    # Bit j*(j-1)//2 + a represents the pair of columns (a, j), a < j.
    # Cache the bits incident to each column across instances in a batch.
    for j in range(len(_pairs), m):
        start = j * (j - 1) // 2
        _pairs.append(((1 << j) - 1) << start)
        for a in range(j):
            _pairs[a] |= 1 << (start + a)

    # Ignore pairs outside this instance if a previous one had more columns.
    all_pairs = (1 << (m * (m - 1) // 2)) - 1
    by_row = []
    for row in rows:
        mask = 0
        for j in row:
            mask |= _pairs[j]
        by_row.append(mask & all_pairs)

    if not precompute:
        def direct(y):
            pairs = all_pairs
            while y:
                i = y.bit_length() - 1
                pairs &= by_row[i]
                if not pairs:
                    return False
                y ^= 1 << i
            return True

        return direct

    # Each entry keeps exactly the pairs covering every set bit in one
    # byte of the residual. Five lookups suffice for up to 40 elements.
    tables = []
    for base in range(0, 40, 8):
        table = [all_pairs]
        for mask in by_row[base:base + 8]:
            table += [entry & mask for entry in table]
        tables.append(table)
    t0, t1, t2, t3, t4 = tables

    def lookup(y):
        a, b, c, d, e = y.to_bytes(5, "little")
        pairs = t0[a] & t1[b]
        return pairs and pairs & t2[c] & t3[d] & t4[e]

    return lookup


def solve(universe, subsets):
    cols = set(subsets)
    if universe in cols:
        return 1
    cols.discard(0)

    union = twice = 0
    for s in cols:
        twice |= union & s
        union |= s
    if union != universe:
        return -1

    # Each set containing one or more unique elements is mandatory.
    forced = 0
    unique = universe ^ twice
    if unique:
        for s in cols:
            if s & unique:
                forced += 1
                universe &= ~s
        if not universe:
            return forced
        cols = {s & universe for s in cols}
        if universe in cols:
            return forced + 1
        cols.discard(0)

    cols = sorted(cols, key=int.bit_count, reverse=True)
    n = universe.bit_count()
    cap = cols[0].bit_count()
    if 2 * cap >= n:
        for j, s in enumerate(cols):
            if 2 * s.bit_count() < n:
                break
            missing = universe ^ s
            for other in cols[j + 1:]:
                if other & missing == missing:
                    return forced + 2

    # Greedy gives a feasible upper bound. The first choice is already known.
    left = universe ^ cols[0]
    upper = 1
    while left:
        best = 0
        for s in cols:
            gain = left & s
            size = gain.bit_count()
            if size > best:
                best = size
                take = gain
                if gain == left:
                    break
        left ^= take
        upper += 1

    # Even disjoint choices cannot cover more than their total size.
    limits = [0]
    for s in cols[:upper]:
        limits.append(limits[-1] + s.bit_count())
    lower = 3
    while limits[lower] < n:
        lower += 1
    if lower == upper:
        return forced + upper

    # Remap so the highest uncovered bit has the fewest choices. Break
    # ties by preferring elements whose choices have smaller total size.
    rows = [[] for _ in range(universe.bit_length())]
    for j, s in enumerate(cols):
        while s:
            i = s.bit_length() - 1
            rows[i].append(j)
            s ^= 1 << i
    rows = [row for row in rows if row]
    sizes = [s.bit_count() for s in cols]
    reduce_choices = upper >= 7 and sizes[0] != sizes[-1]
    if reduce_choices and all(len(row) == len(rows[0]) for row in rows):
        # In a regular instance every degree ties. As we fix the pivot
        # order, discount elements that will already be covered at that pivot.
        peers = [[] for _ in cols]
        weights = []
        for i, row in enumerate(rows):
            weights.append(sum(map(sizes.__getitem__, row)))
            for j in row:
                peers[j].append(i)
        order = []
        infinity = float("inf")
        for _ in range(n):
            i = weights.index(min(weights))
            weights[i] = infinity
            order.append(rows[i])
            for j in rows[i]:
                for neighbor in peers[j]:
                    weights[neighbor] -= 1
        rows = order[::-1]
    else:
        rows.sort(key=lambda row: (len(row), sum(map(sizes.__getitem__, row))),
                  reverse=True)

    full = (1 << n) - 1
    complements = [full] * len(cols)
    for i, row in enumerate(rows):
        bit = 1 << i
        for j in row:
            complements[j] ^= bit

    candidates = [[complements[j] for j in row] for row in rows]
    # avoid[i] contains elements that cannot share a set with i.
    avoid = []
    for options in candidates:
        mask = full
        for d in options:
            mask &= d
        avoid.append(mask)

    if upper >= 8:
        # Flood the co-coverage graph. No set crosses a component boundary.
        remaining = full
        while remaining:
            component = pending = remaining & -remaining
            while pending:
                i = pending.bit_length() - 1
                new = (full ^ avoid[i]) & ~component
                component |= new
                if component == remaining:
                    break
                pending = (pending ^ (1 << i)) | new
            if component == full:
                break
            forced += solve(component, [full ^ d for d in complements
                                        if component & ~d])
            remaining ^= component
        if not remaining:
            return forced

    if cap <= 8 and sizes[0] == sizes[-1]:
        # Break size ties in sparse instances by covering the next rare
        # elements first. Bits above the pivot are already covered.
        for i, options in enumerate(candidates):
            prefix = (1 << i) - 1
            options.sort(key=prefix.__and__)
    elif reduce_choices:
        # At pivot i, only lower bits can remain after this choice. Skip
        # choices that leave a superset of some earlier choice's residual.
        for i, options in enumerate(candidates):
            prefix = (1 << i) - 1
            keep = []
            for d in sorted([d & prefix for d in options], key=int.bit_count):
                for prev in keep:
                    if d & prev == prev:
                        break
                else:
                    keep.append(d)
            candidates[i] = keep

    # Small searches rarely recover the cost of building the byte tables.
    has_pair = make_pair_test(rows, len(cols), upper > 4 and cap > 3 and n >= 20)
    failed = {}

    def dfs(x, k):
        # Can the nonempty residual x be covered by at most k sets?
        if failed.get(x, 0) >= k:
            return False
        i = x.bit_length() - 1

        # Pack k-2 mutually incompatible elements. No set covering any
        # packed element can touch z, so a pair must cover all of z.
        rem = k - 1
        z = x & avoid[i]
        slots = rem
        while z and slots > 2:
            z &= avoid[z.bit_length() - 1]
            slots -= 1
        # Tiny z rarely rules out a branch. Skip this optional bound then.
        if z.bit_count() >= 5 and not has_pair(z):
            failed[x] = k
            return False

        limit = limits[rem]
        if k == 3:
            for choice in candidates[i]:
                y = x & choice
                if y.bit_count() <= limit and has_pair(y):
                    return True
        else:
            for choice in candidates[i]:
                y = x & choice
                if not y or (y.bit_count() <= limit and dfs(y, rem)):
                    return True
        failed[x] = k
        return False

    while lower < upper and not dfs(full, lower):
        lower += 1
    del dfs
    return forced + lower


def main():
    src = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    dst = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(f for f in os.listdir(src) if f.endswith(".in"))
    with open(os.path.join(src, name), "rb") as f:
        lines = iter(f.read().splitlines())

    bits = {str(i).encode(): 1 << i for i in range(40)}
    answers = []
    for _ in range(int(next(lines))):
        n, m = map(int, next(lines).split())
        subsets = []
        for _ in range(m):
            mask = 0
            for token in next(lines).split()[1:]:
                try:
                    mask |= bits[token]
                except KeyError:  # Also accept zero-padded element IDs.
                    mask |= 1 << int(token)
            subsets.append(mask)
        answers.append(str(solve((1 << n) - 1, subsets)))

    with open(os.path.join(dst, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
