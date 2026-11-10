"""Frozen post-divergence puzzle plants, empirical power and conditional main."""
from pd1272_common import *
import argparse

# Ordered children at every genuine internal prefix-tree node.
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]

def corpora():
    out=collections.defaultdict(list)
    for b in read(R/'SOURCES.json')['books']:
        assert pin(ROOT/b['body']['path'])==b['body']
        s=unicodedata.normalize('NFKD',(ROOT/b['body']['path']).read_text().lower())
        s=''.join(c for c in s if not unicodedata.combining(c));s=re.sub('[^a-z]+',' ',s).strip()
        out[b['language']].append([26 if c==' ' else ord(c)-97 for c in s])
    assert all(len(out[l])==2 for l in ('en','fi'))
    return out

def source(corpus,seed,model):
    rng=random.Random(seed); m=max(L)
    def fresh():
        k=rng.randrange(len(corpus)-m);return corpus[k:k+m]
    rows=[fresh()]*9
    for depth,children in NODES:
        parent=rows[children[0][0]][:]; used=set()
        for ci,child in enumerate(children):
            if model=='P':row=parent[:depth]+fresh()[depth:]
            else:
                row=parent[:]
                if ci:
                    for t in range(depth,m):
                        if rng.randrange(8)==0:
                            a=rng.randrange(A-1);row[t]=a+(a>=row[t])
            if row[depth] in used:row[depth]=rng.choice([a for a in range(A) if a not in used])
            used.add(row[depth])
            for b in child:rows[b]=row
    pt=[row[:n] for row,n in zip(rows,L)]
    assert all(lcp(pt[i],pt[j])==depth for i,j,depth in PAIRS)
    return pt

def seed(phase,lang,model,index):
    return 1272000000000+{'check':0,'reference':1,'standin':2,'main':3}[phase]*10**9+(lang=='fi')*10**8+(model=='T')*10**7+index

def validate(pt,deck,moves,ct,states):
    assert physical(pt,deck,moves)==ct
    assert all(lcp(ct[i],ct[j])==l for i,j,l in PAIRS)
    same=agree=other_agree=checks=0
    for i,j,l in PAIRS:
        assert states[i][l]==states[j][l]
        for t in range(l,min(L[i],L[j])):
            di,dj=states[i][t],states[j][t]
            a,b=pt[i][t],pt[j][t]
            if a==b:
                # R = D_j D_i^-1 acts on the emitted card labels. The common
                # advance cancels when the same following letter acts on both.
                y=dj[inverse(di)[ct[i][t]]]
                assert y==ct[j][t]
                assert (y==ct[i][t])==(ct[i][t]==ct[j][t])
                same+=1;agree+=y==ct[i][t]
            elif ct[i][t]==ct[j][t]:other_agree+=1
            # General reader-bridge relation also works at unequal letters.
            # Swapping r_a/r_b maps the left reader to the right reader.
            pos=inverse(di)[ct[i][t]]; assert pos==3*a
            pos=3*b if pos==3*a else pos
            assert dj[pos]==ct[j][t];checks+=1
    return dict(physical=True,same_letter_fixed_point_checks=same,same_letter_agreements=agree,different_letter_agreements=other_agree,all_position_reader_bridge_checks=checks)

class Experiment:
    def __init__(self):self.corp=corpora();self.key=key_factory()
    def packet(self,law,lang,model,index,phase,check=False):
        ss=seed(phase,lang,model,index)
        pt=source(self.corp[lang][index%2],ss,model)
        deck,moves,meta=self.key(law,ss+10**10*(LAWS.index(law)+1))
        if check:ct,states=encode(pt,deck,moves,True)
        else:ct=encode(pt,deck,moves)
        s=statistic(ct)
        return dict(law=law,language=lang,model=model,index=index,phase=phase,seed=ss,book_index=index%2,**s,validation=validate(pt,deck,moves,ct,states) if check else None)

def checks():
    clock('stage2_known_key_before');ex=Experiment();rr=[]
    for i in range(10):
        rr.append(ex.packet(LAWS[i%5],'en' if i%2==0 else 'fi','P' if i<5 else 'T',i,'check',True))
    dump('KNOWN_KEY',dict(passed=True,plants=10,rows=rr,scope='All agreements on same hidden letters are exactly fixed points of D_j D_i^-1; unequal hidden letters can also agree, so the premise cannot be silently extended to every cell.'))
    clock('stage2_known_key_complete',plants=10)

