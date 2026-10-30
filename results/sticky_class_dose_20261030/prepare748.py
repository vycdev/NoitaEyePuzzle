"""Rebuild only the pinned public/code closure; never inspect Eye bodies."""
import os,sys
sys.dont_write_bytecode=True
import pathlib,json,hashlib,shutil,datetime,subprocess
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(P/n).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def run():
 for n in ('tmp','cache','public','closure'): (G/n).mkdir(parents=True,exist_ok=True)
 old=ROOT/'results/source_budget_dose_20261030';records=[]
 auth=json.loads((old/'AUTHENTICATION.json').read_text())
 for r in auth['files']:
  name=r['path'];marker='/generated/closure/';pub='/generated/public/'
  if marker in name:
   rel=name.split(marker,1)[1];src=ROOT/'results/r63_held_out_card_20261030/reused611'/rel;dst=G/'closure'/rel
  elif pub in name:
   rel=name.split(pub,1)[1];candidates=[ROOT/rel,pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/rel]
   src=next((p for p in candidates if p.is_file()),None)
   if src is None:raise FileNotFoundError(rel)
   dst=G/'public'/rel
  else:continue
  assert src.stat().st_size==r['bytes'] and sha(src)==r['sha256'],str(src)
  dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
  records.append(dict(source=str(src),destination=str(dst.relative_to(ROOT)),bytes=r['bytes'],sha256=r['sha256']))
 for n in ('machine740.cjs','source743.cjs'):
  shutil.copyfile(old/n,P/n);records.append(dict(source=str(old/n),destination=str((P/n).relative_to(ROOT)),sha256=sha(P/n)))
 # Only BASELINE is called. Correct the unused historical cache bug in this owned copy.
 s=(P/'source743.cjs').read_text().replace('book.id','book.book');(P/'source748.cjs').write_text(s)
 shutil.copyfile(ROOT/'results/repeat_map_instrument_redteam_20261030/instrument746.cpp',P/'instrument748.cpp')
 s=(ROOT/'results/repeat_map_instrument_redteam_20261030/instrument746.py').read_text()
 # Keep the independent physical/slow detector/floor implementation, with task paths.
 s=s.replace("2026-10-30T20:41:50+00:00","2026-10-30T21:36:33+00:00").replace('CAP=12600','CAP=14400').replace('instrument746.dylib','instrument748.dylib')
 (P/'instrument748.py').write_text(s)
 shutil.copyfile(ROOT/'results/sparse_reader_dose_20261030/physical740.py',P/'physical748.py')
 # Separate Python slow floor routine, without the old study runner/imports.
 s=(ROOT/'results/r63_held_out_card_20261030/reused611/audit611.py').read_text();a=s.index('def slow_detect');b=s.index('\ndef main():')
 s='import collections,itertools\nfrom types import SimpleNamespace\nT=SimpleNamespace(FLOORS='+repr({'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25})+')\n'+s[a:b]
 (P/'slow748.py').write_text(s)
 env=os.environ.copy();env.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(P/'instrument748.cpp'),'-o',str(G/'instrument748.dylib')],env=env,check=True)
 save('AUTHENTICATION.json',dict(status='PASS',files=records,baseline='745 unchanged TB3 source; BASELINE only; actual book.book in owned unused lexicon',machine='byte-copy machine740.cjs; positive dials in machine748.cjs',excluded=['steps744 and747 notes/results','raw Eye','scratch','rival_scale_discovery generated']))
 save('START.json',dict(utc='2026-10-30T21:36:33Z',deadline='2026-10-31T01:36:33Z',research_stop='2026-10-31T01:11:33Z',clock='UTC elapsed charged as awake on owner-described never-sleeping Mac',threads=1,python='/Users/vycdev/eyeloop/venv/bin/python',namespace=748000000))
 save('REPAIRS.json',dict(pre_main_no_value=[],post_main_no_value=[],wrong_value=[],formatting=[],bookkeeping=[]))
 print(json.dumps(dict(status='PASS',closure_files=len(records))))
if __name__=='__main__':run()
