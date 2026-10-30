#!/usr/bin/env python3
"""Independent full ledger table reconstruction and input/packet identity audit."""
import hashlib,json,pathlib,random
from collections import Counter,defaultdict
from scipy.stats import beta
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parent.parent; G=P/'generated'

def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def stats(values):
    if not values:return {'count':0,'min':None,'median':None,'p95':None,'max':None,'sum':0}
    s=sorted(values);n=len(s);return {'count':n,'min':s[0],'median':(s[(n-1)//2]+s[n//2])/2,'p95':s[int(.95*(n-1))],'max':s[-1],'sum':sum(s)}
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def independent(rows):
    out={'groups':{},'contrasts':{},'failures':[],'paired_failure':{}}
    books=sorted(set(r['book'] for r in rows));labels=['all','en','fi']+[f'book:{b}' for b in books]
    for arm in ('DICE24','K0'):
        for label in labels:
            r=[v for v in rows if v['arm']==arm and (label=='all' or v['language']==label or f"book:{v['book']}"==label)]
            if not r:continue
            n=len(r);bad=[v for v in r if v['status']=='FAIL'];good=[v for v in r if v['status']=='OK'];bodies=[]
            for i in range(9):
                v=[x for x in r if i<len(x['attempts'])];bodies.append({'body':i,'reached':len(v),'failed':sum(x['status']=='FAIL' and i==len(x['attempts'])-1 for x in v),'attempts':stats([x['attempts'][i] for x in v])})
            out['groups'][arm+'/'+label]={'attempted':n,'completed':len(good),'failed':len(bad),'failure_rate':len(bad)/n,'exact_marginal_95_conditional':interval(len(bad),n),'bodywise':bodies,'accepted_proposals':stats([x['accepted'] for x in r]),'free_positions':stats([b['free'] for x in r for b in x['bodies']]),'protected_positions':stats([b['protected'] for x in r for b in x['bodies']]),'null_seconds':sum(x['seconds'] for x in r),'failure_seconds':sum(x['seconds'] for x in bad)}
            transitions=Counter(f"{int(x['original_C5'])}{int(x['null_C5'])}" for x in good);s=transitions['10']-transitions['01'];m=len(bad);u=sum(x['original_C5'] for x in bad);lo=s+u-m;hi=s+u
            out['contrasts'][arm+'/'+label]={'attempted':n,'completed':len(good),'missing':m,'missing_original_sum':u,'net_completed':s,'transitions':{z:transitions[z] for z in ('00','01','10','11')},'bounds_numerators':[lo,hi],'bounds':[lo/n,hi/n],'verdict':'INCOMPLETE_NULL' if m else 'descriptive complete contrast; no primary cipher verdict'}
        out['failures'] += [{'trial':x['trial'],'arm':arm,'language':x['language'],'book':x['book'],'original_C5':x['original_C5'],'attempts':x['attempts']} for x in rows if x['arm']==arm and x['status']=='FAIL']
    byid={(x['trial'],x['arm']):x for x in rows}
    for label in labels:
        ts=[t for t in sorted(set(x['trial'] for x in rows)) if label=='all' or byid[t,'DICE24']['language']==label or f"book:{byid[t,'DICE24']['book']}"==label]
        if not ts:continue
        groups=defaultdict(list);transitions=Counter()
        for t in ts:
            a=byid[t,'DICE24'];b=byid[t,'K0'];d=int(a['status']=='FAIL')-int(b['status']=='FAIL');groups[(a['language'],a['book'])].append(d);transitions[f"{int(a['status']=='FAIL')}{int(b['status']=='FAIL')}"]+=1
        vals=[v for group in groups.values() for v in group];rng=random.Random(664190001);rep=2000;samples=[]
        for _ in range(rep):samples.append(sum(sum(rng.choice(g) for _ in g) for g in groups.values())/len(vals))
        samples.sort();out['paired_failure'][label]={'n':len(vals),'difference':sum(vals)/len(vals),'transitions':dict(transitions),'pointwise_stratified_bootstrap_95':[samples[50],samples[1949]],'replicates':rep}
    return out

def main():
    rows=json.loads((G/'main_ledger.json').read_text());out=independent(rows);prior=json.loads((P/'MAIN_REPORT.json').read_text());assert out==prior
    (G/'main_independent_report.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    hist={}
    for key in out['groups']:
        arm,label=key.split('/',1);v=[r for r in rows if r['arm']==arm and (label=='all' or r['language']==label or f"book:{r['book']}"==label)]
        hist[key]={'accepted':dict(sorted(Counter(x['accepted'] for x in v).items())),'attempts_by_body':[dict(sorted(Counter(x['attempts'][i] for x in v if len(x['attempts'])>i).items())) for i in range(9)],'free':dict(sorted(Counter(b['free'] for x in v for b in x['bodies']).items())),'protected':dict(sorted(Counter(b['protected'] for x in v for b in x['bodies']).items()))}
    (G/'main_distributions.json').write_text(json.dumps(hist,sort_keys=True,indent=2)+'\n')
    closure=json.loads((ROOT/'results/dice24_corner_forward_replication_v2_20261030/COPIED_GENERATOR.json').read_text());same=[]
    for f in closure['files']:
        q=ROOT/f['copy'];h=hashlib.sha256(q.read_bytes()).hexdigest();assert h==f['sha256'] and q.stat().st_size==f['bytes'];same.append(f['copy'])
    prior=ROOT/'results/dice24_corner_forward_replication_v2_20261030';other=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030')
    for f in ('PROTOTYPES.json','block_null.cjs','source.cjs','k0.cjs','detector.cjs','machines523.cjs'):
        assert hashlib.sha256((prior/f).read_bytes()).digest()==hashlib.sha256((other/f).read_bytes()).digest(),f
    packets=[json.loads(line) for line in (G/'main.jsonl').open()];orig=[q for q in packets if q['id'] in ('DICE24','K0')];assert len(orig)==512
    for q in orig:assert digest(q['pt'])==q['source_hash'] and digest(q['key'])==q['key_hash']
    result={'status':'PASS','independent_full_report_match':True,'ledger_rows':len(rows),'original_hashes':len(orig),'646_copied_files_authenticated':same,'616_shared_definitions_matched':['PROTOTYPES.json','block_null.cjs','source.cjs','k0.cjs','detector.cjs','machines523.cjs'],'qualification':'full source/definition comparison performed during closeout, after main; 646 input closure was authenticated before pilot'}
    (P/'CLOSEOUT.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
