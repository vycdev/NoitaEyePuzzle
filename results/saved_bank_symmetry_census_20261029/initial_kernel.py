"""Independent pairwise equality-kernel oracle, sealed before codec inspection."""
def first_conflict(a, b):
    assert len(a) == len(b)
    for i in range(len(a)):
        for j in range(i):
            if (a[i] == a[j]) != (b[i] == b[j]):
                return i, j
    return len(a), None
