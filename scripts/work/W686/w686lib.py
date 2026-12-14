"""W686 shared helpers: messages, Park-Miller shuffles, Noita seeding, Eye placement."""
import json, csv, hashlib, ast, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import noita_native_rng as ref

P = 2147483647
ORDER = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
NAMES = ['E1','W1','E2','W2','E3','W3','E4','W4','E5']
S0 = 234899046
H_AFTER = 278659395
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]

def load_messages(path=os.path.join(HERE, 'messages.json'), tri=os.path.join(HERE, 'trigrams.csv')):
    m = json.load(open(path))['messages']
    msgs = [list(m[k]['values']) for k in ORDER]
    # independent replay from trigrams.csv
    rows = {}
    for r in csv.DictReader(open(tri)):
        rows.setdefault(r['message'], []).append((int(r['index']), int(r['value'])))
    for k, v in zip(ORDER, msgs):
        t = [val for _, val in sorted(rows[k])]
        assert t == v, k
    assert [v[0] for v in msgs] == C0
    return msgs

def step(s):
    return s * 16807 % P

def R(i, s):   # nearest: round(i*s/p)
    return (i * s + P // 2) // P

def F(i, s):   # inclusive floor((i+1)*s/p)
    return ((i + 1) * s) // P

def shuffle(deck, s, idx=R):
    """Descending Fisher-Yates over a copy of deck from state s (one step before each draw).
    Returns (deck, state after)."""
    d = list(deck)
    for i in range(len(d) - 1, 0, -1):
        s = step(s)
        j = idx(i, s)
        d[i], d[j] = d[j], d[i]
    return d, s

def check_D():
    D, h = shuffle(range(83), S0, R)
    assert D[74:] == C0 and h == H_AFTER
    return D

# ---- placement (reimplemented from the W674 description, checked against EXAMPLE_LOCATIONS.csv)
def masks():
    info = json.load(open(os.path.join(HERE, 'MAP_AND_COMMUNITY.json')))
    b = open(os.path.join(HERE, 'w674', 'lymmsbinoculars.py'), 'rb').read()
    if b'\r\n' not in b:
        assert hashlib.sha256(b.replace(b'\n', b'\r\n')).hexdigest() == info['original_tool']['sha256']
    else:
        assert hashlib.sha256(b).hexdigest() == info['original_tool']['sha256']
    arr = None
    for st in ast.parse(b).body:
        if isinstance(st, ast.Assign) and getattr(st.targets[0], 'id', None) == 'map_ng':
            arr = ast.literal_eval(st.value.args[0])
    base = [v for row in arr for v in row]
    out = []
    for archive in info['archives']:
        mm = base.copy()
        for delta in archive['original_mask_differences']:
            idx = 70 * delta['y'] + delta['x']
            assert mm[idx] == delta['original_mask']
            mm[idx] = delta['reconstruction']
        assert hashlib.sha256(bytes(mm)).hexdigest() == archive['mask_sha256']
        out.append((archive.get('build', archive.get('name')), mm))
    return out

SCALE = ref.SCALE
def placement(w, mask):
    """Return {slot_id: (x, y)} for ids 0..8 (0,2,4,6,8 east E1..E5; 1,3,5,7 west W1..W4)."""
    z = w ^ 0xe4bc7e0
    s = ref.step(z if z < P else z // 2)
    res = {}
    for k in range(5):
        for _ in range(1000):
            s = ref.step(s); i = int(s * SCALE * 70)
            s = ref.step(s); j = int(s * SCALE * 48)
            if mask[j * 70 + i]:
                res[2 * k] = (35840 + 512 * i - 17920 + 48, 512 * j - 7168 + 64)
                if k < 4:
                    res[2 * k + 1] = (-35840 + 512 * i - 17920 + 48, 512 * j - 7168 + 64)
                break
    return res

def advance(s, d):
    return s * pow(16807, d, P) % P
