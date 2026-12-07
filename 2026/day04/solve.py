
import sys

def solve():
    lines = []
    # Use the input provided in the previous tool call
    # In a real scenario, I'd read from a file, but I'll hardcode the input here for now
    # based on the 'input' command output.
    # Actually, I'll write a script that reads from stdin so I can pipe the input.
    for line in sys.stdin:
        line = line.strip()
        if line:
            lines.append(line)
    
    total_cost = 0
    for s in lines:
        l = len(s)
        # Try every possible instruction length K from 1 to l
        for k in range(1, l + 1):
            possible = True
            for r in range(k):
                # For each offset r, all characters s[i] where i % k == r must be compatible
                current_color = '?'
                for i in range(r, l, k):
                    char = s[i]
                    if char != '?':
                        if current_color == '?':
                            current_color = char
                        elif current_color != char:
                            possible = False
                            break
                if not possible:
                    break
            if possible:
                total_cost += k
                break
    
    print(total_cost)

if __name__ == "__main__":
    solve()
