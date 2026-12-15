import numpy as np

a = np.arange(0, 20)

b = np.arange(20, 40)

c = np.arange(40, 60)

d = np.arange(60, 80)

e = np.arange(80, 100)

f = np.arange(100, 120)

DOWN = 3
NEXT_DS_START_INDEX = 0

#########################################
# a
#########################################
a_skipped = a[NEXT_DS_START_INDEX::DOWN]
print("a: ", a_skipped)

SKIPS = len(a_skipped) - 1
print(f"SKIPS: {SKIPS}")

ELEMENTS_REMAINING = len(a) - ( SKIPS * DOWN  + NEXT_DS_START_INDEX + 1)
print(f"ELEMENTS_REMAINING: {ELEMENTS_REMAINING}")

NEXT_DS_START_INDEX = DOWN - ELEMENTS_REMAINING - 1
print(f"NEXT_DS_START_INDEX: {NEXT_DS_START_INDEX}")
print()

#########################################
# b
#########################################
b_skipped = b[NEXT_DS_START_INDEX::DOWN]
print("b: ", b_skipped)

SKIPS = len(b_skipped) - 1
print(f"SKIPS: {SKIPS}")

ELEMENTS_REMAINING = len(b) - ( SKIPS * DOWN  + NEXT_DS_START_INDEX + 1)
print(f"ELEMENTS_REMAINING: {ELEMENTS_REMAINING}")

NEXT_DS_START_INDEX = DOWN - ELEMENTS_REMAINING - 1
print(f"NEXT_DS_START_INDEX: {NEXT_DS_START_INDEX}")
print()

#########################################
# c
#########################################
c_skipped = c[NEXT_DS_START_INDEX::DOWN]
print("c: ", c_skipped)

SKIPS = len(c_skipped) - 1
print(f"SKIPS: {SKIPS}")

ELEMENTS_REMAINING = len(c) - ( SKIPS * DOWN  + NEXT_DS_START_INDEX + 1)
print(f"ELEMENTS_REMAINING: {ELEMENTS_REMAINING}")

NEXT_DS_START_INDEX = DOWN - ELEMENTS_REMAINING - 1
print(f"NEXT_DS_START_INDEX: {NEXT_DS_START_INDEX}")
print()

#########################################
# d
#########################################
d_skipped = d[NEXT_DS_START_INDEX::DOWN]
print("d: ", d_skipped)

SKIPS = len(d_skipped) - 1
print(f"SKIPS: {SKIPS}")

ELEMENTS_REMAINING = len(d) - ( SKIPS * DOWN  + NEXT_DS_START_INDEX + 1)
print(f"ELEMENTS_REMAINING: {ELEMENTS_REMAINING}")

NEXT_DS_START_INDEX = DOWN - ELEMENTS_REMAINING - 1
print(f"NEXT_DS_START_INDEX: {NEXT_DS_START_INDEX}")
print()

exit()

NEXT_DS_START_INDEX = DOWN - ( len(a) - ( ( len(a_skipped) - 1 ) * DOWN + 1 ) ) - 1
b_skipped = b[NEXT_DS_START_INDEX::DOWN]
print(b_skipped)

NEXT_DS_START_INDEX = DOWN - ( len(b) - ( ( len(b_skipped) - 1 ) * DOWN + 1 ) ) - 1
c_skipped = c[NEXT_DS_START_INDEX::DOWN]
print(c_skipped)

NEXT_DS_START_INDEX = DOWN - ( len(c) - ( ( len(c_skipped) - 1 ) * DOWN + 1 ) ) - 1
d_skipped = d[NEXT_DS_START_INDEX::DOWN]
print(d_skipped)

NEXT_DS_START_INDEX = DOWN - ( len(d) - ( ( len(d_skipped) - 1 ) * DOWN + 1 ) ) - 1
e_skipped = e[NEXT_DS_START_INDEX::DOWN]
print(e_skipped)

NEXT_DS_START_INDEX = DOWN - ( len(e) - ( ( len(e_skipped) - 1 ) * DOWN + 1 ) ) - 1
f_skipped = f[NEXT_DS_START_INDEX::DOWN]
print(f_skipped)



# first_elem_index = 0
# last_elem_index = ( (len(a) - (first_elem_index + 1) ) // skip) * skip + first_elem_index
#
# first_elem_index = skip - ( len(a) - last_elem_index + 1) + 1


# last_elem_index = ( (len(b) - (first_elem_index + 1) )// skip) * skip  + first_elem_index
# first_elem_index = skip - ( len(b) - last_elem_index + 1) + 1
