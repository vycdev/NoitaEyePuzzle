"""Frozen T-only three-word grammar proxies and packet character dependence."""
from finnish_v4_929_common import *
import numpy as np
from finnish_v4_929_legacy_rule import NUMLEX
ABC='abcdefghijklmnopqrstuvwxyzäöå '
FUNCTION_WORDS=frozenset('''ja sekä eli tai vai mutta vaan kuitenkin vaikka sillä koska kun kunnes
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
pois yli alla alle päälle kanssa ilman kautta jälkeen ennen vastaan mukaan luona luokse luota
'''.split())
MODES=['F','S'];AS=[1.,10.,100.];BS=[1.,10.,100.];BETAS=[1.,2.,4.]
_MODELS=None
def tag(w,mode):return 'W:'+w if w in FUNCTION_WORDS else 'C' if mode=='F' else 'S:'+w[-2:]
def models():
    global _MODELS
    if _MODELS is None:
        texts=[(O/f'text{b}.txt').read_text().split() for b in TBOOKS]
        _MODELS={}
        for mode in MODES:
            ts=[[tag(w,mode) for w in ws] for ws in texts]
            un=collections.Counter(t for v in ts for t in v)
            bi=collections.Counter(p for v in ts for p in zip(v,v[1:]))
            tri=collections.Counter(p for v in ts for p in zip(v,v[1:],v[2:]))
            _MODELS[mode]=dict(un=un,bi=bi,tri=tri,N=sum(un.values()),V=len(un),p2={},p3={})
    return _MODELS
def pairprob(m,u,v,a):
    key=(u,v,a)
    if key not in m['p2']:
        p=(m['un'].get(v,0)+.1)/(m['N']+.1*(m['V']+1))
        p2=(m['bi'].get((u,v),0)+a*p)/(m['un'].get(u,0)+a)
        m['p2'][key]=(p2,math.log(p2/p))
    return m['p2'][key]
def triincrement(m,t,u,v,a,b):
    key=(t,u,v,a,b)
    if key not in m['p3']:
        p2=pairprob(m,u,v,a)[0]
        p3=(m['tri'].get((t,u,v),0)+b*p2)/(m['bi'].get((t,u),0)+b)
        m['p3'][key]=math.log(p3/p2)
    return m['p3'][key]
def features(pt,old=None):
    ws=[[w for w in ''.join(ABC[x] for x in body).split(' ')[1:-1] if w] for body in pt]
    if old is None:
        from finnish_v4_929_legacy_source import features as base
        old=base(pt,30)
        pairs=[p for w in ws for p in zip(w,w[1:])]
        nt=sum(map(len,ws));trigrams=[list(zip(w,w[1:],w[2:])) for w in ws]
        old.update(ascending_pair_fraction=sum(u<=v for u,v in pairs)/max(1,len(pairs)),
                   repeat_trigram_fraction=sum(len(t)-len(set(t)) for t in trigrams)/max(1,sum(map(len,trigrams))),
                   numeric_fraction=sum(w in NUMLEX for v in ws for w in v)/max(1,nt))
    counts=np.bincount(sum(pt,[]),minlength=30)
    target=np.bincount([x for body in pt for x in body[3:]],minlength=30)
    iid=np.log((counts+.5)/(sum(counts)+15))
    char=(old['score']-float(target@iid))/sum(target)
    B={};I={}
    for mode,m in models().items():
        ts=[[tag(w,mode) for w in v] for v in ws]
        pairs=collections.Counter(p for v in ts for p in zip(v,v[1:]))
        triples=collections.Counter(p for v in ts for p in zip(v,v[1:],v[2:]))
        npair=max(1,sum(pairs.values()));ntri=max(1,sum(triples.values()))
        for a in AS:
            B[f'{mode}:{a}']=sum(n*pairprob(m,u,v,a)[1] for (u,v),n in pairs.items())/npair
            for b in BS:I[f'{mode}:{a}:{b}']=sum(n*triincrement(m,t,u,v,a,b) for (t,u,v),n in triples.items())/ntri
    return dict(character=char,word_cost=old['unigram_cost']+2*old['oov_chars'],
                repeat=old['repeat_trigram_fraction'],ascending=old['ascending_pair_fraction'],
                numeric=old['numeric_fraction'],B=B,I=I)
def order(f,r):return f['B'][f"{r['mode']}:{r['a']}"]+r['beta']*f['I'][f"{r['mode']}:{r['a']}:{r['b']}"]
def reasons(f,r):
    return [k for k,v in [('character',f['character']<r['character_floor']),('word_cost',f['word_cost']>r['word_ceiling']),('order',order(f,r)<r['order_floor']),('repeat',f['repeat']>.07290076335877863),('ascending',f['ascending']>.7201550387596899),('numeric',f['numeric']>.30)] if v]
def accepts(f,r):return not reasons(f,r)
