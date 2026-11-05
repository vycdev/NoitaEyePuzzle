"""Calibration-book-only long-context features for synthetic puzzle text."""
from sj1042_common import *
import gzip,pickle
EN=frozenset('''a an the this that these those i me my mine we us our ours you your yours he him his she her hers it its they them their theirs who whom whose which what and or but nor so yet if then than because although though while when where how why as of in on at to for from by with without about into through over under after before between among not no yes do does did done have has had having be am is are was were been being can could shall should will would may might must all any each every some most much many few little other another such both either neither only even also too very here there now ever never always already still again once just more less enough out up down'''.split())
FI=frozenset('''ja sekä eli tai vai mutta vaan kuitenkin vaikka sillä koska kun kunnes että jotta jos ellei jollei kuin kuten niin myös vielä jo aina enää vasta aivan kyllä kai ehkä siis toki vain juuri edes ainakin sitten nyt tässä tuossa siellä täällä silloin näin ei en et emme ette eivät älä älkää eipä eikä enkä etkä ettei älköön on olen olet olemme olette ovat oli olin olit olimme olitte olivat ollut olleet olla olisi olisin olisit olisimme olisitte olisivat ole lienee lie minä sinä hän me te he se ne tämä tuo nämä nuo kuka mikä joku jokin kukaan mikään kaikki itse minun sinun hänen meidän teidän heidän sen niiden tämän tuon näiden noiden minua sinua häntä meitä teitä heitä sitä niitä tätä tuota näitä noita minulle sinulle hänelle meille teille heille sille niille tälle tuolle näille noille minulla sinulla hänellä meillä teillä heillä sillä niillä tällä tuolla näillä noilla joka jota jonka jossa josta johon jolla jolle jolta jotka joita joiden joissa joista joihin mitä miten miksi missä mistä mihin milloin kuinka kenen ketä paljon vähän hyvin kovin pois yli alla alle päälle kanssa ilman kautta jälkeen ennen vastaan mukaan luona luokse luota'''.split())
NAMES=['word_logp5','word_gain5','word_increment5v3','tag_gain7','tag_increment7v3',
       'skip_coherence3to15','content_recurrence4to100','content_clustering',
       'known_character_fraction','negative_repeat_trigram','negative_ascending',
       'function_fraction','mean_word_length','lexical_diversity']
class LM:
    def __init__(self,seqs,order,alpha=10.):
        self.order=order;self.alpha=alpha
        self.count=[None]+[collections.Counter() for _ in range(order)]
        self.ctx=[None]+[collections.Counter() for _ in range(order)]
        for seq in seqs:
            for n in range(1,order+1):
                self.count[n].update(tuple(seq[i:i+n]) for i in range(len(seq)-n+1))
                if n>1:self.ctx[n].update(tuple(seq[i:i+n-1]) for i in range(len(seq)-n+1))
        self.N=sum(self.count[1].values());self.V=len(self.count[1])+1
    def probabilities(self,seq,i):
        p=(self.count[1].get((seq[i],),0)+.1)/(self.N+.1*self.V);out=[p]
        for n in range(2,self.order+1):
            if i+1>=n:
                key=tuple(seq[i-n+1:i+1]);p=(self.count[n].get(key,0)+self.alpha*p)/(self.ctx[n].get(key[:-1],0)+self.alpha)
            out.append(p)
        return out
