#!/usr/bin/env python3
"""Advent of Code 2026 Day 12: Unfathomable Workshop — exact recursive 4-port DP."""
import heapq
import re
import sys
from collections import deque


def parse_rooms(raw: str):
    blocks = re.split(r'Room "([a-zA-Z0-9])":\r?\n', raw)
    rooms = {}
    for i in range(1, len(blocks), 2):
        name = blocks[i]
        lines = [l.rstrip("\r") for l in blocks[i + 1].splitlines() if l.strip()]
        assert len(lines) % 2 == 0, (name, len(lines))
        n = len(lines) // 2
        assert all(len(l) == n for l in lines), (name, "non-square")
        rooms[name] = (lines[:n], lines[n:])
    return rooms


def mun_port_dists(mun):
    N = len(mun)
    mid = N // 2
    assert [r for r in range(N) if mun[r][0] == "."] == [mid]
    assert [r for r in range(N) if mun[r][N - 1] == "."] == [mid]
    assert [c for c in range(N) if mun[0][c] == "."] == [mid]
    assert [c for c in range(N) if mun[N - 1][c] == "."] == [mid]
    ports = {"L": (mid, 0), "R": (mid, N - 1), "T": (0, mid), "B": (N - 1, mid)}
    out = {}
    for p1, (r0, c0) in ports.items():
        dist = {(r0, c0): 0}
        dq = deque([(r0, c0)])
        while dq:
            r, c = dq.popleft()
            for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < N and 0 <= nc < N and mun[nr][nc] == "." and (nr, nc) not in dist:
                    dist[(nr, nc)] = dist[(r, c)] + 1
                    dq.append((nr, nc))
        for p2, pos in ports.items():
            if pos in dist:
                out[(p1, p2)] = dist[pos]
    return out


def verify_border_isolation(rooms, d0):
    """Assert that every non-center border sub-block in every recursive template has
    its outward-facing port completely disconnected from all other ports in d0."""
    for nm, (rec, _) in rooms.items():
        N = len(rec)
        mid = N // 2
        for r in range(N):
            if r != mid:
                assert not any(p2 != "L" and ("L", p2) in d0[rec[r][0]] for p2 in "LRTB")
                assert not any(p2 != "R" and ("R", p2) in d0[rec[r][N - 1]] for p2 in "LRTB")
        for c in range(N):
            if c != mid:
                assert not any(p2 != "T" and ("T", p2) in d0[rec[0][c]] for p2 in "LRTB")
                assert not any(p2 != "B" and ("B", p2) in d0[rec[N - 1][c]] for p2 in "LRTB")


def rec_port_dists(rec, sub_dists):
    N = len(rec)
    mid = N // 2
    center_ports = {
        "L": (mid, 0, "L"),
        "R": (mid, N - 1, "R"),
        "T": (0, mid, "T"),
        "B": (N - 1, mid, "B"),
    }

    def dijkstra(start):
        dist = {start: 0}
        pq = [(0, start)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            r, c, p = u
            sd = sub_dists[rec[r][c]]
            for p2 in "LRTB":
                if p2 != p and (p, p2) in sd:
                    nd = d + sd[(p, p2)]
                    v = (r, c, p2)
                    if nd < dist.get(v, 10**60):
                        dist[v] = nd
                        heapq.heappush(pq, (nd, v))
            if p == "R" and c + 1 < N:
                v = (r, c + 1, "L")
                if d + 1 < dist.get(v, 10**60):
                    dist[v] = d + 1
                    heapq.heappush(pq, (d + 1, v))
            elif p == "L" and c - 1 >= 0:
                v = (r, c - 1, "R")
                if d + 1 < dist.get(v, 10**60):
                    dist[v] = d + 1
                    heapq.heappush(pq, (d + 1, v))
            elif p == "B" and r + 1 < N:
                v = (r + 1, c, "T")
                if d + 1 < dist.get(v, 10**60):
                    dist[v] = d + 1
                    heapq.heappush(pq, (d + 1, v))
            elif p == "T" and r - 1 >= 0:
                v = (r - 1, c, "B")
                if d + 1 < dist.get(v, 10**60):
                    dist[v] = d + 1
                    heapq.heappush(pq, (d + 1, v))
        return dist

    out = {}
    for p1, u in center_ports.items():
        dist = dijkstra(u)
        for p2, v in center_ports.items():
            if v in dist:
                out[(p1, p2)] = dist[v]
    return out


def solve(raw: str, expansions: int = 8) -> int:
    rooms = parse_rooms(raw)
    d0 = {nm: mun_port_dists(mun) for nm, (_, mun) in rooms.items()}
    verify_border_isolation(rooms, d0)
    d_cur = d0
    for _ in range(expansions + 1):
        d_next = {nm: rec_port_dists(rec, d_cur) for nm, (rec, _) in rooms.items()}
        for nm in rooms:
            assert set(d_next[nm].keys()) == set(d0[nm].keys())
        d_cur = d_next
    return d_cur["T"][("L", "R")]


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "day12_input.txt"
    print(solve(open(path).read(), expansions=8))
