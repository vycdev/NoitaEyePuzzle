import random

def enc(deck,k,ranks):
 d=deck[:];out=[]
 for r in ranks:
  c=d[r];out.append(c);d.pop(r);d.insert(k,c)
 return out

def dec(deck,k,body):
 d=deck[:];ranks=[]
 for c in body:
  r=d.index(c);ranks.append(r);d.pop(r);d.insert(k,c)
 return ranks

def main():
 g=random.Random(2026100821);configs=0;event_comparisons=0
 for n in range(3,8):
  for k in range(n):
   for _ in range(10):
    deck=list(range(n));g.shuffle(deck);ranks=[g.randrange(n) for __ in range(29)]
    body=enc(deck,k,ranks);got=dec(deck,k,body)
    assert got==ranks and enc(deck,k,got)==body
    configs+=1;event_comparisons+=len(body)
 print({'status':'PASS','order_configurations':configs,'literal_event_comparisons':event_comparisons,'unique_event_claim':False,'N_range':[3,7]})
if __name__=='__main__':main()