def batch(law,lang,model,phase,start,count):
    clock('stage2_batch_before' if phase!='main' else 'stage3_batch_before',law=law,language=lang,model=model,phase=phase,start=start,count=count)
    ex=Experiment();begin=time.monotonic();rows=[]
    for i in range(start,start+count):rows.append(ex.packet(law,lang,model,i,phase))
    write(G/f'{phase}_{law}_{lang}_{model}_{start}.json',dict(rows=rows,seconds=time.monotonic()-begin))
    clock('batch_checkpoint',law=law,language=lang,model=model,phase=phase,completed=start+count)

def collect(phase,law,lang,model):
    rr=[]
    for p in G.glob(f'{phase}_{law}_{lang}_{model}_*.json'):rr.extend(read(p)['rows'])
    rr.sort(key=lambda r:r['index']);assert [r['index'] for r in rr]==list(range(len(rr)))
    return rr
def pvalue(vals,x,tail):return (1+sum(v>=x if tail=='upper' else v<=x for v in vals))/(1+len(vals))
def central(vals):
    vals=sorted(vals);return [vals[math.ceil(.025*len(vals))-1],vals[math.ceil(.975*len(vals))-1]]
def pilot():
    clock('stage2_evaluate_before');rows=[]
    for lang,model in itertools.product(('en','fi'),('P','T')):
        for law,reference,tail in [('L1249','C0nd','upper'),('C0nd','L1249','lower')]:
            ref=collect('reference',reference,lang,model);stand=collect('standin',law,lang,model)
            assert len(ref)==1024 and len(stand)==10
            vals=[r['primary'] for r in ref]
            hh=[dict(index=r['index'],value=r['primary'],raw_p=pvalue(vals,r['primary'],tail)) for r in stand]
            rows.append(dict(language=lang,model=model,standin_law=law,reference_law=reference,tail=tail,reference_central95=central(vals),reference_histogram=dict(collections.Counter(vals)),heldout=hh,successes=sum(r['raw_p']<.00125 for r in hh)))
    passed=all(r['successes']>=8 for r in rows if r['model']=='P')
    dump('PILOT',dict(passed=passed,packets=8272,rows=rows,minimum_corrected_p=8/1025,minimum_raw_p=1/1025))
    if not passed:dump('MAIN',dict(status='STOPPED_UNPOWERED',packets=0,rejected=[],corrected_eye_p=None,solver_constraint='no verdict',blocker='Mandatory Stage2 P-model separation rule failed; Stage3 is forbidden by the task.'))
    clock('stage2_complete',passed=passed,successes=[(r['language'],r['model'],r['standin_law'],r['successes']) for r in rows])

def main_summary():
    clock('stage3_evaluate_before');eye=read(R/'EYE.json')['primary'];rows=[];curves=[]
    for law,lang,model in itertools.product(LAWS,('en','fi'),('P','T')):
        rr=collect('main',law,lang,model);assert len(rr)==2048
        vals=[r['primary'] for r in rr];tail='upper' if law=='C0nd' else 'lower';p=pvalue(vals,eye,tail)
        rows.append(dict(law=law,language=lang,model=model,N=len(rr),eye=eye,central95=central(vals),raw_p=p,corrected_p=min(1,8*p),eligible=law!='W16'))
        curves.append(dict(law=law,language=lang,model=model,mean_count=[sum(r['curve'][d] for r in rr)/len(rr) for d in range(max(L))]))
    rejected=[law for law in LAWS[:-1] if all(r['corrected_p']<.01 for r in rows if r['law']==law)]
    dump('MAIN',dict(status='MEASURED',packets=40960,rows=rows,rejected=rejected,curves=curves,solver_constraint='no verdict' if not rejected else 'Prior-conditioned rejected laws: '+','.join(rejected),hard_width_bound=None))
    clock('stage3_complete',rejected=rejected)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['checks','batch','pilot','main_summary']);ap.add_argument('--law');ap.add_argument('--lang');ap.add_argument('--model');ap.add_argument('--phase');ap.add_argument('--start',type=int);ap.add_argument('--count',type=int);a=ap.parse_args()
    if a.mode=='batch':batch(a.law,a.lang,a.model,a.phase,a.start,a.count)
    else:globals()[a.mode]()
