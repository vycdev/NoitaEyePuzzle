"""Materialize unique accepted practice texts using verdicts, never accuracy."""
import importlib.util,csv,struct
from pathlib import Path
spec=importlib.util.spec_from_file_location('bs1368',Path(__file__).with_name('bs1368_run.py'));c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
def select(plant,tag,calls):
 report=c.G/'outputs'/(tag+'_GRADE.json');g=c.read(report)
 outcome=dict(tag=tag,plant=plant,accepted_texts=g['accepted_texts'],outcome=g['decoder_outcome'])
 if g['accepted_texts']!=1:return outcome
 with Path(str(report)+'.csv').open() as f:
  accepted=[r for r in csv.DictReader(f) if r['accepted']=='1']
 assert len(accepted)==1;row=accepted[0];source=Path(calls[int(row['file'])]['binary']);p=c.read(c.OLD/'inputs'/(plant+'.json'));n=p['n'];a=p['a'];size=n*(a+1)+sum(map(len,p['ciphertext']));record=16+size*4
 with source.open('rb') as f:f.seek((int(row['rank'])-1)*record);raw=f.read(record)
 values=list(struct.unpack('<'+'i'*size,raw[16:]));key=dict(q=values[:n],T=[values[n+x*n:n+(x+1)*n] for x in range(a)]);off=n*(a+1);text=[]
 for ct in p['ciphertext']:text.append(values[off:off+len(ct)]);off+=len(ct)
 rule=c.assess(p,dict(key=key,plaintext=text),-2.46);assert rule['accepted'] and abs(rule['suffix_mean']-float(row['suffix_mean']))<1e-10
 output=c.G/'outputs'/(tag+'_SELECTED.json');c.write(output,dict(key=key,plaintext=text,accept_rule=rule,source=str(source.relative_to(c.ROOT)),rank=int(row['rank']),seconds=float(row['seconds']),selection='the sole distinct accepted text; accuracy is not consulted'))
 outcome.update(output=c.pin(output),first_certificate_seconds=float(row['seconds']),suffix_mean=rule['suffix_mean']);return outcome
def main():
 c.common();c.clock('materialize_selections');s=c.read(c.R/'STAGE1.json');rows=[]
 for arm,plants in s['arms'].items():
  for plant in plants:
   calls=[x for x in s['calls'] if x['tag'].startswith(arm+'_'+plant)]
   rows.append(select(plant,arm+'_'+plant+'_ARM',calls))
 if (c.R/'STAGE2.json').exists():
  s2=c.read(c.R/'STAGE2.json')
  for plant in s2['results']:
   # Stage 2 file order is the frozen seed order, or its one language run.
   tags=[f'S2_{plant}_{seed}' for seed in c.SEEDS] if s2['winner']=='seeded' else ['S2_'+plant]
   calls=[dict(binary=str(c.G/'outputs'/(tag+'.witnesses.bin'))) for tag in tags]
   rows.append(select(plant,'S2_'+plant+'_ARM',calls))
 c.write(c.R/'SELECTIONS.json',dict(input_only_selection=True,rows=rows))
if __name__=='__main__':main()
