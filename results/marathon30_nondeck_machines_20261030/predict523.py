"""Exact integer/Fraction NATURAL_K moments for regular disjoint voices."""
from common523 import *
from fractions import Fraction as F
import collections, math, re, sys
sys.set_int_max_str_digits(0)
def rat(x):return dict(numerator=str(x.numerator),denominator=str(x.denominator),value=float(x))
def normalize(raw,lang):
    s=raw.decode('utf8');m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
    if m:s=s[m.end():]
    m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
    if m:s=s[:m.start()]
    return re.sub('[^A-Z]+' if lang=='en' else '[^A-ZÄÖÅ]+',' ',s.upper()).strip()
def curve(k,counts,hist):
    A=k['A'];T=sum(counts);Z=T*T-sum(x*x for x in counts);kh=sum(hist);answer=[F(0) for _ in range(64)];cert=[]
    for j,g in enumerate(k['voices']):
        n=g['n'];M=g['mul'];inv=g['inv'];hs=[x[j] for x in k['steps']]
        B=[[0]*n for _ in range(n)];R=[0]*n;W=sum(counts[a] for a in range(A) if k['route'][a]==j)
        for a in range(A):
            for b in range(A):
                if a==b:continue
                w=counts[a]*counts[b]
                for d in range(n):B[d][M[M[inv[hs[a]]][d]][hs[b]]]+=w
                if k['route'][a]==k['route'][b]==j:
                    for d in range(n):
                        if M[d][k['read'][b]]==k['read'][a]:R[d]+=w
        assert all(sum(row)==Z for row in B)
        sparse=[[(i,v) for i,v in enumerate(row) if v] for row in B]
        v=B[0][:];den=Z;shared=F(0);tail=kh
        for ell in range(1,65):
            tail-=hist[ell]
            shared+=F(hist[ell]*v[0],kh*den)
            answer[ell-1]+=shared*F(W,T)+F(tail*sum(x*y for x,y in zip(v,R)),kh*den*Z)
            out=[0]*n
            for x,row in zip(v,sparse):
                if x:
                    for dest,w in row:out[dest]+=x*w
            v=out;den*=Z
        cert.append(dict(voice=j,n=n,B_row_sum=str(Z),transition_integer_sha256=hashlib.sha256(json.dumps(B,separators=(',',':')).encode()).hexdigest(),reward_integer_sha256=hashlib.sha256(json.dumps(R).encode()).hexdigest()))
    assert all(0<=x<=1 for x in answer)
    return answer,cert
def summaries(v):
    e=sum(v[:4])/4;l=sum(v[4:8])/4;s=36*sum(v[:32]);E=sum(v[:8])/sum(v[:32]) if sum(v[:32]) else None
    return dict(occupancy_1_4=rat(e),occupancy_5_8=rat(l),S2=rat(s),E8_ratio_of_expectations=rat(E) if E is not None else None)
