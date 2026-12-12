"""Independent per-residue inverse and self-contained chronological encryption."""
from string import ascii_uppercase
import sys
from pathlib import Path
sys.path.insert(0, 'scripts/work/W004')
from replay import read_trigram_digits

A = ascii_uppercase + "ÅÄÖ " + ''.join(map(chr,range(33,65))) + "[\\]^_`abcdefghijklmno"
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']


def carrier():
    table = read_trigram_digits(Path('data/derived/trigrams.csv'))
    rows = [table[n] for n in NAMES]
    order = sorted(set().union(*(row[1:] for row in rows)))
    return rows, order


def strands(c, key, s, mode):
    m = len(key)
    out = [None]*len(c)
    for i, letter in enumerate(key):
        prev = ord(letter)-65
        for t in range(i,len(c),m):
            shift = prev
            if mode == 'M' and t >= m:
                shift += c[t-1]
            x = ((c[t]-shift) if s == 1 else (shift-c[t])) % len(A)
            out[t] = A[x]
            prev = c[t] if mode == 'C' else x
    return ''.join(out)


def encrypt(text, key, s, mode):
    queue = list(map(A.index,key))
    result = []
    for i,ch in enumerate(text):
        n = A.index(ch)
        v = queue.pop(0)
        if i >= len(key) and mode == 'M':
            v += result[-1]
        result.append((v+n if s>0 else v-n)%83)
        queue.append(result[-1] if mode == 'C' else n)
    return result


def impulse(n, j, m, s, mode):
    # Coefficients of s*(1-z)/(1+s*z^m), s/(1+s*z^m), or s*(1-z^m).
    a = [0]*n
    if mode == 'C':
        a[j] = s
        if j+m<n:
            a[j+m] = -s
    else:
        for k,t in enumerate(range(j,n,m)):
            a[t] = s*(-s)**k
        if j+1>=m:
            if mode == 'M':
                for k,t in enumerate(range(j+1,n,m)):
                    a[t] = -s*(-s)**k
    return [v%83 for v in a]
