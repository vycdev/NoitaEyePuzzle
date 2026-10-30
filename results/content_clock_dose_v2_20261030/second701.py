"""Independent inverse-label physical codec, with arbitrary initial pending sum."""
def codec(k,seq,decode=False,start=None):
 n=k['n'];s=start or dict(q=k['q0'],h=k['h0'],z=k['z0']);pos=[0]*n
 for site,face in enumerate(k['deck']):pos[face]=(site-s['q'])%n
 previous=s['h'];pending=s['z'];out=[]
 for v in seq:
  a=(pos[v]-previous)%n if decode else v
  assert 0<=a<k['A']
  out.append(a if decode else pos.index((previous+a)%n))
  pending=(pending+a)%k['m'];closed=(a>=previous if k['direction']=='UP' else a<=previous)
  advance=k['c']+(pending if closed else 0)
  pos=[(site-advance)%n for site in pos];previous=a
  if closed:pending=0
 return out

def verify(p):
 if p['key'].get('kind')!='CONTENT_BATCH':
  from second599 import verify as old
  return old(p)
 for a,b in zip(p['pt'],p['S']):
  assert codec(p['key'],a)==b,(p['id'],p['trial'],'encode')
  assert codec(p['key'],b,True)==a,(p['id'],p['trial'],'decode')
 return sum(map(len,p['pt']))
