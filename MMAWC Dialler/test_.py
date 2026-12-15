import numpy as np

a = np.random.uniform(-1.0, 1.0, 100).astype(np.float32)

# b = np.random.uniform(-1.0, 1.0, 100).astype(np.float32)
b = a / 0.8

# Select indices where both arrays contain positive values
mask_pos = (a > 0) & (b > 0)
mask_neg = (a < 0) & (b < 0)

# Divide only the selected elements
result_pos = a[mask_pos] / b[mask_pos]
print("result_pos")
print(result_pos)
print()

pos_diffs = -np.diff(result_pos)
pos_diffs[pos_diffs == 0] = 0.0
print("pos_diffs")
print(pos_diffs)
print()

result_neg = a[mask_neg] / b[mask_neg]
print("result_neg")
print(result_neg)
print()

neg_diffs = np.diff(result_neg)
print("neg_diffs")
print(neg_diffs)
print()
