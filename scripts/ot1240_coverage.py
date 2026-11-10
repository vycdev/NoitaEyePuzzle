"""Posthoc prefix information diagnostic; never reads the Eye or parent packets."""
import sys
from pathlib import Path
hint=Path(__file__).resolve().parents[1]
if hint.name=='generated':hint=hint.parent
sys.path.insert(0,str(hint/'scripts'))
from ot1240_model import *

@lru_cache(None)
def prior(lang):return np.exp(np.fromfile(G/("lm_"+lang+".bin"),dtype="<f8",count=27))

def count_cards(rows,lang):
 aa=actions();cards=set();letters=set();states=[]
 for row in rows:
  h=list(range(83))
  for v in row:
   letters.add(v);cards.add(h[aa[v][0]]);h=[h[aa[v][1][j]]for j in range(83)]
  states.append(h)
 mass=[sum(float(prior(lang)[v])for v in range(27)if h[aa[v][0]]in cards)for h in states]
 return dict(bound_original_cards=len(cards),distinct_letters=len(letters),log2_prefix_key_completions=math.lgamma(84-len(cards))/math.log(2),mean_next_read_card_named_mass=sum(mass)/len(mass))

def main():
 active=set()
 for line in(R/'CHILDREN1240.jsonl').read_text().splitlines():
  e=json.loads(line);k=(e['pid'],e['label'])
  if e['action']=='launch':active.add(k)
  else:active.remove(k)
 assert not active,'NO_CONCURRENT_NUMERICAL_WORK'
 rows=[]
 for p in sorted(R.glob('*_SEAL1240.json')):
  name=p.name.replace('_SEAL1240.json','');gp=R/(name+'1240.json');assert gp.exists();grades=read(gp)['rows'];gg={(r['case'],r['rung']):r for r in grades}
  for c in read(p)['outputs']:
   if c['kind']!='plant':continue
   a=read(ROOT/c['answer']['path']);ct=read(ROOT/c['input']['path'])['ct'];rr=dict(stage=name,case=c['label'],language=c['language'],book=a['source'][0]['book'],rung=c['rung'],full_ciphertext_labels=len({v for row in ct for v in row}),owner=gg[c['label'],c['rung']]['owner'])
   for n in(9,12,20):
    q=count_cards([row[:n]for row in a['latent']],c['language']);assert q['bound_original_cards']==len({v for row in ct for v in row[:n]});rr['prefix'+str(n)]=q
   rows.append(rr)
 bank=read(G/'pins/BANK1236_SP.json')['entries'];decoys=read(G/'pins/DECOYS1236_SP.json')['entries'];paired=[]
 for a,d in zip(bank,decoys):
  real=count_cards([[ABC.index(c)for c in s]for s in a['letters']],a['language']);null=count_cards([[ABC.index(c)for c in s]for s in d['letters']],a['language']);paired.append(dict(rank=a['rank'],language=a['language'],real=real,decoy=null,card_difference=real['bound_original_cards']-null['bound_original_cards']))
 summary={}
 for lang in('EN','FI'):
  ss=[x for x in paired if x['language']==lang];summary[lang]=dict(n=len(ss),real_min=min(x['real']['bound_original_cards']for x in ss),real_max=max(x['real']['bound_original_cards']for x in ss),real_mean=sum(x['real']['bound_original_cards']for x in ss)/len(ss),decoy_mean=sum(x['decoy']['bound_original_cards']for x in ss)/len(ss),paired_equal=sum(x['card_difference']==0 for x in ss),real_next_named_mass=sum(x['real']['mean_next_read_card_named_mass']for x in ss)/len(ss),decoy_next_named_mass=sum(x['decoy']['mean_next_read_card_named_mass']for x in ss)/len(ss))
 dump('PREFIX_BINDING_DIAGNOSTIC1240',dict(utc=utc(),source=pin(Path(__file__)),metric='Distinct original cards read by the supplied prefix under the fixed action law, before any unknown glyph naming. Conditional on prefix consistency, the remaining initial-key completions are exactly(83-K)!; this is only prefix key space, not full-ciphertext uncertainty. Next-card named mass averages development unigram probability over letters whose next read card is already named, across all9bodies. On synthetic packets this equals the distinct observed glyph count in those positions by bijectivity.',plants=rows,bank=paired,bank_summary=summary,scope='Posthoc source/prefix diagnostic only; all280real and paireddecoy strings, unchanged order. No actual ciphertext read, no actual prefilter, no threshold selected, no recovery-gate or SIGNAL credit. Repeated rung observations of a packet are paired, not independent samples.'))
 print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
