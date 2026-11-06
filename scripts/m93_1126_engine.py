"""Owned consumer adapters; historical modules never execute their top levels."""
from m93_1126_models import *
import ctypes,numpy as np

defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/ct1085_measure.py',{'measures','loose_block_null'},globals())
defs(ROOT/'scripts/m91w1117_measure.py',{'facts','base_source'},globals())
def rows_text(rows):return str(len(rows))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in rows)+'\n'
def acts_text(kind,k,n=83,A=27):return '\n'.join(' '.join(map(str,r))for r in actions(kind,k,n,A))+'\n'
def call(mode,text,label,cap=30):
 ip=G/f'inputs/{label}.txt';op=G/f'outputs/{label}.json';ep=G/f'outputs/{label}.stderr';ip.write_text(text);start=time.monotonic()
 try:
  with op.open('w')as out,ep.open('w')as err:cp=subprocess.run([str(G/'native'),mode],input=text,text=True,stdout=out,stderr=err,timeout=cap+5,check=True)
  obj=read(op)
 except subprocess.TimeoutExpired:obj=dict(status='WATCHDOG_CAP');write(op,obj)
 row=dict(mode=mode,label=label,seconds=time.monotonic()-start,cap=cap,input=pin(ip),output=pin(op),stderr=pin(ep));write(G/f'outputs/{label}.call.json',row)
 return obj,row

def build():
 for src,name,flags in [('m93_1126_native.cpp','native',[]),('rt1065_native.cpp','independent.dylib',['-dynamiclib']),('m61_core751.cpp','frozen751.dylib',['-dynamiclib'])]:
  subprocess.run(['clang++','-O2','-std=c++17',*flags,str(ROOT/'scripts'/src),'-o',str(G/name)],check=True)

def source_join(kind,key,seed,corpus,label):
 (pt,windows),copies=base_source(seed,corpus);rng=random.Random(seed+5000);offsets=[[rng.randrange(len(corpus)-4)for _ in range(10000)]for _ in range(2)]
 text='83 27\n'+acts_text(kind,key[0])+rows_text(pt)+str(len(corpus))+'\n'+' '.join(str(ALPH.index(c))for c in corpus)+'\n'+''.join(str(len(r))+'\n'+' '.join(map(str,r))+'\n'for r in offsets)
 o,rec=call('bridge',text,label,30)
 return o,dict(base_windows=windows,copies=copies,joins=dict(status=o['status'],offsets=o.get('offsets'),attempts=o.get('attempts')),call=rec,source_law='Inherited1054 verbatim windows/copy/opening geometry;1084 first49 five-character bridges and copied continuations. Deck requires entire intended equal continuation, not just endpoint.10000draws per gap; no key/source redraw.'),copies

def census(kind,ct,label,n=83,A=27,cap=30):
 text=f'{n} {A}\n4\n'+''.join(acts_text(kind,k,n,A)for k in range(4))+rows_text(ct)+str(cap)+'\n'
 return call('census',text,label,cap)
