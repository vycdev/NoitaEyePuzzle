"""Glyph-only window discovery and separate practice truth measurements."""
from collections import Counter
import subprocess

from ft1578_runtime import ROOT
from fs1883_geometry import Detector as HistoricalDetector, scan
from jp1746_model import Components

FIELDS = ("left_message", "left_start", "right_message", "right_start", "length")


class Detector(HistoricalDetector):
    def __init__(self, directory):
        # Use the untrimmed supports from the committed 1279/1761/1884 scan.
        import ctypes
        from fs1883_geometry import Hit

        target = directory / "eg1279_detector.dylib"
        if not target.exists():
            subprocess.run(["clang++", "-std=c++17", "-O3", "-dynamiclib",
                            str(ROOT / "scripts/eg1279_detect.cpp"), "-o", str(target)],
                           check=True, timeout=60)
        self.library = ctypes.CDLL(str(target))
        self.discover = self.library.discover
        self.discover.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.POINTER(Hit), ctypes.c_int]
        self.discover.restype = ctypes.c_int


def equalities(windows):
    for i, s, j, t, width in windows:
        for off in range(width):
            yield (i, s + off), (j, t + off)


def agrees(plain, edges):
    return all(plain[i][s] == plain[j][t] for (i, s), (j, t) in edges)


def project(plain, windows):
    """Apply the 1942 practice source's whole-window component projection."""
    components = Components()
    for a, b in equalities(windows):
        components.join(a, b)
    result = [line[:] for line in plain]
    for group in components.groups():
        i, s = min(group)
        for j, t in group:
            result[j][t] = plain[i][s]
    assert agrees(result, equalities(windows))
    return result


def audit(detector, ciphertext, plain, truth):
    found = detector(ciphertext)
    assert found == scan(ciphertext)
    wanted = set(equalities(truth))
    observed = set(equalities(found))
    equal = {edge for edge in observed if agrees(plain, [edge])}
    assert agrees(plain, wanted)
    return dict(detected=found, planted_cells=len(wanted), detected_cells=len(observed),
                recovered_planted_cells=len(wanted & observed), equal_detected_cells=len(equal),
                exact_windows=sum(agrees(plain, equalities([w])) for w in found),
                false_equalities=sorted(observed - equal),
                planted_lengths=dict(Counter(w[-1] for w in truth)))
