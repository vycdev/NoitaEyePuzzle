import hashlib, itertools, json, time
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
INPUT=ROOT/'scratch'/'luna_first_eight_input_v1.json'
EXPECTED_INPUT='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
STARTED=OUT/'STARTED.json'
EXEC=OUT/'EXECUTION_STARTED.json'

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def atomic_json(p,obj):
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')
    tmp.replace(p)

def main():
    started=json.loads(STARTED.read_text(encoding='utf-8'))
    self_path=str(Path(__file__).resolve())
    source_pin=next(x['sha256'] for x in started['pinned_files'] if x['path']==self_path)
    if sha(Path(__file__))!=source_pin: raise RuntimeError('source pin mismatch')
    t0=time.monotonic()
    atomic_json(EXEC,{'status':'EXECUTION_STARTED','source_sha256':source_pin,'utc_started':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
    # First actual input access occurs after both exclusive markers exist.
    observed=sha(INPUT)
    if observed!=EXPECTED_INPUT: raise RuntimeError('input digest differs from brief literal')
    data=json.loads(INPUT.read_text(encoding='utf-8'))
    rows=data['body_rows']
    expected=[('east1',98),('west1',102),('east2',117),('west2',101),('east3',136),('west3',123),('east4',118),('west4',119)]
    if [(x,len(y)) for x,y in rows]!=expected: raise RuntimeError('body names/order/lengths mismatch')
    if any(not isinstance(v,int) or not 0<=v<83 for _,body in rows for v in body): raise RuntimeError('label outside 0..82')
    gaps=[[] for _ in range(83)]
    for _,body in rows:
        last={}
        for i,a in enumerate(body):
            if a in last:
                mask=0
                for x in set(body[last[a]+1:i]): mask|=1<<x
                gaps[a].append(mask)
            last[a]=i
    def legal(combo):
        sm=0
        for a in combo: sm|=1<<a
        for a in combo:
            for g in gaps[a]:
                if not g&sm:return False
        return True
    digest=hashlib.sha256(); valid_by_size={}; L=[4]*83; candidates=0
    for k in (1,2,3):
        accepted=[]
        for combo in itertools.combinations(range(83),k):
            yes=legal(combo); candidates+=1
            digest.update(bytes((k,*combo,int(yes))))
            if yes:
                accepted.append(list(combo))
                for a in combo: L[a]=min(L[a],k)
            if time.monotonic()-t0>55:
                atomic_json(OUT/'CAP.json',{'status':'CAPPED_UNKNOWN','elapsed_seconds':time.monotonic()-t0,'candidates_completed':candidates,'expected_candidates':95367,'source_sha256':source_pin,'input_sha256':observed})
                return
        valid_by_size[str(k)]=accepted
    total=sum((Fraction(1,x) for x in L),Fraction(0,1))
    elapsed=time.monotonic()-t0
    if elapsed>55: raise RuntimeError('elapsed cap exceeded after computation')
    receipt={'status':'PASS_COMPLETE_CENSUS','source_sha256':source_pin,'input_sha256':observed,'body_rows':expected,'within_body_returns':sum(map(len,gaps)),'candidate_count':candidates,'candidate_digest_order':'bytes([k,*subset,int(valid)]) in increasing k then lexicographic subset order','candidate_verdict_sha256':digest.hexdigest(),'valid_subsets_by_size':valid_by_size,'per_label_L':L,'L_histogram':{str(v):L.count(v) for v in sorted(set(L))},'exact_sum_reciprocals':{'numerator':total.numerator,'denominator':total.denominator},'observed_pool_count_upper_bound':total.numerator//total.denominator,'pool_count_bound_scope':'Any legal partition of these observed labels under the fixed r1 model has K <= floor(sum_a 1/L[a]); this is necessary only.','elapsed_seconds':elapsed,'actual_data_used':True,'ninth_or_raw_or_private_data_read':False}
    atomic_json(OUT/'COMPLETION.json',receipt)
    print(json.dumps({'status':receipt['status'],'candidate_count':candidates,'digest':digest.hexdigest(),'histogram':receipt['L_histogram'],'sum':receipt['exact_sum_reciprocals'],'K_upper':receipt['observed_pool_count_upper_bound'],'elapsed':elapsed},indent=2))
if __name__=='__main__':main()
