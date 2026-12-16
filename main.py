import os
from gc import disable as gc_disable
from _heapq import heappush, heappop

# No reference cycles are created; skip cyclic-GC bookkeeping entirely.
gc_disable()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    name = names[0] if names else os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()

    nums = list(map(int, data.split()))
    push = heappush
    pop = heappop
    t = nums[0]
    pos = 1
    inf = 1 << 62
    out_lines = []

    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s

        # Adjacency lists of packed edges: (weight << 13) | target.
        # Node ids are < 5000 < 8192, so 13 bits hold a node id.
        # Strided slices pull the u/v/w columns out of nums in C, and
        # pre-bound append methods save an attribute lookup per road.
        adj = [[] for _ in range(n)]
        appends = [lst.append for lst in adj]
        end = pos + 3 * m
        ws = nums[pos + 2:end:3]
        for u, v, w in zip(nums[pos:end:3], nums[pos + 1:end:3], ws):
            appends[u]((w << 13) | v)
        pos = end
        max_w = max(ws) if ws else 0

        dist = [inf] * n
        count = 0
        total = 0
        if max_w <= 5:
            # Dial's algorithm: every tentative distance lies within
            # [cur, cur + max_w], so max_w + 1 circular buckets (plain
            # lists used as stacks) replace the heap.
            width = max_w + 1
            buckets = [[] for _ in range(width)]
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
            pending = s
            cur = 0
            idx = 0
            while pending:
                bucket = buckets[idx]
                if not bucket:
                    cur += 1
                    idx += 1
                    if idx == width:
                        idx = 0
                    continue
                u = bucket.pop()
                pending -= 1
                if dist[u] != cur:
                    continue
                count += 1
                total += cur
                if count == n:
                    break
                for e in adj[u]:
                    v = e & 8191
                    w = e >> 13
                    nd = cur + w
                    if nd < dist[v]:
                        dist[v] = nd
                        j = idx + w
                        if j >= width:
                            j -= width
                        buckets[j].append(v)
                        pending += 1
        else:
            # Multi-source Dijkstra. Heap entries are packed ints:
            # (distance << 13) | node, so comparisons are plain
            # int compares and heappush/heappop are the C _heapq ones.
            heap = []
            for h in hubs:
                dist[h] = 0
                push(heap, h)
            while heap:
                x = pop(heap)
                d = x >> 13
                u = x & 8191
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for e in adj[u]:
                    v = e & 8191
                    nd = d + (e >> 13)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        out_lines.append("%d %d" % (count, total))

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(out_lines) + "\n")


main()
