import random

def enc(deck,k,rs):
 d=deck[:];out=[]
 for r in rs:
  out.append(d[r]); c=d[r]; d.pop(r); d.insert(k,c)
 return out

def decode(deck,k,body):
 d=deck[:];rs=[]
 for c in body:
  r=d.index(c);rs.append(r);d.pop(r);d.insert(k,c)
 return rs

def main():
 rng=random.Random(1808);checks=0
 for n in range(3,8):
  for k in range(1,n-1):
   for z in range(10):
    deck=list(range(n));rng.shuffle(deck)
    rs=[rng.randrange(n) for _ in range(29)]
    body=enc(deck,k,rs)
    got=decode(deck,k,body)
    assert enc(deck,k,got)==body
    assert got==rs
    checks+=len(rs)
 print({'status':'PASS','literal_event_checks':checks,'N_range':[3,7],'scope':'constructed tiny round trips'})
if __name__=='__main__':main()
