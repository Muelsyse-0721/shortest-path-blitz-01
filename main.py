import os
from heapq import heappop, heappush

INF = 1 << 62
# Dial's algorithm is used only when every weight is at most this, so the
# bucket scan (which advances one step per unit of distance) stays cheap.
DIAL_MAX_W = 64
# If Dial's distance pointer ever runs this far, the graph's distances are
# far larger than the small-weight tests this path is for; restart the
# source with the heap instead of scanning empty buckets forever.
DIAL_MAX_SCAN = 1_000_000


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    ans = [-1] * q

    if m == 0:
        # No edges: only s == t is reachable, at distance 0.
        p = 3
        for i in range(q):
            if nums[p] == nums[p + 1]:
                ans[i] = 0
            p += 2
    else:
        adj = [[] for _ in range(n)]
        p = 3
        max_w = 0
        for _ in range(m):
            u = nums[p]
            v = nums[p + 1]
            w = nums[p + 2]
            p += 3
            if w > max_w:
                max_w = w
            adj[u].append((v, w))
        # Group queries by source: source -> {target: [query indices]}.
        by_src = {}
        for i in range(q):
            s = nums[p]
            t = nums[p + 1]
            p += 2
            d = by_src.get(s)
            if d is None:
                by_src[s] = {t: [i]}
            else:
                lst = d.get(t)
                if lst is None:
                    d[t] = [i]
                else:
                    lst.append(i)

        want = [0] * n
        wstamp = 0

        def heap_source(s, targets):
            # Dijkstra with a binary heap. Heap entries are single ints
            # (dist << 15) | node: cheaper than (dist, node) tuples.
            # N <= 25000 < 2**15, so 15 bits hold the node id.
            dist = [INF] * n
            dist[s] = 0
            heap = [s]
            left = len(targets)
            while heap:
                k = heappop(heap)
                d = k >> 15
                u = k & 32767
                if d != dist[u]:
                    continue
                if want[u] == wstamp:
                    for i in targets[u]:
                        ans[i] = d
                    left -= 1
                    if left == 0:
                        return
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        heappush(heap, (nd << 15) | v)

        def dial_source(s, targets):
            # Dial's algorithm with circular buckets of size max_w + 1.
            # Every queued distance lies within [cur, cur + max_w], because
            # each was relaxed from a settled node of distance <= cur.
            # Returns False when the scan ran too far: the caller then
            # retries this source with the heap.
            nb = max_w + 1
            dist = [INF] * n
            dist[s] = 0
            buckets = [[] for _ in range(nb)]
            buckets[0].append(s)
            pending = 1
            cur = 0
            left = len(targets)
            while pending and left:
                b = buckets[cur % nb]
                i = 0
                blen = len(b)
                while i < blen:
                    u = b[i]
                    i += 1
                    pending -= 1
                    if dist[u] != cur:
                        continue
                    if want[u] == wstamp:
                        for qi in targets[u]:
                            ans[qi] = cur
                        left -= 1
                        if left == 0:
                            return True
                    for v, w in adj[u]:
                        nd = cur + w
                        if nd < dist[v]:
                            dist[v] = nd
                            buckets[nd % nb].append(v)
                            pending += 1
                    blen = len(b)
                if left == 0:
                    return True
                b.clear()
                if not pending:
                    return True
                cur += 1
                while not buckets[cur % nb]:
                    cur += 1
                    if cur > DIAL_MAX_SCAN:
                        return False
            return True

        use_dial = max_w <= DIAL_MAX_W
        for s, targets in by_src.items():
            wstamp += 1
            for t in targets:
                want[t] = wstamp
            if use_dial:
                if not dial_source(s, targets):
                    heap_source(s, targets)
            else:
                heap_source(s, targets)

    out = "\n".join(map(str, ans))
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write(out)
        f.write("\n")


if __name__ == "__main__":
    main()
