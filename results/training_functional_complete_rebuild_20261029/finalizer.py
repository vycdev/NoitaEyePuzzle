"""Strict JSON/hash loading and final status classification."""
import hashlib,json
from pathlib import Path
from validators import classify

def load(path,sha256):
    try:
        raw=Path(path).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=sha256: return None
        x=json.loads(raw)
        if not isinstance(x,dict): return None
        return x
    except (OSError, ValueError, UnicodeDecodeError): return None

def finish(path,digest,verify):
    item=load(path,digest)
    if item is None: return 'BLOCKED_INPUT'
    try:
        certified,physical,full=verify(item)
        return classify(True,certified,physical,full)
    except (KeyError,TypeError,ValueError): return 'DISCREPANCY'
