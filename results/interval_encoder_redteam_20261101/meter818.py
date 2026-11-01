"""Shared non-scientific hard guard for materialized wire labels, including failures."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent
PRIOR=sum(json.loads(p.read_bytes())['labels'] for p in D.glob('LABELS_*.json'))
COUNT=0
def emit():
    global COUNT
    COUNT+=1
    if PRIOR+COUNT>100000: raise ArithmeticError('total emitted-label guard')
