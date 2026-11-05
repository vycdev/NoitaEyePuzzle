"""Seed replay of new synthetic packets only; no solver or Eye fitting."""
from bf1080_campaign import *
def main():
 clock('seed_replay_before');rows=[];checks=0
 for ip in sorted(R.glob('*_INPUT1080_*.json')):
  for e in read(ip)['entries']:
   if e.get('adopted_ungraded1076'):continue
   answer=read(ROOT/e['answer']['path']);m=e['model'];a=e['a'];seed=e['seed'];rng=random.Random(seed+100000);k=sizes(m)[0];key=[rng.randrange(k),rng.randrange(k),rng.randrange(83)];naming=list(range(83));random.Random(seed+200000).shuffle(naming);orders=read(R/'SOURCE_ORDERS1080.json')['orders']if e['profile']=='ORDER_WEAVE3'else[dict(letters=list(range(a)))];oi=random.Random(seed+400000).randrange(len(orders));so=orders[oi]['letters'];assert answer['order_index']==oi and answer['source_order']==so;pt,rank,source,facts=builder(m,key,e['book'],seed,a,so);ct=[[naming[x]for x in row]for row in rank]
   assert dict(key=key,naming=naming,plaintext=pt,source=source,source_order=so,order_index=answer['order_index'])==answer
   assert read(ROOT/e['input']['path'])==dict(ciphertext=ct)and e['facts']==facts;child,cert=make_null(ct,seed+300000);assert read(ROOT/e['null']['path'])==dict(ciphertext=child)
   oldcert=read(ROOT/e['certificate']['path']);assert all(oldcert[k]==v for k,v in cert.items());checks+=3;rows.append(dict(profile=e['profile'],seed=seed,book=e['book'],plaintext_key_naming_source_null_equal=True,inputs=e['input'],answer=e['answer'],null=e['null']))
 write(R/'SEED_REPLAY1080.json',dict(status='PASS',plants=len(rows),plant_answer_null_checks=checks,rows=rows,adopted1076notregenerated=True,no_eye_search=True));clock('seed_replay_complete',plants=len(rows),checks=checks)
if __name__=='__main__':main()
