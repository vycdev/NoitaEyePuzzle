"""Small receipts for reproducible ignored data and sources. No input dumps."""
import sys
import scipy
from base import np, receipt, ROOT, WORK, HERE, TMP, dump, LANG, CELLS

arrays = ['other.npz','more.npz','matched.npy']+[f'partition-{l}.npy' for l in LANG]
for lang,m in CELLS:
    for stage in ('train','cal','own'):
        arrays.extend([f'{stage}-{lang}{m}.npy',f'large-{lang}{m}-{stage}.npy'])
    arrays.extend(f'aware-{lang}{m}-{v}.npy' for v in ('last','suffix'))
sources = [WORK/f for f in ('W771/w771lib.py','W778/bitspace.py','W778/exact_null.py')]
sources += sorted(HERE.glob('*.py'))+[HERE/'reproduce.sh']
dump('manifest',dict(command='sh scripts/work/W794/reproduce.sh',
                     python=sys.version, numpy=np.__version__, scipy=scipy.__version__,
                     inputs='inputs.json', seed='794 plus script labels',
                     sources={str(p.relative_to(ROOT)):receipt(p) for p in sources},
                     generated={p:receipt(TMP/p) for p in arrays+['w758flib.py']}))
