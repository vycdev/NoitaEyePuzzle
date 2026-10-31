print('781_EXACT_TAIL_DISPLAY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common781 import *
import math,decimal

def run():
 clock('delivery_exact_tail_display_before',delivery=True)
 z=read(D/'MAIN_TABLES.json');out={};under=[]
 decimal.getcontext().prec=45
 for comparison,events in z['comparisons'].items():
  out[comparison]={}
  for event,v in events.items():
   n=v['wins']+v['losses'];den=1<<n;num=sum(math.comb(n,k) for k in range(v['wins'],n+1));reverse=sum(math.comb(n,k) for k in range(v['losses'],n+1))
   p=decimal.Decimal(num)/decimal.Decimal(den);r=decimal.Decimal(reverse)/decimal.Decimal(den)
   # Original float zero is arithmetic underflow, never an exact probability.
   if v['p']==0:assert p>0;under.append(dict(comparison=comparison,event=event,tail='forward',decimal=str(p)))
   if v['reverse_p']==0:assert r>0;under.append(dict(comparison=comparison,event=event,tail='reverse',decimal=str(r)))
   out[comparison][event]=dict(discordances=n,wins=v['wins'],losses=v['losses'],denominator_power_of_two=n,forward_numerator=str(num),reverse_numerator=str(reverse),forward_decimal=str(p),reverse_decimal=str(r),original_forward=v['p'],original_reverse=v['reverse_p'])
 save('EXACT_PAIRED_TAILS.json',dict(role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',values_unchanged=True,definition='One-sided exact fair-sign tail sum C(wins+losses,k)/2^(wins+losses); numerators are exact decimal integers.',underflow_rows=under,comparisons=out,gate_impact=False,reason='All verdict-relevant CMm5 tails are representable and unchanged. This supplements float-only RUN5 tail displays.'))
 note=ROOT/'notes/MARATHON42_20261031.md';s=note.read_text();needle='Language-specific paired tests are in'
 s=s.replace(needle,'The inherited float-only display underflows to0 on '+str(len(under))+' very small RUN5 tails. These are positive probabilities, not exact zeros. [Exact integer sign tails](../results/marathon42_20261031/EXACT_PAIRED_TAILS.json) supplies every forward/reverse numerator over its power-of-two denominator and decimal tail; all verdict-relevant CMm5 p values are unchanged. This late descriptive supplement changes no gate or point.\n\n'+needle)
 note.write_text(s)
 clock('delivery_exact_tail_display_after',delivery=True,underflow_rows=len(under));print(canon(dict(underflow=under)),flush=True)
if __name__=='__main__':run()
