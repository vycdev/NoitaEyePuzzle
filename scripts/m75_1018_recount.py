"""Separate parser/re-encrypter recount of saved Marathon75 puzzle verdicts.

Imports no search, pilot, gate, or menu controller. Fault outputs are isolated
from scientific witnesses. This never performs a key search.
"""
from m75_1018_common import *
from m75_1018_physical import encrypt,decode
def packet(path):
    z=iter(Path(path).read_text().split());N,A,B,base=[int(next(z))for _ in range(4)];cap=float(next(z))
    limit,mode,fault,skip,rt=[int(next(z))for _ in range(5)]
    domains=[]
    for k in range(4):n=int(next(z));domains.append([int(next(z))for _ in range(n)])
    fixed=[int(next(z))for _ in range(N)];ct=[];known=[]
    for b in range(B):
        n,c=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(n)]);known.append([int(next(z))for _ in range(c)])
    tail=list(z);proposal=0;ties=[]
    if tail:
        proposal,count=map(int,tail[:2]);assert len(tail)==2+4*count
        ties=[list(map(int,tail[i:i+4]))for i in range(2,len(tail),4)]
    return dict(N=N,A=A,B=B,base=base,cap=cap,limit=limit,mode=mode,fault=fault,skip=skip,rt=rt,domains=domains,fixed=fixed,ct=ct,known=known,proposal=proposal,ties=ties)
def keyprior(q,kind):
    n=len(q)
    if kind==3:return all(q[y]==y for y in range(min(n,8)))
    if kind==4:return all(q[y]<q[y+1]for y in range(min(n,12)-1))
    if kind==5:
        return any(all(q[y]==(a*y+b)%n for y in range(min(n,6)))for a in range(1,n)if math.gcd(a,n)==1 for b in range(n))
    return True
def physical_small(h,p):
    n=p['N'];a=p['A'];table=(G/'tables/reduced.actions').read_bytes();w=h['w'];start=(w[0]*a+w[1])*a*n
    pulls=[list(table[start+j*n:start+(j+1)*n])for j in range(a)];moves=[[row.index(k)for k in range(n)]for row in pulls];result=[]
    for text in h['text']:
        positions=list(h['q']);body=[]
        for letter in text:
            body.append(positions.index(3*letter));positions=[moves[letter][v]for v in positions]
        result.append(body)
    return result==p['ct']
def main():
    clock('stage5_recount_before');rows=[json.loads(s)for s in(G/'CALLS1018.jsonl').read_text().splitlines()];counts=collections.Counter();characters=keys=0;fault_witnesses=0;named={}
    for row in rows:
        name=row['name'];assert name not in named;named[name]=row
        ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert sha(ip)==row['input_sha256']and sha(op)==row['output_sha256']
        p=packet(ip);raw=[json.loads(s)for s in op.read_text().splitlines()];hs=raw[:-1];summary=raw[-1]
        for k,v in summary.items():assert row[k]==v,(name,k)
        assert len(hs)==row['hits'];assert p['cap']==row['cap']and p['fault']==row['fault']
        counts['calls']+=1;counts['caps']+=not row['exhaustive'];counts['keys']+=len(hs);counts['fault_calls']+=bool(p['fault']);counts['fault_keys']+=len(hs)if p['fault']else 0
        if p['fault']:fault_witnesses+=len(hs);continue
        for h in hs:
            assert sorted(h['q'])==list(range(p['N']))and len(h['text'])==p['B']
            assert all(v in d for v,d in zip(h['w'],p['domains']))and keyprior(h['q'],p['proposal'])
            assert all(a<0 or h['text'][b][t]==a for b,r in enumerate(p['known'])for t,a in enumerate(r))
            if p['proposal']in[1,6]:assert all(h['text'][b][t]==h['text'][c][u]for b,t,c,u in p['ties'])
            if p['N']==83:
                assert encrypt('M61_A4',h['w'],h['q'],h['text'],p['A'])==p['ct']
                assert decode('M61_A4',h['w'],h['q'],p['ct'],p['A'])==h['text']
            else:assert physical_small(h,p)
            keys+=1;characters+=sum(map(len,h['text']))
    controls=read(R/'CONTROLS1018.json');assert controls['passed']and controls['complete_set_comparisons']==72
    for prop in controls['proposals']:
        assert all(prop['faults_caught'].values())and len(prop['comparisons'])==12
        for c in prop['comparisons']:
            assert named[c['baseline_name']]['exhaustive']and named[c['name']]['exhaustive']
            assert named[c['baseline_name']]['hits']==c['baseline_keys']and named[c['name']]['hits']==c['restricted_keys']
    seals=[]
    for name in ['PILOT_OUTPUT_SEAL1018.json','GATE_OUTPUT_SEAL_A27_1018.json','GATE_OUTPUT_SEAL_A30_1018.json','EYE_OUTPUT_SEAL_A27_1018.json','EYE_OUTPUT_SEAL_A30_1018.json']:
        path=R/name
        if not path.exists():continue
        seal=read(path)
        for s in seal.get('outputs',[]):assert named[s['name']]['output_sha256']==s['sha256']
        seals.append(dict(name=name,sha256=sha(path)))
    # Independently regrade every positive pilot output against the sealed answer.
    if(R/'POWER1018.json').exists():
        jobs=read(G/'PILOT_JOBS1018.json');receipts=read(G/'PILOT_ROWS1018.json');power=read(R/'POWER1018.json')
        for grade in power['grades']:
            r=next(x for x in receipts if x['name']==grade['name']);job=jobs[r['job']];ans=read(ROOT/job['answer'])
            op=G/'outputs'/(grade['name']+'.jsonl');hs=sorted([json.loads(s)for s in op.read_text().splitlines()if '"q"'in s],key=lambda h:(h['w'],h['q']))
            correct=sum(a==b for a,b in zip(flatten(hs[0]['text']),flatten(ans['text'])))if hs else 0
            assert correct==grade['correct']and(grade['exact']==(correct==1027))
    pins=read(R/'PINS1018.json')
    for path,v in pins['files'].items():assert sha(path)==v['sha256'],path
    # The historical gate replay is a distinct saved invocation, not a new gate.
    replay=read(R/'REPLAY1018.json');rp=packet(G/'inputs/REPLAY1017.in');rh=[json.loads(s)for s in(G/'outputs/REPLAY1017.jsonl').read_text().splitlines()if '"q"'in s]
    assert sha(G/'outputs/REPLAY1017.jsonl')==replay['output_sha256']
    for h in rh:assert encrypt('M61_A4',h['w'],h['q'],h['text'],27)==rp['ct'];characters+=sum(map(len,h['text']));keys+=1
    result=dict(passed=True,counters=dict(counts),historical_replay_calls=1,total_actual_native_calls=len(rows)+1,valid_witness_records=keys,physically_reencrypted_characters=characters,intentional_fault_witnesses=fault_witnesses,controls_complete_sets=72,controls_faults_caught=18,seals=seals,pins_preserved=len(pins['files']),no_search_performed=True)
    write(R/'RECOUNT1018.json',result);clock('stage5_recount_pass',calls=len(rows)+1,witnesses=keys,characters=characters)
if __name__=='__main__':main()
