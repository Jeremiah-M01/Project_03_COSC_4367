#linear_space.py - the linear space refinement from Section 4b of the paper

# myers_script in algorithms.py keeps every round of the furthest-reaching table so it
# can walk back at the end, which costs O(D^2) memory. This version finds the middle
# snake of the best path instead, then solves the left half and the right half
# separately. Only the two furthest-reaching arrays (forward and backward) are alive at
# once, so the memory is O(N+M) the price is that the work gets repeated on every level
# of therecursion

# Same output format as algorithms.py: a list of ("=", s), ("+", s), ("-", s)
# Ops are counted the same way as myers_steps (1 per diagonal plus 1 per matched symbol).


ops = {"linear_steps": 0}


def reset_ops():
    ops["linear_steps"] = 0


def middle_snake(seq_a, lo_a, hi_a, seq_b, lo_b, hi_b):
    # Run the forward and backward searches at the same time on
    # seq_a[lo_a:hi_a] and seq_b[lo_b:hi_b] until they overlap.
    # Returns (x, y, u, v, d): the middle snake goes from (x, y) to (u, v) in the
    #whole sequences and d is the edit distance of this sub problem 
    n = hi_a - lo_a
    m = hi_b - lo_b
    delta = n - m
    odd = delta % 2 == 1
    max_d = (n + m + 1) // 2
    offset = max_d + 1

    forward = [0] * (2 * max_d + 3)
    backward = [0] * (2 * max_d + 3)
    work = 0

    for d in range(max_d + 1):
        # forward search, diagonal k = x - y
        for k in range(-d, d + 1, 2):
            if k == -d or (k != d and forward[offset + k - 1] < forward[offset + k + 1]):
                x = forward[offset + k + 1]
            else:
                x = forward[offset + k - 1] + 1
            y = x - k
            start_x, start_y = x, y
            while x < n and y < m and seq_a[lo_a + x] == seq_b[lo_b + y]:
                x += 1
                y += 1
            work += 1 + (x - start_x)
            forward[offset + k] = x
            # when delta is odd the paths meet during the forward pass
            if odd and -(d - 1) <= delta - k <= d - 1:
                if x + backward[offset + delta - k] >= n:
                    ops["linear_steps"] += work
                    return (lo_a + start_x, lo_b + start_y, lo_a + x, lo_b + y, 2 * d - 1)

        # backward search, it is the same thing on the reversed sequences
        for c in range(-d, d + 1, 2):
            if c == -d or (c != d and backward[offset + c - 1] < backward[offset + c + 1]):
                x = backward[offset + c + 1]
            else:
                x = backward[offset + c - 1] + 1
            y = x - c
            start_x, start_y = x, y
            while x < n and y < m and seq_a[hi_a - 1 - x] == seq_b[hi_b - 1 - y]:
                x += 1
                y += 1
            work += 1 + (x - start_x)
            backward[offset + c] = x
            # when delta is even they meet during the backward pass
            if not odd and -d <= delta - c <= d:
                if x + forward[offset + delta - c] >= n:
                    ops["linear_steps"] += work
                    return (hi_a - x, hi_b - y, hi_a - start_x, hi_b - start_y, 2 * d)

    raise RuntimeError("searches never met")


def _solve(seq_a, lo_a, hi_a, seq_b, lo_b, hi_b, script):
    # trim what both ends have in common, it costs nothing
    head = []
    while lo_a < hi_a and lo_b < hi_b and seq_a[lo_a] == seq_b[lo_b]:
        head.append(("=", seq_a[lo_a]))
        lo_a += 1
        lo_b += 1
    tail = []
    while lo_a < hi_a and lo_b < hi_b and seq_a[hi_a - 1] == seq_b[hi_b - 1]:
        tail.append(("=", seq_a[hi_a - 1]))
        hi_a -= 1
        hi_b -= 1
    script.extend(head)

    if lo_a == hi_a:
        for j in range(lo_b, hi_b):
            script.append(("+", seq_b[j]))
    elif lo_b == hi_b:
        for i in range(lo_a, hi_a):
            script.append(("-", seq_a[i]))
    else:
        x, y, u, v, d = middle_snake(seq_a, lo_a, hi_a, seq_b, lo_b, hi_b)
        if d > 1:
            _solve(seq_a, lo_a, x, seq_b, lo_b, y, script)
            for i in range(x, u):
                script.append(("=", seq_a[i]))
            _solve(seq_a, u, hi_a, seq_b, v, hi_b, script)
        else:
            # d is 1 here (d = 0 was trimmed away), so a single insert or delete is left
            i, j = lo_a, lo_b
            while i < hi_a and j < hi_b and seq_a[i] == seq_b[j]:
                script.append(("=", seq_a[i]))
                i += 1
                j += 1
            if hi_a - lo_a < hi_b - lo_b:
                script.append(("+", seq_b[j]))
                j += 1
            else:
                script.append(("-", seq_a[i]))
                i += 1
            while i < hi_a and j < hi_b:
                script.append(("=", seq_a[i]))
                i += 1
                j += 1
    script.extend(reversed(tail))


def linear_script(seq_a, seq_b):
    # edit script and D using O(N+M) space
    script = []
    _solve(seq_a, 0, len(seq_a), seq_b, 0, len(seq_b), script)
    d = sum(1 for op, _ in script if op != "=")
    return d, script
