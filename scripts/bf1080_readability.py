"""A27v3 report-only via the preserved safe1076 reconstruction."""
from bf1080_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
 for b in [11,84]:
  src=OG/f'books/TRAIN{b}.txt';dst=G/f'books/TRAIN{b}.txt'
  if not dst.exists():shutil.copyfile(src,dst)
 model();assert sha(G/'lm27.npy')==read(OLD/'SCORER1076.json')['table']['sha256']
 write(R/'SCORER1080.json',dict(status='PASS',report_only=True,rule_sha256=V3_SHA,safe_route=pin(OLD/'SCORER1076.json'),table=pin(G/'lm27.npy'),implementation=pin(Path(__file__))))
