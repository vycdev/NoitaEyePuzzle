"""Lane1 administrative folds; never opens other lanes' research results."""
import sys
from study import *
def fold():
 p=ROOT/'notes/IDEAS.md';text=p.read_text();folded=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=q.read_bytes();sha=hashlib.sha256(b).hexdigest()
  if sha not in text:
   text+='\n\n<!-- step398 administrative fold: '+q.name+'; sha256:'+sha+' -->\n\n'+b.decode().replace('(../notes/','(')+'\n';folded.append(dict(path=str(q.relative_to(ROOT)),sha256=sha))
  q.unlink()
 p.write_text(text);save(OUT/('FOLD_'+str(time.time_ns())+'.json'),folded)
def ledger(summary,row):
 fold();p=ROOT/'notes/IDEAS.md';text=p.read_text();at=text.find('\n## ')
 if at>=0:text=text[at:]
 text=summary+'\n'+text
 marker='## Step398 K0 source-side lateness — October30,2026'
 if marker in text:
  start=text.index(marker);end=text.find('\n## ',start+4);text=text[:start]+text[end if end>=0 else len(text):]
 text=text[:text.find('\n## ')]+ '\n\n'+marker+'\n\n'+row+'\n'+text[text.find('\n## '):]
 p.write_text(text)
def map_entry(observed,limits,nexttask):
 p=ROOT/'data/research-map.json';x=read(p);nid='k0-source-side-lateness';x['nodes']=[n for n in x['nodes'] if n['id']!=nid]
 x['nodes'].append(dict(id=nid,parent='fingerprint-catalogue',title='K0 source-side lateness under fixed legal actions',kind='test',status='calibration',entryCondition='Owner-requested step398: synthetic source intervention under fixed canonical K0, published scalars only.',rule='Freeze factory/scorer/exporter before pilot; toy renewal law and 8-arm frequency-preserving source ladder; power gate before fresh main; own block nulls and six floors.',observed=observed,limits=limits,next=nexttask,description='Vary plaintext re-convergence while holding the cipher and key distribution fixed; distinguish source onset from read-path transport.',evidence=[dict(path='notes/K0_SOURCE_SIDE_LATENESS_20261030.md',label='Step398 staged synthetic report'),dict(path='results/k0_source_side_lateness_20261030/REHEARSAL.json',label='Serialized pre-pilot branch controls')]))
 x['updated']='2026-10-30';save(p,x)
if __name__=='__main__':fold()
