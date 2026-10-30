"""Completed428 menu, unchanged except step444 development identity tags.

Historical discovery is documented in completed428. No new carrier selection
is performed in step444. Attribution is pinned separately.
"""
def window(i, j, start, other_start, length):
    return dict(i=i, j=j, start=start, other_start=other_start, length=length)


def menu():
    specs = [
        ('no_blocks', 3, [[0, 1, 0, 2]]*3, [-1]*3, []),
        ('zero_fill_boundary', 3, [[0, 1, 0]]*3, [-1]*3, [window(0, 1, 0, 0, 1)]),
        ('positive_weight_variation', 3, [[0, 1, 0, 2]]*3, [-1]*3, [window(0, 1, 0, 0, 1)]),
        ('overlapping_windows', 4, [[0, 1, 2, 0, 1, 3]]*3, [0]*3,
         [window(0, 1, 1, 1, 3), window(0, 2, 2, 2, 3)]),
        ('fixed_block_intersections', 5, [[0, 1, 2, 3, 4, 0]]*3, [0, 1, 0],
         [window(0, 1, 0, 0, 3), window(1, 2, 1, 1, 3)]),
        ('disconnected_histograms', 3, [[0, 1, 0, 1], [0, 2, 0, 2], [2, 1, 2, 1]], [-1]*3,
         [window(0, 2, 2, 1, 1), window(0, 1, 0, 3, 1)]),
    ]
    return [dict(name=name, N=N, S=S, OPEN=op, H=H, cap=100000,
                 trial=478000000+i, id='K0', language='artificial')
            for i, (name, N, S, op, H) in enumerate(specs)]
