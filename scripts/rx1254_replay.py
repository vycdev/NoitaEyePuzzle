"""Input-only deterministic replay; no solver search or historical answer read.

Restore public body files from committed source URLs first if missing; hashes
are checked before use. All replay writes stay under generated/rx1254/replay.
"""
from rx1254_puzzle import *
import unicodedata,functools

def original_corpus(lang,role):
 out=[]
 for b in read(ROOT/'results/tcwall_1249_20261110/SOURCES1249.json')['books']:
  if b['language']!=lang:continue
  bp=ROOT/b['body']['path'];assert pin(bp)==b['body'];ps=[]
  for para in re.split(r'\n\s*\n',bp.read_text()):
   s=unicodedata.normalize('NFKD',para.lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
   if len(s)>=140:ps.append(s)
  out.append((b['book'],ps))
 assert len(out)==2;return out

def regen1249():
 saved=model.corpus;model.corpus=original_corpus;rows=[]
 # Explicit cohort allowlist from the committed1249 reproduction receipt.
 cohorts=[c['name'] for c in read(ROOT/'results/tcwall_1249_20261110/REPRODUCTION1249.json')['cohorts']]
 try:
  for name in cohorts:
   cohort=read(ROOT/f'results/tcwall_1249_20261110/INPUTS_{name}.json');plants=[]
   for c in cohort['cases']:
    if c['type']!='plant':continue
    p,a=model.plant(c['language'],c['seed'],kind='S3');hidden=set(ORDER[:cohort['k']]);p.update(crib=a['plaintext'],fixed_q=a['q'],fixed_actions={str(j):rr for j,rr in enumerate(a['T']) if j not in hidden},cap=cohort['cap'],fold_words=True,engine='matrix');ip=G/'replay'/(c['tag']+'.json');ap=G/'replay'/(c['tag']+'.answer.json');write(ip,p);write(ap,a);assert pin(ip)['sha256']==c['input']['sha256'];assert pin(ap)['sha256']==c['answer']['sha256'];plants.append(p);rows.append(dict(tag=c['tag'],input_matches=True,generated_answer_hash_matches=True))
   for j,c in enumerate(x for x in cohort['cases'] if x['type']=='null'):
    cert=read(ROOT/c['certificate']['path']);p,got=model.matched_null(plants[(0,2)[j]],cert['seed']);assert got==cert;ip=G/'replay'/(c['tag']+'.json');write(ip,p);assert pin(ip)['sha256']==c['input']['sha256'];rows.append(dict(tag=c['tag'],input_matches=True,null_certificate_matches=True))
 finally:model.corpus=saved
 return rows

def own_replay():
 rows=[]
 # Fresh ten known-key packets and six decimation plants.
 for i in range(10):
  p,a=plant('EN' if i<5 else 'FI',1254000001000+i,0,30);ip=G/'replay'/f'roundtrip{i}.json';write(ip,p);assert pin(ip)['sha256']==pin(G/'inputs'/f'roundtrip{i}.json')['sha256'];rows.append(dict(tag=f'roundtrip{i}',input_matches=True))
 for k in (1,2,4):
  for i,lang in enumerate(('EN','FI')):
   p,a=plant(lang,1254000003000+k*10+i,k,120);p['soft_iterations']=60;tag=f'decimation_k{k}_{lang}';ip=G/'replay'/(tag+'.json');write(ip,p);assert pin(ip)['sha256']==pin(G/'inputs'/(tag+'.json'))['sha256'];rows.append(dict(tag=tag,input_matches=True))
 if (R/'INPUTS_ABLATION1254.json').exists():
  for c in read(R/'INPUTS_ABLATION1254.json')['cases']:
   p,a=plant(c['language'],c['seed'],17,300);p['fixed_actions'][str(c['supplied'])]=a['T'][c['supplied']];ip=G/'replay'/(c['tag']+'.json');write(ip,p);assert pin(ip)['sha256']==c['input']['sha256'];rows.append(dict(tag=c['tag'],input_matches=True))
 return rows

def main():
 clock('input_replay');old=regen1249();own=own_replay();dump('REPLAY1254',dict(utc=utc(),status='PASS',original1249=old,own=own,no_search=True,no_historical_answer_files_read=True));print('PASS',len(old),'original1249 inputs/nulls,',len(own),'own input replays',flush=True)
if __name__=='__main__':main()
