"""Exhaustive framing-prefix checks catch unfinished carry-body substitution."""
from sd1151_backtrack import *
from sd1151_reference import reference

def main():
 clock('prefix_controls_before');names=[r['id'] for r in read(R/'TAXONOMY1151.json')['secondary'] if r['id'].startswith('CK_')];rows=[];mutants=[]
 for name in names:
  for case in range(6):
   seed=1151095000+case;key=draw(name,seed);rng=random.Random(seed+5);lengths=[2+(case+b)%5 for b in range(9)];pt=[[rng.randrange(27) for _ in range(n)] for n in lengths];ct=reference(name,key,pt);calls=0
   for b,n in enumerate(lengths):
    for h in range(n+1):
     pp=[row[:] if i<b else row[:h] if i==b else row[:min(2,len(row))] for i,row in enumerate(pt)];got=partial_encode(name,key,pp,lengths)
     for i,row in enumerate(got):assert row==ct[i][:len(row)]
     calls+=1
   rows.append(dict(id=name,case=case,framed_lengths=lengths,prefix_cases=calls,exact=True))
   if name in ('CK_CT_LAST','CK_CT_TAIL4'):
    pp=[pt[0][:1],pt[1][:1]];bad=encode(name,key,pp);good=partial_encode(name,key,pp,lengths)
    assert good[1]==[]
    mutants.append(dict(id=name,case=case,old_unfinished_body_emitted_second_body=True,production_second_body_pending=True,old_second_body_value=bad[1][0],proof='The previous framed body has unknown trailing cells, so a last/tail primer is not yet determined. Emitting the next body from the current short prefix is an unsound branch prune.'))
 write(R/'PREFIX_CONTROLS1151.json',dict(status='PASS',packets=60,rows=rows,mutants=mutants,scope='Every possible first-unfinished-body prefix length in six reduced nine-body framings for all ten carry rules. The independent full encoder provides the exact oracle. This is a source-construction propagation repair, before any recovery seed or Eye import.'))
 clock('prefix_controls_complete',packets=60)
if __name__=='__main__':main()
