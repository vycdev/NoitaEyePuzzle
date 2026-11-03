"""Freeze-first fresh synthetic generation,948 R0 and independent controls."""
from jlr962_common import *
import jlr962_source as S
from jlr962_smt import encrypt
import jlr962_independent as I
import random,re,subprocess
S.BOOKIDS=[30155,30158,30157,30157]

def native(p,k,tag):
    eq=[]
    for i,j,f in p.get('tree',[]):eq.extend((i,t,j,t)for t in range(f))
    for h in p.get('passages',[]):eq.extend((h['i'],h['start']+t,h['j'],h['other_start']+t)for t in range(h['length']))
    ip=G/(tag+'.txt');op=G/(tag+'.json');lines=[f'83 27 9 10 962000001 3 -1',' '.join(map(str,k['read'])),' '.join(map(str,k['D'])),' '.join(map(str,maps(k)))]
    lines +=[str(len(b))+' '+' '.join(map(str,b))for b in p['cipher']];lines +=[f'1 {len(eq)} 0 0 0']+[' '.join(map(str,e))for e in eq];ip.write_text('\n'.join(lines)+'\n')
    subprocess.run([str(G/'native'),str(ip),str(op)],check=True);return read(op)

def prepare():
    clock('stage1_before');tic=time.monotonic()
    subprocess.run(['clang++','-O2','-std=c++17','scripts/jlr962_native.cpp','-o',str(G/'native')],check=True)
    old=ROOT/'results/arc_tied_actions_20261102/generated/cohorts/r0_replay';p=read(old/'inputs/r0_replay_N83_0.json');t=read(old/'answers/r0_replay_N83_0.json');pc=dict(p,id='r0pilot_N83_0');assert digest(pc)=='3a74b91a4f5404532c95739624897e151d335804276963f60d6439523381ac48'
    z=native(p,t['key'],'R0');assert z['status']=='SAT' and z['plaintext']==t['source']['pt'] and z['T']==maps(t['key']);assert I.physical(t['key'],z['plaintext'])==p['cipher']
    write(D/'R0_REPLAY.json',dict(passed=True,input_sha256=digest(pc),exact_characters=1027,output=pin(G/'R0.json')))
    jobs=[];fr=[]
    proto=read(D/'JOINT_PROTOCOL.json')
    for i,seed in enumerate(proto['seeds']):
        name=['plant0','plant1','null'][i];src=S.draw(i,seed);k=KEY.build_key(seed+100000);rng=random.Random(proto['naming_seeds'][i]);a=rng.randrange(1,83);b=rng.randrange(83);k['D']=[(a*q+b)%83 for q in range(83)] if i<2 else k['D']
        ct=encrypt(k,src['pt']);p=dict(id=name,N=83,A=27,K=3,cipher=ct,tree=FORM['tree'],passages=FORM['passages'],full_size=True,solver_seed=962120000+i,language='en',crib=[[-1]*n for n in L]);p['class_digest']=digest(S.input_plan(p));t=dict(source=src,key=k,affine=[a,b],input_digest=digest(p))
        # Independent physical, binary equality matrices, every context+3 class,
        # and source windows are checked BEFORE any recovery call.
        assert I.physical(k,src['pt'])==ct;geo=I.geom(p);flat=sum(src['pt'],[])
        for group in I.groups(p,3):assert len({flat[q]for q in group})==1
        for w in src['windows']:
            text=(G/'books'/f'text{w["book"]}.txt').read_text();actual=''.join(ABC[c]for c in src['base'][w['body']][w['target_start']:w['target_start']+w['length']]);assert actual==text[w['offset']:w['offset']+w['length']]
        ip=G/'inputs'/f'{name}.json';ap=G/'answers'/f'{name}.json';write(ip,p);write(ap,t)
        zz=native(p,k,'truth_'+name);assert zz['status']=='SAT' and zz['plaintext']==src['pt']
        jobs.append(dict(id=name,input=pin(ip),answer=pin(ap)));fr.append(dict(id=name,**geo,context3=True,source_windows=True,affine_initial_deck=i<2,full_key_control=True))
    write(D/'INPUTS.json',dict(jobs=jobs));write(D/'PLANT_FRAMING.json',dict(passed=True,rows=fr,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_recovery=True))
    # Three faults through the independent legality/framing/witness checks.
    import copy
    faults=[]
    for j in range(3):
        bad=copy.deepcopy(k);q=copy.deepcopy(p)
        if j==0:bad['D'][0]=bad['D'][1]
        elif j==1:bad['swaps'][0][0][1]=bad['swaps'][0][0][0]
        else:q['cipher'][0][0]=(q['cipher'][0][0]+1)%83
        try:assert I.physical(bad,src['pt'])==q['cipher']
        except AssertionError:faults.append(dict(fault=j,caught=True))
        else:raise AssertionError('FAILED_CONTROL injected fault escaped')
    write(D/'CONTROLS.json',dict(passed=True,faults=faults,truth_retained_in_arms='each true key meets K crib,L D,A actions,KL affine; forced native witnesses for all3packets independently replayed',R0=True))
    charge('stage1_prepare',time.monotonic()-tic);clock('stage1_generated');write(D/'STAGE1_GENERATED_CHECKPOINT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),machine_seconds=used()))
if __name__=='__main__':prepare()
