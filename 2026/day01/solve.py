from collections import Counter

with open('aoc/input_2026_1.txt') as f:
    lines = [l.strip() for l in f if l.strip()]
print('lines:', len(lines))
nums = [int(l) for l in lines]
c = Counter(nums)
print('most common:', c.most_common(5))
top3 = [n for n, _ in c.most_common(3)]
print('top3:', top3)
print('product:', top3[0] * top3[1] * top3[2])
