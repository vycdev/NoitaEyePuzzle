"""W758F pre-note glance (17:58 UTC): aligned glyph equality masks of nine panel pairs, first 80 clocks."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w758flib as L

msg = json.loads(L.IN['messages.json'].read_bytes())['messages']
N = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
S = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
R = {s: msg[n]['values'] for s, n in zip(S, N)}
for a, b in [('E1', 'W1'), ('E1', 'E2'), ('W1', 'E2'), ('E4', 'E5'), ('E4', 'W4'), ('W4', 'E5'), ('E2', 'W2'),
             ('E3', 'W3'), ('W2', 'E3')]:
    x, y = R[a], R[b]
    print(a, b, ''.join('=' if x[i] == y[i] else '.' for i in range(min(len(x), len(y))))[:80])
