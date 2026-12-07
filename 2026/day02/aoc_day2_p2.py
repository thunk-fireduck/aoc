
import sys

def solve():
    colors_map = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}
    
    try:
        with open('input.txt', 'r') as f:
            program = f.read().strip()
    except FileNotFoundError:
        if len(sys.argv) > 1:
            program = sys.argv[1]
        else:
            print("No input provided")
            return

    # Count available colors
    counts = {c: program.count(c) for c in 'roygbv'}
    
    current_pos = 0 # Start at Red
    total_distance = 0
    
    while sum(counts.values()) > 0:
        best_color = None
        max_dist = -1
        
        # Check all colors available in the pool
        for char in 'roygbv':
            if counts[char] > 0:
                target_idx = colors_map[char]
                # Distance formula: (target - current) % 6, with 0 becoming 6
                dist = (target_idx - current_pos) % 6
                if dist == 0:
                    dist = 6
                
                if dist > max_dist:
                    max_dist = dist
                    best_color = char
        
        # Execute the move
        total_distance += max_dist
        current_pos = colors_map[best_color]
        counts[best_color] -= 1
        
    print(total_distance)

if __name__ == "__main__":
    solve()
