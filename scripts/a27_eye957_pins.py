#!/usr/bin/env python3
"""Verify frozen packages, runner and public caches without Eye input access."""
from a27_eye957_common import *
import shutil

def main():
 t=time.monotonic();rows=[];files={};old=ROOT/'results/a27_speed_20261102'
 for rule in ['H2','T1','H3','B2']:
  pin=read(old/f'PACKAGE_FREEZE_{rule}.json');mismatch=[]
  for path,expect in pin['files'].items():
   actual=sha(ROOT/path);files[path]=actual
   if actual!=expect:mismatch.append(path)
  gate=next(old.glob(f'GATE_{rule}_A27_R*.md'));assert sha(gate)==pin['gate_sha256']
  assert sha(old/'READABILITY_V3.md')==pin['rule_sha256']
  rows.append(dict(rule=rule,label='FAILED_CONTROL'if mismatch else'PINS_PASS',mismatches=mismatch,files=len(pin['files']),package_sha256=sha(old/f'PACKAGE_FREEZE_{rule}.json'),config_sha256=sha(old/f'GATE_CONFIG_{rule}.json'),gate_sha256=sha(gate)))
 auth=read(ROOT/'results/a27_eye_run_20261102/AUTHORIZATION.json')
 for p,h in auth['files'].items():assert sha(ROOT/p)==h,('947_PIN',p)
 adapter=read(ROOT/'results/a27_eye_run_20261102/ADAPTER_SOURCE_PINS.json')
 for p,h in adapter['files'].items():assert sha(ROOT/p)==h
 # Only named public caches/libraries are copied, no historical inputs/answers.
 src=ROOT/'results/a27_eye_run_20261102/generated'
 for p in (src/'books').iterdir():
  if p.is_file():shutil.copyfile(p,G/'books'/p.name)
 for name in ['engine.dylib','engine_BUILD.json','source759.dylib','source759_BUILD.json','null759.dylib','OPENINGS.json','CALIBRATION.json']:
  if(src/name).exists():shutil.copyfile(src/name,G/name)
 models=read(old/'MODEL_PINS.json')
 for n,h in models.items():
  p=G/'books'/n if n in ['text11.txt','text84.txt','lm27.npy','lex27.json']else G/n
  if n=='READABILITY_V3.md':p=old/n
  assert sha(p)==h,('MODEL_PIN',n)
 for cache in [old/'generated/books',ROOT/'results/a27_eye_run_952_20261103/generated/books']:
  if cache.exists():
   for p in cache.iterdir():
    if p.is_file() and (p.name.startswith(('pg','text','seq')) or p.name in ['lm27.npy','lex27.json']):shutil.copyfile(p,G/'books'/p.name)
 for row in rows:
  cfg=read(old/f'GATE_CONFIG_{row["rule"]}.json')
  for bid,h in cfg['book_hashes'].items():
   p=G/'books'/f'text{bid}.txt'
   if not p.exists():
    origin=old/'generated/books'/p.name
    if origin.exists():shutil.copyfile(origin,p)
   assert p.exists(),('MISSING_BOOK',str(p))
   assert sha(p)==h
 save(R/'BOOK_PINS.json',{p.name:sha(p)for p in sorted((G/'books').iterdir())if p.is_file()})
 save(R/'PINS.json',dict(rows=rows,package_files=files,runner947_files=auth['files'],adapter_pins=adapter,models=models,old_paths_read_only=True))
 save(R/'STANDIN_PLAN.json',read(ROOT/'results/a27_eye_run_20261102/STANDIN_PLAN.json'))
 for n in ['NULL_BUILD.json','COUNT_CONTROLS.json','CAP_CONTROL.json']:save(R/n,read(ROOT/'results/a27_eye_run_20261102'/n))
 charge('stage0_pins_cache',time.monotonic()-t);checkpoint('stage0_pins_complete',rows=rows)
if __name__=='__main__':main()
