"""Fixed three-class book language model; no ciphertext or answers at training."""
import itertools, math, re, unicodedata
import numpy as np

MAP = {'0': 'AEIOUYÄÖÅ', '1': 'BCDFGHJKLMNPQRSTVWXZ', '2': 'SPACE'}
PERMS = list(itertools.permutations(range(3)))

def normalize(raw):
    text = unicodedata.normalize('NFC', raw.decode('utf-8-sig')).upper()
    start = re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n', text)
    if start: text = text[start.end():]
    end = re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG', text)
    if end: text = text[:end.start()]
    text = re.sub('[^A-ZÄÖÅ]+', ' ', text).strip()
    return np.fromiter((2 if c == ' ' else 0 if c in MAP['0'] else 1 for c in text), dtype=np.uint8)

def train(sequences, alpha=.5):
    counts = [np.zeros(3**n, dtype=np.int64) for n in range(1,6)]
    for seq in sequences:
        x = np.asarray(seq, dtype=np.int64)
        for n in range(1,6):
            if len(x)<n: continue
            codes = np.zeros(len(x)-n+1, dtype=np.int64)
            for j in range(n): codes = 3*codes+x[j:j+len(codes)]
            counts[n-1] += np.bincount(codes, minlength=3**n)
    logs = []
    for c in counts:
        cc = c.reshape(-1,3)
        logs.append(np.log2((cc+alpha)/(cc.sum(axis=1,keepdims=True)+3*alpha)).ravel().tolist())
    return dict(alpha=alpha, log2_tables=logs, symbols=sum(map(len,sequences)))

def log2_prob(model, bodies, order, perm=None):
    total = 0.
    tables = model['log2_tables']
    for body in bodies:
        context=0
        for t, value in enumerate(body):
            x = int(value) if perm is None else perm[int(value)]
            n = min(order,t+1)
            code=3*context+x
            total += tables[n-1][code]
            context=code % (3**min(order-1,t+1))
    return total

def anonymous_score(model, bodies, order):
    scores=[log2_prob(model,bodies,order,p) for p in PERMS]
    top=max(scores)
    # Uniform global naming prior, not six independent body namings.
    return top+math.log2(sum(2**(x-top) for x in scores))-math.log2(6)

def entropy(logweights):
    finite=[x for x in logweights if math.isfinite(x)]
    if not finite:return None
    top=max(finite); w=[2**(x-top) for x in finite];z=sum(w)
    return -sum((v/z)*math.log2(v/z) for v in w if v)
