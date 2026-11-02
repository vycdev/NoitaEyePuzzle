from common886 import *
from sampler886 import build,audit
from pipeline886 import price
def run():
 checkpoint('price_before');out={}
 for route in ['W','K']:
  out[route]={}
  for A in [22,23]:
   proposed=[0]*A
   for i in range(128):
    k=build(A,route,('price',i));audit(k);proposed=[x+y for x,y in zip(proposed,k['core_attempts'])]
   out[route][str(A)]=price(proposed,[128]*A)
 write(D/'PRICES.json',out);checkpoint('price_complete',totals={r:{a:q['total_bits']for a,q in z.items()}for r,z in out.items()})
if __name__=='__main__':run()
