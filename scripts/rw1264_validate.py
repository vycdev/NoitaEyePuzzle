"""Independent integer-frequency and exact-rational audit of frozen RETWIDTH decisions."""
from rw1264_common import *
from fractions import Fraction

def main():
 clock('validation_before');protocol=read(R/'PROTOCOL.json')
 for f in protocol['script_pins']+protocol['pinned_files']+protocol['public_inputs']:
  assert pin(ROOT/f['path'])==f
 for book in protocol['books']:assert pin(ROOT/book['body']['path'])==book['body']
 record=read(R/'MAIN.json');cells=read(R/'MAIN_CELLS.json')['cells'];assert len(cells)==28
 data={};keyseeds=set();counts_checked=0
 for cell in cells:
  assert pin(ROOT/cell['bulk']['path'])==cell['bulk']
  rows=read(ROOT/cell['bulk']['path']);assert len(rows)==4096
  assert [r['index'] for r in rows]==list(range(4096))
  for r in rows:
   cs=r['counts'];assert all(len(v)==3 and all(type(x)==int and x>=0 for x in v) for v in cs.values())
   for i in range(3):assert cs['raw'][i]>=cs['opening'][i]>=cs['backbone'][i]>=cs['S3'][i]>=cs['U'][i]
   ks=r['seed']+10**7*(KINDS.index(cell['kind'])+1);assert ks not in keyseeds;keyseeds.add(ks)
   assert r['seed']==1264000000000+2*10**9+(cell['lang']=='fi')*10**8+cell['book_index']*10**6+r['index']
   counts_checked+=1
  data[cell['lang'],cell['kind'],cell['book_index']]=rows
 placements=[];reject={};all_rationals=[]
 def validate(values,observed,p):
  freq=collections.Counter(values);n=sum(freq.values());above=sum(v for x,v in freq.items() if x>=observed)
  raw=Fraction(1+above,1+n);corr=min(Fraction(1),14*raw);ordered=sorted(values)
  lo=ordered[(n*25+999)//1000-1];hi=ordered[(n*975+999)//1000-1]
  assert p['n']==n and p['at_or_above']==above and p['central95']==[lo,hi]
  assert p['min']==ordered[0] and p['max']==ordered[-1]
  assert math.isclose(p['p_upper'],float(raw),rel_tol=0,abs_tol=1e-15)
  assert math.isclose(p['p_bonferroni14'],float(corr),rel_tol=0,abs_tol=1e-15)
  return corr
 for cell in record['cells']:
  rows=data[cell['lang'],cell['kind'],0]+data[cell['lang'],cell['kind'],1]
  corr=validate([r['counts']['S3'][2] for r in rows],13,cell['primary'])
  all_rationals.append(dict(lang=cell['lang'],kind=cell['kind'],corrected_fraction=str(corr),reject_language=corr<Fraction(1,100)))
  placements.append((cell['lang'],cell['kind'],corr))
  for book in cell['perbook']:
   bi=next(b['book_index'] for b in protocol['books'] if b['id']==book['book'])
   validate([r['counts']['S3'][2] for r in data[cell['lang'],cell['kind'],bi]],13,book)
  for k,p in cell['secondary_descriptive'].items():
   tag,gap=k.rsplit('_G',1);validate([r['counts'][tag][int(gap)-2] for r in rows],p['observed'],p)
 for kind in KINDS:reject[kind]=all(c<Fraction(1,100) for lang,k,c in placements if k==kind)
 assert reject==record['rejected_both_languages']
 smallest=next((s for s in (4,6,8,12,16) if not reject[f'W{s}']),None)
 assert smallest==record['smallest_tested_width_not_rejected']
 dump('VALIDATION',dict(all_passed=True,packets=counts_checked,unique_main_key_seeds=len(keyseeds),frozen_pins_unchanged=True,all_primary_secondary_and_perbook_quantiles_and_tails_exact=True,integer_decision_threshold='at most4 of8192 controls>=13 for each language',primary_exact_rationals=all_rationals,rejected_both_languages=reject,smallest_tested_width_not_rejected=smallest))
 clock('validation_checkpoint',packets=counts_checked,all_passed=True)
if __name__=='__main__':main()
