"""Watchdogged adapters and certified fixed-codebook puzzle refutations."""
import sys
sys.dont_write_bytecode = True
from dr1128_model import *
def master(spec,label,cap=30,engine='cp'):
    path=G/f'inputs/{label}.json';write(path,spec)
    rec=child(label,[sys.executable,str(ROOT/'scripts/dr1128_model.py'),engine,str(path),str(cap)],cap)
    obj=rec['result'] if rec['status']=='RETURNED' else dict(status=rec['status'])
    if obj['status']=='SAT':
        for w in obj['witnesses']:assert literal_check(spec,w),('BAD_MASTER_WITNESS',label)
    return obj,rec
def build():
    rows=[]
    for name in ['census','literal','core']:
        src=ROOT/f'scripts/dr1128_{name}.cpp'
        if not src.exists():src.write_text((ROOT/f'scripts/m92_1120_{name}.cpp').read_text())
        rec=child(f'build_{name}',['clang++','-O2','-std=c++17',str(src),'-o',str(G/name)],60,result_json=False);rows.append(rec)
        assert rec['status']=='RETURNED',rec
    return rows
def fixed_packet(P,D,ct,n,A,switch=49):
    rows=[' '.join(str((s+d)%n) for d in D) for s in range(n)]
    rows+=[str(len(ct))]+[str(len(r))+' '+' '.join(map(str,r)) for r in ct]
    rows+=[str(switch)]+[' '.join(map(str,r)) for r in charts(P,len(ct))]+['0 0']
    return '\n'.join(rows)+'\n'
def census(P,D,ct,label,cap=20,score=False,switch=49,limit=2**20,count_only=False):
    n=len(P);A=len(D);kp=G/f'outputs/{label}.keys.jsonl';ip=G/f'inputs/{label}.txt'
    raw=fixed_packet(P,D,ct,n,A,switch);ip.write_text(raw)
    args=[str(G/('count' if count_only else 'census')),'DERIVE21128','countonly' if count_only else 'free',str(cap),str(limit),str(n),str(A),str(G/'selector27.bin') if score else '',str(kp)]
    rec=child(label,args,cap,input_text=raw)
    obj=rec['result'] if rec['status']=='RETURNED' else dict(status=rec['status'],accepted_keys=0,selected=None)
    if obj['status']!='COMPLETE':obj['selected']=None
    obj['key_file']=str(kp.relative_to(ROOT));obj['seconds']=rec['seconds'];write(G/f'outputs/{label}.json',obj)
    return obj,rec
def core_packet(P,D,facts,B=9):
    rows=[f'{len(P)} {len(D)} {B}',' '.join(map(str,D))]
    rows+=[' '.join(map(str,r)) for r in charts(P,B)]
    rows += [str(len(facts))]+[' '.join(map(str,f['edge'])) for f in facts]
    return '\n'.join(rows)+'\n'
def literal_core(P,D,facts,label,cap=30,B=9):
    rec=child(label,[str(G/'literal'),str(cap)],cap,input_text=core_packet(P,D,facts,B))
    return rec['result'] if rec['status']=='RETURNED' else dict(status=rec['status']),rec
def extract(P,D,facts,label,budget=45,B=9):
    """A sufficient physical core, certified independently within one budget."""
    started=time.monotonic();deadline=started+budget
    spec=dict(n=len(P),A=len(D),B=B,rung='G2',pin_P=P,facts=facts,core=True)
    if (R/'SPEED_LEVER1128.json').exists():spec['speed_lever']='per_core_pair_intersection'
    def cap(wanted):return max(.01,min(wanted,deadline-time.monotonic()-11))
    if budget<12:return dict(status='EXTRACTOR_CAPPED',calls=[],seconds=time.monotonic()-started)
    obj,rec=master(spec,label+'_assumptions',cap(15));calls=[dict(part='cp_core',status=obj['status'],seconds=rec['seconds'])]
    if obj['status']!='UNSAT':return dict(status='EXTRACTOR_CAPPED',calls=calls,seconds=time.monotonic()-started)
    fs=[facts[i] for i in obj['core_indices']]
    for offset in range(2):
        if time.monotonic()-started>budget*.45 or deadline-time.monotonic()<14:break
        sub=[f for i,f in enumerate(fs) if i%2!=offset]
        o,r=master(dict(spec,facts=sub,core=False),f'{label}_shrink{offset}',cap(2))
        calls.append(dict(part='greedy',size=len(sub),status=o['status'],seconds=r['seconds']))
        if o['status']=='UNSAT':fs=sub
    if deadline-time.monotonic()<12:return dict(status='EXTRACTOR_CAPPED',facts=fs,calls=calls,seconds=time.monotonic()-started)
    proof,rr=literal_core(P,D,fs,label+'_literal',cap(budget),B)
    calls.append(dict(part='independent_literal',status=proof['status'],seconds=rr['seconds']))
    return dict(status='CERTIFIED' if proof['status']=='UNSAT' else 'EXTRACTOR_CAPPED',facts=fs,literal=proof,calls=calls,seconds=time.monotonic()-started,minimality_claim=False)
def literal_reencrypt(P,D,ct,w,switch=49):
    """Literal forward steps infer plaintext, then replay each card movement."""
    n=len(P);out=[];ph=charts(P,len(ct));sigma=w['naming'];q=w['key'];pt=w['text']
    if sorted(P)!=list(range(n)) or P[0]!=0 or D!=P[1:len(D)+1] or sorted(sigma)!=list(range(n)) or not 0<=q<n:return False
    for b,row in enumerate(pt):
        x=q;emitted=[]
        for t,a in enumerate(row):
            for _ in range(D[a]):x=(x+1)%n
            y=x
            if t>=switch:
                for _ in range(b):y=P[y]
            emitted.append(sigma[y])
        out.append(emitted)
    return out==ct