def main():
    clock('stage1_predictions_before');nat=json.loads((ROOT/'results/rising_hazard_theory_20261030/NATURAL_K.json').read_text());laws=[]
    for b in nat['books']:
        p=ROOT/b['path'];raw=p.read_bytes();assert pin(p)['sha256']==b['sha256'] and len(raw)==b['bytes']
        txt=normalize(raw,b['language']);abc='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' '
        counts=[txt.count(c) for c in abc];assert sum(counts)==b['normalized_length']
        laws.append(dict(book=b['book'],language=b['language'],A=len(abc),source_pin=pin(p),counts=counts,total=len(txt),histogram=b['histogram'],K_total=b['eligible_fork_pairs']))
    save('SOURCE_LAWS.json',dict(books=laws,definition='Equal books within EN/FI, then equal languages. Exact order-0 frequencies; independent natural K; unequal iid letter pair conditioned distinct until K; iid common letters thereafter. Absorbed episode surrogate, not the TB3 prose cohort or a first-return law.'))
    ks=json.loads((D/'PROTOTYPES.json').read_text())['prototypes'];out=[]
    for name in dict.fromkeys(k['id'] for k in ks):
        clock('stage1_predict_'+name);vs=[];books=[]
        for b in laws:
            k=next(k for k in ks if k['id']==name and k['A']==b['A']);v,cert=curve(k,b['counts'],b['histogram']);vs.append((b['language'],v))
            books.append(dict(book=b['book'],language=b['language'],**summaries(v),lag_float=[float(x) for x in v],transition_certificates=cert))
        langs={l:[sum(v[i] for lang,v in vs if lang==l)/sum(lang==l for lang,v in vs) for i in range(64)] for l in ('en','fi')}
        v=[(a+b)/2 for a,b in zip(langs['en'],langs['fi'])];s=summaries(v);e=float(s['occupancy_1_4']['value']);l=float(s['occupancy_5_8']['value']);s2=s['S2']['value'];E=s['E8_ratio_of_expectations']['value']
        dist=abs(s2-66)/50+max(0,e-6/144)/(6/144)+max(0,8/144-l)/(8/144)+max(0,E-.30)/.30+(.5 if name=='DUET83' else 0)
        out.append(dict(id=name,**s,lag_float=[float(x) for x in v],books=books,rank_distance=dist,abelian_guaranteed_maps=name=='DUET83',prediction_scope='Exact rational expectations in the NATURAL_K order-0 absorbed-episode surrogate; E8 is ratio of expectations. No claim of an exact TB3 whole-card or floor forecast.'))
        save('PREDICTIONS_CHECKPOINT.json',out)
        print(name,'S2',s2,'E8',E,'occ',e,l,flush=True)
    out.sort(key=lambda x:(x['rank_distance'],[k['id'] for k in ks].index(x['id'])))
    arms=[x['id'] for x in out[:4]]
    save('PREDICTIONS.json',dict(status='ARMS_KEPT',arithmetic='Integer transitions and arbitrary-precision reduced Fractions through lag64, with exact aggregate numerators/denominators retained.',rank_rule='abs(expectedS2-66)/50 + positive early excess over6/144 scaled by6/144 + positive late shortfall below8/144 scaled by8/144 + positive E8 excess over.30 scaled by.30 + .5 for abelian guaranteed maps. Keep at most4, stable catalogue tie-break.',rows=out,kept=arms))
    save('DESIGN.json',dict(arms=arms,source='Verbatim step511/475 TB3/A+BE3, level3; source/key trials >=523000000, EDIT_NAMESPACE523000000; fixed public prototypes per language, fresh D and common reset.',pilot_n=8,pilot_base=523010000,main_n=32,main_base=523100000,power='8 paired K0 vs own protected-block null; exact two-sided sign-flip p<=.05 on joint-floor indicator OR noncommuting count. Two declared sensitivity endpoints, no arm optimization.',pilot_kills='Drop originals with doubles; drop original joint_count=0 when paired K0 joint_count>=2. No retuning.',corner='six floors jointly AND45<=S2<=95 AND(E8<=.30 OR(occ1_4<=6/144 AND occ5_8>=8/144))',verdict_order=['DOUBLES_KILL','FLOOR_KILL','NULL_REACHES','CANDIDATE','PARTIAL','NONE'],null_reach='At least one original joint hit AND own null joint rate>=K0 AND(null median S2 in45..95 OR null median onset leg). This conservative partial-OR null rule includes full corners and prevents a reproduced PARTIAL from being promoted.',candidate='Original corner count strictly exceeds both K0 and own null, and original joint count>=K0.',partial='Original joint count>=K0 AND median S2 in band but median onset absent; OR all six floor medians pass AND median S2 in band AND median onset passes AND original corner_count=0.',main_floor_kill='Original zero joints when K0 has >=n/4 joints; pilot floor kill always precedes main.',undefined='Undefined E8 fails its branch; occupancy alternative still allowed. Median of defined E8 values, count undefined separately.',weight_rule={'CANDIDATE':'host+3, Heavy-2, next-largest-other-1','PARTIAL':'host+1, Heavy-1','NONE':'Heavy+1, Unknown-1','NO_COVARIANT_ARM':'Heavy+1, Unknown-1','UNPOWERED':'none','FAILED_CONTROL':'none','NULL_REACHES':'none','DOUBLES_KILL':'none specified','FLOOR_KILL':'none specified'},host='Multi-voice for all retained coupled-voice arms; register representation is not a transitive83 action. All embed as intransitive block permutations; no representation-independent new family claim.'))
    seal('STAGE1_FREEZE.json');clock('stage1_predictions_checkpoint')
if __name__=='__main__':main()
