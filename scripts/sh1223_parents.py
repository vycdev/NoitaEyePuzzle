"""Eight task-owned S2c parents using the pinned 959 NULLS_SOUND kernel."""
from sh1223_null959 import *
import ctypes as C
def arr(x):return (C.c_int*len(x))(*x)
def prepare():
 clock('stage2_parents_build');receipt=run(['/usr/bin/clang++','-O2','-std=c++17','-dynamiclib','scripts/sh1223_null_kernel.cpp','scripts/sh1223_null_detect.cpp','-o',str(G/'null959.dylib')],'build_null959',120);assert receipt['code']==0
 dump('NULL959_PIN1223',dict(utc=utc(),kernel=pin(ROOT/'scripts/sh1223_null_kernel.cpp'),detector=pin(ROOT/'scripts/sh1223_null_detect.cpp'),certificate=pin(ROOT/'scripts/sh1223_null959.py'),binary=pin(G/'null959.dylib'),build=receipt,lineage='Verbatim m62 kernel/detector tested under NULLS_SOUND959; own copied certificate with stronger S2c-value/border and first49 fixed mask.'))
def main():
 clock('stage2_parents');disk('parents');prepare();old=ROOT/'results/pfxsplit_1209_20261108/SEAL_Eye_PFXWORD7.json';p=read(old)['input'];assert pin(ROOT/p['path'])==p;eye=read(ROOT/p['path'])['ct'];hits=independent_blocks(eye);core=read(G/'pins/CORE7511221.json')['hits'];assert hits==sorted(core,key=lambda h:(h['i'],h['j'],h['s'],h['u'],h['t']))
 lib=C.CDLL(str(G/'null959.dylib'));lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 mask,fixed=masks(eye,hits);rows=[]
 for j in range(8):
  disk('parent:'+str(j));seed=1223220000+j;out=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
  rc=lib.null759(arr(sum(eye,[])),arr(mask),arr(fixed),arr(OFF),arr(L),seed,out,perm,info);assert rc==0,('NULL_BUILDER_FAULT',j,rc)
  ct=[list(out[o:o+n])for o,n in zip(OFF,L)];cert=certificate(eye,ct,list(perm),hits);assert cert['label']=='NULL_CERTIFIED',cert
  ip=G/'inputs'/f'parent{j}.json';write(ip,dict(ct=ct));cert.update(case=j,seed=seed,info=list(info),input=pin(ip));rows.append(cert)
 old_stats=read(G/'pins/SPANAUDIT1221.json')['packets'];dump('PARENTS1223',dict(utc=utc(),status='NULLS_SOUND',rows=rows,certified=8,detected_passages=len(hits),comparison_1221=dict(commit='d5a68d1cc',available='Only old1209parent audit hashes/summaries are pushed at this commit; no freshS2cparent receipts yet. No later1221result read.',old_parent_summaries=[x for x in old_stats if x['packet']!='Eye'],same_detected_Eye_passages=True,comparison_scope='Hashes and summary statistics only; no generated/cs1221 or other clone read.'),S2c_values_and_borders_fixed=True,first49_fixed=True,per_body_histograms=True,no_doubles=True))
 print('PARENTS8NULLS_SOUND',flush=True)
if __name__=='__main__':main()
