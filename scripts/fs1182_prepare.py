from fs1182_common import *
assert child('scripts/fs1182_sources.py',[],100,'reserved_public_books')['reason']=='EXIT'
subprocess.run([PY,'scripts/fs1182_hybrid_controls.py'],check=True)
subprocess.run([PY,'scripts/fs1182_hybrid_pilot.py'],check=True)
