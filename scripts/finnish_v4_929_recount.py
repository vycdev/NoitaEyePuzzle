"""Independent specification-based scorer; imports no production scorer or model.

Reads raw serialized synthetic packets and pinned training artifacts. Rebuilds
all lexical/tag counts and compares every scalar feature, decision and grid count.
"""
import os,sys,json,math,hashlib,time,collections,itertools
from pathlib import Path
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[name]='1'
sys.dont_write_bytecode=True
import numpy as np
from finnish_v4_929_common import ROOT,R,G,O,POOL,TBOOKS,checkpoint,charge,write,read,sha
ALPHABET='abcdefghijklmnopqrstuvwxyzäöå '
# Separate literal transcription of the frozen inventory, no code/data import.
FUNCTION_SET=set('''ja sekä eli tai vai mutta vaan kuitenkin vaikka sillä koska kun kunnes
että jotta jos ellei jollei kuin kuten niin myös vielä jo aina enää vasta aivan kyllä kai ehkä
siis toki vain juuri edes ainakin kuitenkin sitten nyt tässä tuossa siellä täällä silloin näin
ei en et emme ette eivät älä älkää eipä eikä enkä etkä ettei älköön
on olen olet olemme olette ovat oli olin olit olimme olitte olivat ollut olleet olla olisi olisin
olisit olisimme olisitte olisivat ole lienee lie olivat
minä sinä hän me te he se ne tämä tuo nämä nuo kuka mikä joku jokin kukaan mikään kaikki itse
minun sinun hänen meidän teidän heidän sen niiden tämän tuon näiden noiden
minua sinua häntä meitä teitä heitä sitä niitä tätä tuota näitä noita
minulle sinulle hänelle meille teille heille sille niille tälle tuolle näille noille
minulla sinulla hänellä meillä teillä heillä sillä niillä tällä tuolla näillä noilla
joka jota jonka jossa josta johon jolla jolle jolta jonka jotka joita joiden joissa joista joihin
mitä miten miksi missä mistä mihin milloin kuinka ken kuka kenen ketä paljon vähän hyvin kovin
pois yli alla alle päälle kanssa ilman kautta jälkeen ennen vastaan mukaan luona luokse luota'''.split())
def number_set():
    units=['nolla','yksi','kaksi','kolme','neljä','viisi','kuusi','seitsemän','kahdeksan','yhdeksän']
    ordinal_units=['ensimmäinen','toinen','kolmas','neljäs','viides','kuudes','seitsemäs','kahdeksas','yhdeksäs']
    ordinal_stems=['yhdes','kahdes','kolmas','neljäs','viides','kuudes','seitsemäs','kahdeksas','yhdeksäs']
    def cardinal(n):
        if n<10:return units[n]
        if n==10:return 'kymmenen'
        if n<20:return units[n-10]+'toista'
        if n<100:return units[n//10]+'kymmentä'+(units[n%10] if n%10 else '')
        prefix='sata' if n<200 else units[n//100]+'sataa'
        return prefix+(cardinal(n%100) if n%100 else '')
    roots=set(cardinal(n) for n in range(1000))
    for n in range(1,100):
        if n<10:s=ordinal_units[n-1]
        elif n==10:s='kymmenes'
        elif n<20:s=ordinal_stems[n-11]+'toista'
        else:s=ordinal_stems[n//10-1]+'kymmenes'+(ordinal_units[n%10-1] if n%10 else '')
        roots.add(s)
    roots.update('tuhat tuhatta tuhatten tuhannen tuhannes miljoona miljoonaa miljoonan miljoonas'.split())
    roots.update('yhtä yhtäkin yhden yhdellä yhdelle yhdestä yhdessä yhtenä yhdeksi kahta kahden kahdella kahdelle kahdesta kahdessa kahtena kahdeksi kolmea kolmen kolmella neljää neljän viittä viiden kuutta kuuden seitsemää seitsemän kahdeksaa kahdeksan yhdeksää yhdeksän kymmentä kymmenen ensimmäistä ensimmäisen ensimmäisellä toista toisen toisella kolmatta kolmannen kolmannella'.split())
    endings=['','n','a','ä','ssa','ssä','sta','stä','lla','llä','lta','ltä','lle','na','nä','ksi','tta','ttä','ineen','kin','kaan','kään']
    return set(root+ending for root in roots for ending in endings)
def convert(word,variant):
    if word in FUNCTION_SET:return 'W:'+word
    if variant=='F':return 'C'
    return 'S:'+word[-2:]
class Independent:
    def __init__(self):
        self.texts=[(O/('text%d.txt'%n)).read_text().split() for n in TBOOKS]
        self.lex=collections.Counter(itertools.chain.from_iterable(self.texts))
        self.N=sum(self.lex.values());self.V=len(self.lex);self.numbers=number_set()
        self.table=np.load(O/'lm30.npy');self.models={}
        for kind in ['F','S']:
            mono=collections.Counter();pair=collections.Counter();triple=collections.Counter()
            for text in self.texts:
                tags=[convert(w,kind) for w in text]
                mono.update(tags)
                for j in range(len(tags)-1):pair[(tags[j],tags[j+1])]+=1
                for j in range(len(tags)-2):triple[tuple(tags[j:j+3])]+=1
            self.models[kind]=(mono,pair,triple,{}, {})
    def pair(self,mode,u,v,alpha):
        mono,counts,tri,cache,_=self.models[mode];key=(alpha,u,v)
        if key not in cache:
            p0=(mono[v]+.1)/(sum(mono.values())+.1*(len(mono)+1))
            p2=(counts[(u,v)]+alpha*p0)/(mono[u]+alpha)
            cache[key]=(p0,p2,math.log(p2)-math.log(p0))
        return cache[key]
    def increment(self,mode,t,u,v,a,b):
        mono,pair,triple,_,cache=self.models[mode];key=(a,b,t,u,v)
        if key not in cache:
            prior=self.pair(mode,u,v,a)[1]
            probability=(triple[(t,u,v)]+b*prior)/(pair[(t,u)]+b)
            cache[key]=math.log(probability)-math.log(prior)
        return cache[key]
    def score(self,bodies):
        frequencies=collections.Counter(itertools.chain.from_iterable(bodies))
        denominator=sum(frequencies.values())+15
        character_terms=[];word_cost=0.;words=[]
        for body in bodies:
            for j in range(3,len(body)):
                a,b,c,d=body[j-3:j+1]
                ix=27000*a+900*b+30*c+d
                character_terms.append(float(self.table[ix])-math.log((frequencies[d]+.5)/denominator))
            raw=''.join(ALPHABET[x] for x in body).split(' ')
            closed=[w for w in raw[1:-1] if w];words.append(closed)
            for w in closed:
                word_cost+=math.log((self.N+.1*(self.V+1))/(self.lex[w]+.1))
                if not self.lex[w]:word_cost+=2*len(w)
        pairs=ascending=triples=repeated=numeric=tokens=0
        B={};I={}
        for ws in words:
            tokens+=len(ws);numeric+=sum(w in self.numbers for w in ws)
            pairs+=max(0,len(ws)-1);ascending+=sum(ws[j]<=ws[j+1] for j in range(len(ws)-1))
            tr=[tuple(ws[j:j+3]) for j in range(len(ws)-2)]
            triples+=len(tr);repeated+=len(tr)-len(set(tr))
        for mode in ['F','S']:
            tw=[[convert(w,mode) for w in ws] for ws in words]
            pp=collections.Counter(tuple(ts[j:j+2]) for ts in tw for j in range(len(ts)-1))
            tt=collections.Counter(tuple(ts[j:j+3]) for ts in tw for j in range(len(ts)-2))
            for a in [1.,10.,100.]:
                B[f'{mode}:{a}']=math.fsum(count*self.pair(mode,u,v,a)[2] for (u,v),count in pp.items())/max(1,pairs)
                for b in [1.,10.,100.]:I[f'{mode}:{a}:{b}']=math.fsum(count*self.increment(mode,t,u,v,a,b) for (t,u,v),count in tt.items())/max(1,triples)
        return dict(character=math.fsum(character_terms)/len(character_terms),word_cost=word_cost,
                    repeat=repeated/max(1,triples),ascending=ascending/max(1,pairs),numeric=numeric/max(1,tokens),B=B,I=I)
def order_value(f,r):
    return f['B'][str(r['mode'])+':'+str(r['a'])]+r['beta']*f['I'][str(r['mode'])+':'+str(r['a'])+':'+str(r['b'])]
def decision(f,r):
    if f['repeat']>.07290076335877863 or f['ascending']>.7201550387596899 or f['numeric']>.30:return False
    if f['word_cost']>r['word_ceiling'] or f['character']<r['character_floor']:return False
    return order_value(f,r)>=r['order_floor']
def flatten(x,path=''):
    if isinstance(x,dict):
        out={}
        for k,v in x.items():out.update(flatten(v,path+'/'+k))
        return out
    return {path:float(x)}
def run():
    checkpoint('stage3_independent_C_before');t=time.monotonic();source=Independent()
    ff=read(R/'FEATURE_FREEZE.json')
    assert hashlib.sha256('\n'.join(sorted(FUNCTION_SET)).encode()).hexdigest()==ff['inventory_sha256']
    features=[];metadata=[];maximum=0.;mismatches=[];rule=read(R/'FREEZE.json')['rule']
    for i,line in enumerate((G/'calibration_v4.jsonl').open()):
        row=json.loads(line);f=source.score(row['plaintext']);a=flatten(f);b=flatten(row['features'])
        assert a.keys()==b.keys()
        error=max(abs(a[k]-b[k]) for k in a);maximum=max(maximum,error)
        if error>1e-7:mismatches.append(dict(index=i,feature_error=error))
        # Expected decision is derived here from the recorded feature scalars,
        # not by importing any production decision function.
        if decision(f,rule)!=decision(row['features'],rule):mismatches.append(dict(index=i,decision=True))
        features.append(f);metadata.append({k:v for k,v in row.items() if k not in ['features','plaintext']})
        if (i+1)%1024==0:print('independent recount',i+1,'seconds',round(time.monotonic()-t,2),flush=True)
        assert time.monotonic()-t<1200,'independent recount numerical cap'
    grid=read(G/'grid.json');char=np.array([f['character'] for f in features]);cost=np.array([f['word_cost'] for f in features])
    fixed=np.array([f['repeat']<=.07290076335877863 and f['ascending']<=.7201550387596899 and f['numeric']<=.30 for f in features])
    books={str(b):np.array([i for i,r in enumerate(metadata) if r.get('book')==b],dtype=int) for b in POOL}
    nulls={k:np.array([i for i,r in enumerate(metadata) if r['kind']==k],dtype=int) for k in ['NONE','WORD_SALAD','DICTIONARY','REFRAIN','NUMBERS']}
    eligible=reachable=0
    for gi,z in enumerate(grid):
        r=z['rule'];q=r['q'];margin=r['margin'];val=np.array([order_value(f,r) for f in features])
        quantiles={bid:(sorted(char[rows])[math.floor(q*255)],sorted(cost[rows])[math.floor((1-q)*255)],sorted(val[rows])[math.floor(q*255)]) for bid,rows in books.items()}
        def accepted(ids):
            cf=min(quantiles[b][0] for b in ids)-margin
            ceiling=max(quantiles[b][1] for b in ids)+100*margin
            of=min(quantiles[b][2] for b in ids)-margin
            return fixed&(char>=cf)&(cost<=ceiling)&(val>=of)
        actual={k:int(sum(accepted(list(books))[rows])) for k,rows in nulls.items()}
        lobo={bid:int(sum(~accepted([k for k in books if k!=bid])[rows])) for bid,rows in books.items()}
        if actual!=z['C_accepted'] or lobo!=z['lobo_rejected']:mismatches.append(dict(grid_index=gi,grid_counts=True))
        e=max(lobo.values())<=2;eligible+=e;reachable+=e and actual['NONE']==0 and max(actual[k] for k in nulls if k!='NONE')<=1
    expected=read(R/'CALIBRATION.json');assert eligible==expected['lobo_eligible'] and reachable==expected['reachable']
    result=dict(label='FAILED_CONTROL' if mismatches else 'PASS',C_rows=len(features),C_grid_points=len(grid),C_grid_counts_match=not mismatches,
                maximum_feature_difference=maximum,mismatches=mismatches,H_rows=0,validation_rows=0,
                H_validation_reason='NOT_RUN: frozen C reachability stop',imports_production_features=False,
                independent_scorer_sha256=sha(Path(__file__)),rows_sha256=sha(G/'calibration_v4.jsonl'),seconds=time.monotonic()-t)
    write(R/'RECOUNT.json',result);charge('stage3_independent_C_recount',time.monotonic()-t)
    checkpoint('stage3_complete',label=result['label'],rows=len(features),maximum_feature_difference=maximum,mismatches=len(mismatches))
    assert not mismatches,'FAILED_CONTROL'
if __name__=='__main__':run()
