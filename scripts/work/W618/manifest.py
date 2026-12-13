from test import *
paths=[B/x for x in ['cases','pairs','raw']]+[B/(x+'.out') for x in
       'switch rotate recheck merge mergecheck distance split splitcheck refine verify classes enumerate classgrid gridverify local localcheck free freecheck'.split()]
paths+=[Path('data/derived/messages.json'),Path('data/derived/trigrams.csv'),
        Path('data/reference_texts/kalevala_english_pg5186.txt'),
        Path('data/reference_texts/kalevala_finnish_pg7000.txt'),
        Path('scripts/work/W532/prepare.py'),Path('scripts/corpus.py'),Path('scripts/work/W372/samples.py'),Path('scripts/work/W214/source.py')]
manifest={str(p):dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths}
(O/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
