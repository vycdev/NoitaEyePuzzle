"""Literal symbol registers and checked inverses, independent of both counters."""
def label(s, A):
    out = 0
    for v in s:
        assert 0 <= v < A
        out = out*A + v
    return out

def unlabel(v, A, k):
    if not isinstance(v, int) or not 0 <= v < A**k:
        raise ValueError('label outside tuple alphabet')
    s = []
    for _ in range(k):
        s.append(v % A); v //= A
    return list(reversed(s))

def encode(inputs, pre, A, timing):
    s = list(pre); trace = []; out = []
    assert s and timing in ('OLD', 'UPDATED')
    for a in inputs:
        assert 0 <= a < A
        before = s[:]; s = s[1:] + [a]
        y = label(before if timing == 'OLD' else s, A)
        out.append(y)
        trace.append({'before': before, 'input': a, 'after': s[:], 'output': y})
    return {'outputs': out, 'trace': trace, 'final': s,
            'flush': label(s, A)}

def decode(outputs, pre, A, timing, final=None, flush=None):
    s = list(pre); k = len(s); n = len(outputs)
    if final is not None:
        if len(final) != k or any(not 0 <= a < A for a in final):
            raise ValueError('bad final tuple')
        final = list(final)
    if flush is not None:
        f = unlabel(flush, A, k)
        if final is not None and final != f:
            raise ValueError('conflicting final tuple/flush')
        final = f
    if n == 0:
        if final is not None and final != s:
            raise ValueError('empty final mismatch')
        return []
    tuples = [unlabel(y, A, k) for y in outputs]
    x = []
    if timing == 'UPDATED':
        for got in tuples:
            a = got[-1]
            if s[1:] + [a] != got:
                raise ValueError('updated overlap')
            x.append(a); s = got
    elif timing == 'OLD':
        if final is None:
            raise ValueError('OLD needs final tuple or flush')
        for t, got in enumerate(tuples):
            if got != s:
                raise ValueError('old initial/overlap')
            nxt = tuples[t+1] if t+1 < n else final
            a = nxt[-1]
            if got[1:] + [a] != nxt:
                raise ValueError('old final/overlap')
            x.append(a); s = nxt
    else:
        raise ValueError('bad timing')
    if final is not None and s != final:
        raise ValueError('final mismatch')
    return x

def witness(mask, n, prefix, k, timing, A):
    # Nonconstant source/prehistory. A differing value is always legal for A>=2.
    pre = [(j*3+1) % A for j in range(k)]
    left = [(j*j+2*j+1) % A for j in range(n)]
    right = [(a+1) % A if j >= prefix and (mask >> (j-prefix)) & 1 else a
             for j, a in enumerate(left)]
    l = encode(left, pre, A, timing); r = encode(right, pre, A, timing)
    return {'A': A, 'mask': mask, 'prehistory': pre, 'left': left,
            'right': right, 'left_encoding': l, 'right_encoding': r}

def check_witness(w, n, prefix, k, timing, target):
    A = w['A']; pre = w['prehistory']; left = w['left']; right = w['right']
    assert len(pre) == k and len(left) == len(right) == n
    assert left[:prefix] == right[:prefix]
    mask = sum((a != b) << (j-prefix) for j,(a,b) in enumerate(zip(left,right)) if j >= prefix)
    assert mask == w['mask']
    for side, x in [('left', left), ('right', right)]:
        enc = w[side+'_encoding']
        assert enc == encode(x, pre, A, timing)
        assert decode(enc['outputs'], pre, A, timing, final=enc['final']) == x
        assert decode(enc['outputs'], pre, A, timing, flush=enc['flush']) == x
        assert decode(enc['outputs'], pre, A, timing, final=enc['final'], flush=enc['flush']) == x
    got = sum((a != b) << j for j,(a,b) in enumerate(zip(w['left_encoding']['outputs'], w['right_encoding']['outputs'])))
    assert got == target
