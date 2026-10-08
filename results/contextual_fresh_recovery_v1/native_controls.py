"""Tiny generic-Python versus native contextual raw-mass controls."""
import importlib.util,json,math,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
def main():
 spec=importlib.util.spec_from_file_location('contextual_model',OUT/'contextual_model.py');py=importlib.util.module_from_spec(spec);spec.loader.exec_module(py)
 rr=importlib.util.spec_from_file_location('context_rerank',ROOT/'scripts/context_rerank_v1.py');rrm=importlib.util.module_from_spec(rr);rr.loader.exec_module(rrm)
 alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ';A=len(alpha);symbols={c:i for i,c in enumerate(alpha)}
 rows=[];unigrams={'A':3,'B':2,'Å':2,'Ä':1,'Ö':1}
 for c,n in unigrams.items():rows.append(([symbols[c]],n))
 for gram,n in [('AÅ',2),('ÅB',1),('BÄ',2),('ÄÖ',1),('AÅBÄÖA',1)]:rows.append(([symbols[c] for c in gram],n))
 obj={'format':'context-rerank-ngram-v1','alphabet':alpha,'max_context':5,'counts':[{'tokens':seq,'count':n} for seq,n in rows]}
 wb=rrm.WittenBellModel(obj);words={'A':0.5,'AÅ':0.3,'ÅA':0.2};model=py.ContextualModel(alpha,wb,words)
 src=OUT/'contextual_refiner.cpp';exe=ROOT/'results/contextual_lexical_trial_v1/contextual_refiner.exe'
 assert exe.exists(),'compile and pin contextual_refiner.exe before running controls'
 mmap=[i%A for i in range(83)];strings=['A','AÅB','ÄÖAÅ','ÅÄÖAÅB']
 records=[]
 for text in strings:
  ids=[symbols[c] for c in text];used={};body=[]
  for c in ids:
   k=used.get(c,0);body.append(c+k*A);used[c]=k+1
  lines=[f'{A} {len(rows)}']
  lines += [str(len(seq))+' '+' '.join(map(str,seq))+' '+str(n) for seq,n in rows]
  lines.append(str(len(words)))
  for w,q in words.items():lines.append(str(len(w))+' '+' '.join(str(symbols[c]) for c in w)+' '+format(q,'.17g'))
  lines += ['1',str(len(body))+' '+' '.join(map(str,body)),'1',' '.join(map(str,mmap))]
  proc=subprocess.run([str(exe),'--score-only'],input=('\n'.join(lines)+'\n').encode('ascii'),capture_output=True,timeout=20,cwd=ROOT)
  assert proc.returncode==0,proc.stderr.decode(errors='replace');native=json.loads(proc.stdout);assert len(native['scored'])==1,(text,native)
  expected=model.score(text);actual=native['scored'][0]['raw_log_mass'];assert abs(expected-actual)<1e-11,(text,expected,actual)
  records.append({'text_as_ids':[symbols[c] for c in text],'utf8_text':text,'python_log_raw_mass':expected,'native_log_raw_mass':actual,'abs_error':abs(expected-actual)})
 # Ensure the one-character word edge and character fallback both contribute.
 pchar=wb.probability((),symbols['A']);hand=0.5*pchar+0.5*words['A'];assert abs(math.exp(model.score('A'))-hand)<1e-12
 # Body reset semantics: score concatenation is evaluated as one body; split lines reset context.
 split='AÅ'; separate=model.score('A')+model.score('Å'); together=model.score(split);assert abs(separate-together)>1e-8
 # No old length-only renewal normalizer is applied: raw D[1] equals the explicit mass above.
 assert abs(math.exp(records[0]['native_log_raw_mass'])-hand)<1e-12
 print(json.dumps({'status':'PASS','alphabet_size':A,'strings':records,'one_char_overlap_raw_mass':hand,
  'two_body_reset_log_mass':separate,'one_body_concatenated_log_mass':together,
  'max_abs_error':max(x['abs_error'] for x in records),'checks':['generic Python DP equals native DP','ÅÄÖ encoded as integer IDs',
  'one-letter word edge and character edge are both retained','raw D[n] compared directly with no length normalizer','body context resets']} ,ensure_ascii=False))
if __name__=='__main__':main()
