import sys

def solve():
    with open('aoc_2026_day3_input.txt', 'r') as f:
        grid = [line.strip() for line in f if line.strip()]

    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    trees = set()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '#':
                trees.add((r, c))

    # Part 1: Grid-aligned squares
    # A grid-aligned square is defined by (r, c), (r, c+s), (r+s, c), (r+s, c+s)
    count1 = 0
    tree_list = sorted(list(trees))
    
    # To optimize, iterate through pairs of trees on the same row
    for i in range(len(tree_list)):
        r1, c1 = tree_list[i]
        for j in range(i + 1, len(tree_list)):
            r2, c2 = tree_list[j]
            if r1 != r2:
                break # sorted list, so no more trees on this row
            
            s = c2 - c1 # side length
            # Check if (r1+s, c1) and (r1+s, c2) are trees
            if (r1 + s, c1) in trees and (r1 + s, c2) in trees:
                count1 += 1
    
    # Part 2: All squares (including tilted)
    # A square is defined by 4 points. Any two adjacent points (P1, P2) 
    # uniquely define the other two (P3, P4) on one side of the edge.
    count2 = 0
    # We iterate through all ordered pairs of trees as an edge P1 -> P2
    for p1 in trees:
        for p2 in trees:
            if p1 == p2:
                continue
            
            # Vector P1 -> P2
            dr = p2[0] - p1[0]
            dc = p2[1] - p1[1]
            
            # Perpendicular vector (rotate 90 deg)
            # (dr, dc) -> (-dc, dr)
            p3 = (p2[0] - dc, p2[1] + dr)
            p4 = (p1[0] - dc, p1[1] + dr)
            
            if p3 in trees and p4 in trees:
                count2 += 1
    
    # Each square has 4 directed edges (P1->P2, P2->P3, P3->P4, P4->P1)
    # that would find the square in this orientation.
    # So we divide by 4.
    ans2 = count2 // 4

    print(f"Part 1: {count1}")
    print(f"Part 2: {ans2}")

if __name__ == "__main__":
    solve()
