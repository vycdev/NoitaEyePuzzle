"""Timed strict Eye-parent null construction and seed replay, Stage5 only."""
from m100_1169_nulls import *
if __name__=='__main__':
    spec=read(sys.argv[1])
    try:
        ct,cert=strict_null(spec['parent'],spec['seed']);again,cert2=strict_null(spec['parent'],spec['seed']);assert ct==again and cert==cert2
        write(sys.argv[2],dict(status='PASS',ciphertext=ct,certificate=cert,seed_replayed=True))
    except RuntimeError as e:write(sys.argv[2],dict(status='CAPPED',reason=str(e),seed_replayed=False))
