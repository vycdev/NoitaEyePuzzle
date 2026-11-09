"""Synthetic-only seed/source/encoder replay; never reads Eye or parent input."""
from cf1232_root import *
def main():
    setup();clock('synthetic_replay');control=read(R/'ROOT_CONTROLS1232.json');classes=classes_for();done=[]
    byname={d['name']:d for d in selected()}
    for j,r in enumerate(control['rows']):
        if j%25==0:clock('synthetic_replay_batch');disk('synthetic_replay')
        p=ROOT/r['packet']['path'];assert pin(p)==r['packet'];x=read(p);d=byname[r['design']];idx=[z['name']for z in selected()].index(d['name']);pt,prov=source(r['language'],r['seed'],classes);checksum(d,pt);k,sig=draw(6123300000+idx*1000+r['i'],d)
        assert (pt,prov,k,sig)==(x['plaintext'],x['provenance'],x['key'],x['sigma'])
        assert encode(d,k,sig,pt)==replay(d,k,sig,pt)==x['ct']
        done.append(dict(design=d['name'],i=r['i'],packet=r['packet'],source_key_ciphertext_exact=True))
    dump('SYNTHETIC_REPLAY1232',dict(utc=utc(),status='PASS',plants=len(done),characters=1027*len(done),rows=done,Eye_parent_payload_reads=0,gate_credit=False))
    checkpoint('synthetic-only350plant seed and359450character independent replay')
if __name__=='__main__':main()
