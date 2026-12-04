"""Centered adjacent-pair singular directions for W228's alternate estimator."""

from ctypes import CDLL, POINTER, byref, c_char, c_double, c_int
from fractions import Fraction
from math import fsum, sqrt

from roles import PERIODS, TOLERANCE, count_contexts

LIBRARY = "/System/Library/Frameworks/Accelerate.framework/Accelerate"
LAPACK = CDLL(LIBRARY)
INT_PTR = POINTER(c_int)
DOUBLE_PTR = POINTER(c_double)
LAPACK.cblas_dgemm.argtypes = (
    c_int, c_int, c_int, c_int, c_int, c_int, c_double,
    DOUBLE_PTR, c_int, DOUBLE_PTR, c_int, c_double, DOUBLE_PTR, c_int,
)
LAPACK.cblas_dgemm.restype = None
LAPACK.dsyev_.argtypes = (
    POINTER(c_char), POINTER(c_char), INT_PTR, DOUBLE_PTR, INT_PTR,
    DOUBLE_PTR, DOUBLE_PTR, INT_PTR, INT_PTR,
)
LAPACK.dsyev_.restype = None


def top_direction(entries, height, width):
    design = (c_double * len(entries))(*entries)
    gram = (c_double * (height * height))()
    LAPACK.cblas_dgemm(101, 111, 112, height, height, width, 1, design, width,
                       design, width, 0, gram, height)
    width_sym = c_int(height)
    job, upper = c_char(b"V"), c_char(b"U")
    spectrum = (c_double * height)()
    workspace_size = c_int(3 * height)
    workspace = (c_double * workspace_size.value)()
    info = c_int()
    LAPACK.dsyev_(byref(job), byref(upper), byref(width_sym), gram, byref(width_sym), spectrum,
                  workspace, byref(workspace_size), byref(info))
    if info.value != 0:
        raise ArithmeticError(f"LAPACK dsyev returned {info.value}")
    return list(spectrum), list(gram[(height - 1) * height:])


def singular_roles(rows):
    glyphs = sorted(rows)
    if len(glyphs) <= 1:
        return dict.fromkeys(glyphs, 0), {"state": "too few rows"}
    columns = sorted(set().union(*(row.keys() for row in rows.values())))
    r = [sum(rows[glyph].values()) for glyph in glyphs]
    c = [sum(row[column] for row in rows.values()) for column in columns]
    total = sum(r)
    by_row = [
        [(rows[glyph][column] - row_sum * col_sum / total) / sqrt((row_sum + 3) * (col_sum + 3))
         for column, col_sum in zip(columns, c)]
        for glyph, row_sum in zip(glyphs, r)
    ]
    levels, vector = top_direction([x for row in by_row for x in row], len(glyphs), len(columns))
    lead = levels[-1]
    gap = lead - levels[-2]
    amplitudes = [abs(value) for value in vector]
    pivot = next(i for i, size in enumerate(amplitudes) if size >= max(amplitudes) - TOLERANCE)
    if vector[pivot] < 0:
        vector = [-value for value in vector]
    forward = [fsum(row[i] * v for row, v in zip(by_row, vector)) for i in range(len(columns))]
    rebuild = [fsum(a * b for a, b in zip(row, forward)) for row in by_row]
    residual = sqrt(fsum((value - lead * v) ** 2 for value, v in zip(rebuild, vector)))
    if residual > 1e-10 * max(1.0, lead):
        raise ArithmeticError("Leading eigenvector residual exceeds the frozen precision")
    degenerate = lead <= 0 or gap <= 1e-10 * max(1.0, lead)
    return (
        dict.fromkeys(glyphs, 0) if degenerate else
        dict(zip(glyphs, (int(coefficient > TOLERANCE) for coefficient in vector))),
        {"state": "degenerate" if degenerate else "split", "top": lead, "gap": gap,
         "residual": residual, "vector": vector},
    )


def fit_period(packet, period):
    a, b = packet["split"]
    bodies = packet["bodies"]
    past = count_contexts(bodies[:a], period, -1)
    future = count_contexts(bodies[a:b], period, 1)
    seen = [{glyph for body in bodies[b:] for glyph in body[phase::period]} for phase in range(period)]
    anchors = packet["anchors"][str(period)]
    overlap = majority = bins = 0
    phases = []
    for phase in range(period):
        left, left_algebra = singular_roles(past[phase])
        right, right_algebra = singular_roles(future[phase])
        both = sorted(left.keys() & right.keys())
        flip = int(sum(left[glyph] != right[glyph] for glyph in both) > len(both) / 2)
        anchor = anchors[phase]
        orient = 0 if anchor is None else 1 - left[anchor]
        left = {glyph: cls ^ orient for glyph, cls in left.items()}
        right = {glyph: cls ^ orient ^ flip for glyph, cls in right.items()}
        eligible = [
            glyph for glyph in both if glyph in seen[phase] and
            min(sum(past[phase][glyph].values()), sum(future[phase][glyph].values())) >= 3
        ]
        overlap += sum(left[glyph] == right[glyph] for glyph in eligible)
        n = len(eligible)
        iv, ov = sum(left[g] for g in eligible), sum(right[g] for g in eligible)
        majority += max(iv, ov, n - iv, n - ov)
        bins += n
        phases.append({
            "incoming": [[g, c] for g, c in left.items()], "outgoing": [[g, c] for g, c in right.items()],
            "align": flip, "signed": anchor is not None, "eligible": eligible,
            "algebra": [left_algebra, right_algebra],
        })
    return {
        "score": str(Fraction(overlap - majority, bins)) if bins else None,
        "eligible": bins, "agreements": overlap, "majority": majority, "phases": phases,
    }


def infer(packet):
    fitted = {}
    for period in PERIODS:
        try:
            fitted[str(period)] = fit_period(packet, period)
        except ArithmeticError as err:
            fitted[str(period)] = {"incomplete": str(err)}
    return fitted
