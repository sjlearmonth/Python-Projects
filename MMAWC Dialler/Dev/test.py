import numpy as np

# esr_ref  = np.array([+1.00, -2.00, +3.00, -4.00, +5.00, -6.00, +7.00, -08.00, +09.00])
esr_ref  = np.array([1, -2, -3, 4, -5])

# esr_cand = np.array([+1.25, -2.50, +3.75, -5.00, +6.25, -7.50, +8.75, -10.00, +11.25])
esr_cand = np.array([1, -2, 3, 4, -5])

pos_mask = (esr_ref > 0) & (esr_cand > 0)
neg_mask = (esr_ref < 0) & (esr_cand < 0)

sign_mismatch = np.any(
    ((esr_ref > 0) & (esr_cand < 0)) |
    ((esr_ref < 0) & (esr_cand > 0))
)

print(f"pos_mask: {pos_mask}")
print(f"neg_mask: {neg_mask}")
print(f"sign_mismatch: {sign_mismatch}")
exit()

neg_mask = (esr_ref < 0) & (esr_cand < 0)

print(f"neg_mask: {neg_mask}")

pos_amp_ratios = esr_ref[pos_mask] / esr_cand[pos_mask]

print(f"pos_amp_ratios: {pos_amp_ratios}")

pos_ratio_diffs = np.abs(np.diff(pos_amp_ratios))

print(f"pos_ratio_diffs: {pos_ratio_diffs}")

pos_ratio_diffs[pos_ratio_diffs == 0] = 0.0

print(f"pos_ratio_diffs: {pos_ratio_diffs}")