"""Literal consumer of the frozen980Finnish menu; no invented prefixes."""
from a30fn993_common import *
SHAPES={'1X':OPEN,'1_25X':[int(1.25*n)for n in OPEN],'SW':[24,24,24,5,9,5,40,40,40]}
def menus(rung):
 idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json');out=[]
 for kind in ['real','decoy']:
  entry=idx['A30_'+kind];p=ROOT/entry['path'];assert sha(p)==entry['sha256']
  rows=[json.loads(s)for s in p.read_text().splitlines()]
  out.append([e for e in rows if all(len(s or '')>=n for s,n in zip(e['prefixes'],SHAPES[rung]))])
 return tuple(out)
def crib(entry,rung):return [[ABC.index(c)for c in(s or '')[:n]]for s,n in zip(entry['prefixes'],SHAPES[rung])]
def counts():
 rows=[]
 for rung,shape in SHAPES.items():
  real,decoy=menus(rung);rows.append(dict(rung=rung,shape=shape,letters=sum(shape),usable_real=len(real),dropped_real=2000-len(real),usable_decoy=len(decoy),dropped_decoy=200-len(decoy),real_digest=digest(real),decoy_digest=digest(decoy)))
 write(R/'MENU_COUNTS993.json',dict(rows=rows,rule='Drop any entry lacking literal characters at any requested body length; never fill or extend.'))
 return rows
if __name__=='__main__':print(canon(counts()))
