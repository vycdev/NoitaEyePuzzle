"""Single-threaded postings kernels for the Noita phrase scan."""

import ctypes
from functools import cache
from hashlib import sha256
import subprocess

import numpy as np

from ps1877_receipts import WORK


SOURCE = r"""
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <vector>

using I = std::int32_t;
using U = std::uint64_t;
using B = std::uint8_t;

extern "C" std::size_t view(
    const U* keys, const I* positions, std::size_t n,
    const I* ordinal, const I* remaining, I offset, I length,
    U* out_keys, I* out_ids
) {
    std::size_t count = 0;
    for (std::size_t i = 0; i < n; ++i) {
        I p = positions[i] - offset;
        if (p < 0) continue;
        I id = ordinal[p];
        if (id >= 0 && remaining[id] >= length) {
            out_keys[count] = keys[i];
            out_ids[count++] = id;
        }
    }
    return count;
}

extern "C" U support(
    const U* x, const I* a, std::size_t n, const U* y, const I* b, std::size_t m,
    const I* starts, I shift_x, I shift_y, B* present
) {
    std::size_t j = 0;
    U total = 0;
    for (std::size_t i = 0; i < n && j < m;) {
        while (j < m && y[j] < x[i]) ++j;
        std::size_t end_i = i + 1;
        while (end_i < n && x[end_i] == x[i]) ++end_i;
        if (j < m && y[j] == x[i]) {
            std::size_t end_j = j + 1;
            while (end_j < m && y[end_j] == x[i]) ++end_j;
            for (; i < end_i; ++i) {
                bool singleton_self = end_j - j == 1 && starts[a[i]] + shift_x == starts[b[j]] + shift_y;
                if (!singleton_self) {
                    present[a[i]] = 1;
                    total += end_j - j;
                }
            }
            j = end_j;
        }
        i = end_i;
    }
    return total;
}

extern "C" std::size_t intersect(
    const I* x, std::size_t n, const I* y, std::size_t m, I* out
) {
    std::size_t i = 0, j = 0, k = 0;
    while (i < n && j < m) {
        if (x[i] < y[j]) ++i;
        else if (y[j] < x[i]) ++j;
        else {
            out[k++] = x[i++];
            ++j;
        }
    }
    return k;
}

static U mix(U key) {
    key = (key ^ (key >> 30)) * 0xbf58476d1ce4e5b9ULL;
    key = (key ^ (key >> 27)) * 0x94d049bb133111ebULL;
    return key ^ (key >> 31);
}

extern "C" void project(
    const U* x, std::size_t n, const U* y, std::size_t m, B* a, B* b
) {
    std::size_t size = 2;
    while (size < 2 * n) size <<= 1;
    std::vector<U> keys(size);
    std::vector<B> used(size);
    auto locate = [&](U key) {
        std::size_t p = mix(key) & (size - 1);
        while (used[p] && keys[p] != key) p = (p + 1) & (size - 1);
        return p;
    };
    for (std::size_t i = 0; i < n; ++i) {
        std::size_t p = locate(x[i]);
        keys[p] = x[i];
        used[p] = 1;
    }
    for (std::size_t j = 0; j < m; ++j) {
        std::size_t p = locate(y[j]);
        if (used[p]) {
            used[p] = 2;
            b[j] = 1;
        }
    }
    for (std::size_t i = 0; i < n; ++i) a[i] = used[locate(x[i])] == 2;
}
"""


@cache
def library():
    signature = sha256(SOURCE.encode()).hexdigest()[:16]
    path = WORK / f"postings-{signature}.dylib"
    if not path.is_file():
        source = path.with_suffix(".cpp")
        source.write_text(SOURCE)
        subprocess.run(["clang++", "-O3", "-std=c++17", "-dynamiclib", str(source), "-o", str(path)],
                       check=True, timeout=45)
    dylib = ctypes.CDLL(str(path.resolve()))
    ptr, size, num = ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int32
    specifications = {
        "view": ([ptr, ptr, size, ptr, ptr, num, num, ptr, ptr], size),
        "support": ([ptr, ptr, size, ptr, ptr, size, ptr, num, num, ptr], ctypes.c_uint64),
        "intersect": ([ptr, size, ptr, size, ptr], size),
        "project": ([ptr, size, ptr, size, ptr, ptr], None),
    }
    for name, (args, returns) in specifications.items():
        function = getattr(dylib, name)
        function.argtypes, function.restype = args, returns
    return dylib


def view(keys, positions, ordinal, remaining, offset, length):
    new_keys = np.empty(len(keys), dtype=np.uint64)
    new_ids = np.empty(len(keys), dtype=np.int32)
    n = library().view(keys.ctypes.data, positions.ctypes.data, len(keys),
                       ordinal.ctypes.data, remaining.ctypes.data, offset, length,
                       new_keys.ctypes.data, new_ids.ctypes.data)
    return new_keys[:n].copy(), new_ids[:n].copy()


def support(own, other, starts, p, q):
    present = np.zeros(len(starts), dtype=np.uint8)
    total = library().support(own.keys.ctypes.data, own.ids.ctypes.data, len(own.ids),
                              other.keys.ctypes.data, other.ids.ctypes.data, len(other.ids),
                              starts.ctypes.data, p, q, present.ctypes.data)
    return np.flatnonzero(present).astype(np.int32), total


def intersect(a, b):
    out = np.empty(min(len(a), len(b)), dtype=np.int32)
    n = library().intersect(a.ctypes.data, len(a), b.ctypes.data, len(b), out.ctypes.data)
    return out[:n]


def project(a, b):
    if len(a) > len(b):
        y, x = project(b, a)
        return x, y
    left, right = np.zeros(len(a), dtype=np.bool_), np.zeros(len(b), dtype=np.bool_)
    library().project(a.ctypes.data, len(a), b.ctypes.data, len(b), left.ctypes.data, right.ctypes.data)
    return left, right
