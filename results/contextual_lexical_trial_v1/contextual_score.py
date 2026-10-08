"""Exact raw boundary mass for word/character Witten-Bell token paths."""
from __future__ import annotations
from collections import defaultdict
import gzip,importlib.util,json,math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
DESIGN=ROOT/'results/contextual_lexical_design_v1'
FROZEN=ROOT/'results/lexical_selection_diagnostic_v1'
MODELS=ROOT/'results/context_search_trial_v1'
RERANK=ROOT/'scripts/context_rerank_v1.py'

def logadd(a:float,b:float)->float:
    if a==-math.inf:return b
    if b==-math.inf:return a
    m=max(a,b);return m+math.log1p(math.exp(min(a,b)-m))

def load_json(path:Path):
    opener=gzip.open if path.suffix=='.gz' else open
    with opener(path,'rt',encoding='utf-8') as f:return json.load(f)

def wb_class():
    spec=importlib.util.spec_from_file_location('context_rerank_v1',RERANK)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod.WittenBellModel

def recover_word_distribution(old_probs:dict[str,float],wb,alphabet:str):
    """Remove the old half-unigram mass from one-character token entries."""
    unigram_total=wb.unigram_total;A=len(alphabet)
    char_fallback={c:0.5*(wb.unigrams[i]+0.5)/(unigram_total+0.5*A) for i,c in enumerate(alphabet)}
    masses={}
    for token,p in old_probs.items():
        mass=p-(char_fallback[token] if len(token)==1 else 0.0)
        if mass < -1e-12:raise ValueError(f'negative recovered word mass for {token!r}: {mass}')
        masses[token]=max(0.0,mass)
    total=sum(masses.values())
    if abs(total-0.5)>1e-10:raise ValueError(f'recovered empirical word branch mass must be 0.5, got {total:.17g}')
    q={w:m/0.5 for w,m in masses.items() if m>0}
    if abs(sum(q.values())-1)>2e-10:raise ValueError('word branch distribution failed normalization')
    return q,{'old_token_types':len(old_probs),'word_types':len(q),'recovered_word_mass':total,
              'max_word_length':max(map(len,q)),'word_probability_sum':sum(q.values()),
              'removed_unigram_fallback_mass':sum(char_fallback.values())*0.5}

class ContextualModel:
    def __init__(self,alphabet:str,wb,word_probabilities:dict[str,float]):
        self.alphabet=alphabet;self.wb=wb;self.word_probabilities=word_probabilities
        self.trie={}
        for word,p in word_probabilities.items():
            node=self.trie
            for ch in word:node=node.setdefault(ch,{})
            node[None]=math.log(p)

    def score(self,text:str)->float:
        """Log D[n], the raw mass ending at a token boundary; no Z_n division."""
        if any(c not in self.alphabet for c in text):return -math.inf
        n=len(text);dp=[-math.inf]*(n+1);dp[0]=0.0;lnhalf=math.log(0.5)
        for i in range(n):
            if dp[i]==-math.inf:continue
            hist=tuple(text[max(0,i-5):i]);lpchar=lnhalf+self.wb.log_probability(tuple(self.alphabet.index(c) for c in hist),self.alphabet.index(text[i]))
            dp[i+1]=logadd(dp[i+1],dp[i]+lpchar)
            node=self.trie
            for j in range(i,n):
                node=node.get(text[j])
                if node is None:break
                if None in node:dp[j+1]=logadd(dp[j+1],dp[i]+lnhalf+node[None])
        return dp[n]

def load_context_model(lang:str):
    alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ' if lang=='en' else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'
    old=json.loads((FROZEN/f'{lang}_token_probabilities.json').read_bytes())
    wb=wb_class()(load_json(MODELS/f'{lang}.ngram.json.gz'))
    if wb.alphabet!=alphabet:raise ValueError('frozen context-model alphabet mismatch')
    words,meta=recover_word_distribution(old,wb,alphabet)
    return ContextualModel(alphabet,wb,words),meta

def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--control',action='store_true');p.add_argument('--language',choices=['en','fi']);p.add_argument('--text');a=p.parse_args()
    if a.control:
        # Rawmass semantics: no old length renewal normalizer is used.
        m,_=load_context_model('en');assert abs(m.score('A')-math.log(0.5*m.wb.probability((),0)+0.5*m.word_probabilities.get('A',0)))<1e-12
        print('contextual scorer controls passed');return
    if not a.language or a.text is None:p.error('--language and --text required')
    m,meta=load_context_model(a.language);print(json.dumps({'log_raw_boundary_mass':m.score(a.text),'word_model':meta},ensure_ascii=False))
if __name__=='__main__':main()