class Model:
    def __init__(self,A,texts):
        self.A=A;self.function=dict.fromkeys(sorted(EN if A==27 else FI))
        ws=[s.split() for s in texts];self.lex=collections.Counter(w for seq in ws for w in seq)
        self.word=LM(ws,5);self.taglm=LM([[self.tag(w) for w in seq] for seq in ws],7)
        # Distance3..15 word associations are learned without crossing book boundaries.
        self.content=collections.Counter(w for seq in ws for w in seq if self.iscontent(w))
        keep=set(w for w,n in self.content.most_common(5000) if n>=3)
        self.skip=collections.Counter();self.skip_total=0
        for seq in ws:
            for i,u in enumerate(seq):
                if u not in keep:continue
                for v in seq[i+3:i+16]:
                    if v in keep:self.skip[tuple(sorted((u,v)))]+=1;self.skip_total+=1
        self.content_total=sum(self.content.values())
    def tag(self,w):return 'W:'+w if w in self.function else 'S:'+w[-2:]
    def iscontent(self,w):return len(w)>=4 and w not in self.function
    def features(self,texts):
        if isinstance(texts,str):texts=[texts]
        totals=[0.]*14;tokens=pairs=triples=contentpairs=contentn=chars=0;allwords=[]
        wlp=wg=wi=tg=ti=skip=rec=cluster=known=repeat=ascending=func=wordlength=0.
        for text in texts:
            assert set(text)<=set(ABC[self.A]),'candidate contains a symbol outside the declared alphabet'
            ws=[w for w in text.split(' ')[1:-1] if w];tags=[self.tag(w) for w in ws];allwords.extend(ws)
            tokens+=len(ws);chars+=sum(map(len,ws));known+=sum(len(w) for w in ws if w in self.lex)
            func+=sum(w in self.function for w in ws);wordlength+=sum(map(len,ws))
            tri=list(zip(ws,ws[1:],ws[2:]));triples+=len(tri);repeat+=len(tri)-len(set(tri))
            pairs+=max(0,len(ws)-1);ascending+=sum(u<=v for u,v in zip(ws,ws[1:]))
            last={}
            for i,w in enumerate(ws):
                p=self.word.probabilities(ws,i);q=self.taglm.probabilities(tags,i)
                wlp+=math.log(p[4]);wg+=math.log(p[4]/p[0]);wi+=math.log(p[4]/p[2]);tg+=math.log(q[6]/q[0]);ti+=math.log(q[6]/q[2])
                if self.iscontent(w):
                    contentn+=1
                    if w in last and 4<=i-last[w]<=100:
                        rec+=1;cluster+=-math.log((i-last[w])/max(1,len(ws)))
                    last[w]=i
                    for v in ws[i+3:i+16]:
                        if not self.iscontent(v):continue
                        contentpairs+=1;c=self.skip.get(tuple(sorted((w,v))),0)
                        if c:
                            exp=self.skip_total*self.content[w]*self.content[v]/max(1,self.content_total**2)
                            skip+=max(0.,min(5.,math.log((c+.1)/(exp+.1))))
        d=max(1,tokens)
        return [wlp/d,wg/d,wi/d,tg/d,ti/d,skip/max(1,contentpairs),rec/max(1,contentn),cluster/max(1,contentn),
                known/max(1,chars),-repeat/max(1,triples),-ascending/max(1,pairs),func/d,wordlength/d,len(set(allwords))/d]
def train(A):
    clock('stage2_model_train_begin',A=A)
    books=[b for b in read(R/'RESERVATIONS1042.json')['books'] if b['A']==A and b['role']=='calibration'];texts=[]
    for b in books:
        s=Path(b['normalized']['path']).read_text()[:b['train_end']]
        # Full calibration-training portions, with no cross-book contexts.
        texts.append(s)
    model=Model(A,texts);p=G/'models'/f'judge_A{A}.pkl.gz'
    with p.open('wb') as stream:
        with gzip.GzipFile(filename='',fileobj=stream,mode='wb',compresslevel=3,mtime=0) as f:pickle.dump(model,f,protocol=5)
    write(R/f'MODEL_A{A}_1042.json',dict(A=A,model=pin(p),features=NAMES,books=books,
       training='Only first60% of each calibration book; no heldout books or decoder score tables in judge training.',
       source_characters=sum(map(len,texts)),word_tokens=model.word.N,vocabulary=len(model.lex),
       word_order=5,tag_order=7,skip_distance=[3,15],functions='fixed inventories in sj1042_model.py',implementation=pin(ROOT/'scripts/sj1042_model.py')))
    clock('stage2_model_train_complete',A=A,word_tokens=model.word.N)
def load(A,path=None):
    with gzip.open(path or G/'models'/f'judge_A{A}.pkl.gz','rb') as f:return pickle.load(f)
if __name__=='__main__':
    import importlib
    importlib.import_module('sj1042_model').train(int(sys.argv[1]))
