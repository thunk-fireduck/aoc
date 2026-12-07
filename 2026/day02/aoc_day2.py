import collections

def solve():
    input_str = "vyovgovvvvoyggryoorvgovggoovovvyrvyoooyvorygogorooovrygyvovyvyvyroyovyoyvyorggyygyryoryyvgoooyoovyygvvorvvovgrvrvyoyroogooyyvygyvrvvgvvyvvyvvvvyroyvrooyyvoooogoyrogvrrrryryyyoygvvyoryvvvvoroyooygyogvvoyrvgryyoooryvyyvvvyogovyovovrrrvoyvogovgoovvgvrroooovyyvryyyvvgyogvrovygyyrvrvgvoyovgvvovrgoooooyyoooyvvovvyryoovoyvgvgrgvrvyorrvovogvrrovyooovyyyyorgygroyggrovgvyyoovoyooorgoryvryvyyvrgygyoyyyogryygoyoyoyoyovogyoyvyyoovvogyrovygooyooyrvvyoyoyvogvorvyrvvvgovryrvvgyryooooyovoyoyvyvoygvrygoovvryyrovvyoyyygvvoyvyygvrygrrvyvvoryoyovvvoygvrogovoovgvvvrrygvvooryrvovrvorvoyvovvgvvrryvyryoygvoryvyyvyvyyygyogvogvyyggyryyvvovoorgrryyvoyryvvvrgyrovooyrvovooygvooyvyvyyvgvvorvyvrgvoorroyyryvygorvyrooygvrvrorrvrvoyyorovyoyyyvyvogvvrygvvrvgyrgoyvorvvovoyorroorgovyovvyyvooyoroyovvyoogyyoyryygyvvvooyyoovyrgggggvgryyvvvvoovyvoryggvyvrvovygrvvvovyoyyroyoovovyoogvroyyovyovvyyoyogyvyrvyvroovovoyooyyvvyrvorvyyyovovvoorvoryyrorgyorogryyovyvyyryvvgogoooooovorvoyyvgyoyoyvvgyoyoyygvyyogrgvryvovyyvygooorryyvyyroygoo"
    
    color_map = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}
    
    def get_dist(start, target):
        return (target - start - 1) % 6 + 1

    # Part 1
    curr = 0
    total_dist_1 = 0
    for char in input_str:
        target = color_map[char]
        total_dist_1 += get_dist(curr, target)
        curr = target
    
    # Part 2
    counts = collections.Counter(input_str)
    curr = 0
    total_dist_2 = 0
    
    # Total number of instructions
    n = len(input_str)
    for _ in range(n):
        # Find the available color that maximizes distance
        best_color = None
        max_d = -1
        
        # Check distances for available colors
        # The order of distance priorities from curr is: curr, curr-1, curr-2, ...
        # i.e., distances 6, 5, 4, 3, 2, 1
        for d in range(6, 0, -1):
            # Target that gives distance d
            # target = (curr + d - 1) % 6 + 1 ? No.
            # (target - curr - 1) % 6 + 1 = d
            # (target - curr - 1) % 6 = d - 1
            # target - curr - 1 = d - 1 (mod 6)
            # target = curr + d (mod 6)
            target_idx = (curr + d) % 6
            # Convert index back to color char
            inv_map = {v: k for k, v in color_map.items()}
            char = inv_map[target_idx]
            
            if counts[char] > 0:
                best_color = char
                max_d = d
                break
        
        total_dist_2 += max_d
        counts[best_color] -= 1
        curr = color_map[best_color]

    print(f"Part 1: {total_dist_1}")
    print(f"Part 2: {total_dist_2}")

solve()
