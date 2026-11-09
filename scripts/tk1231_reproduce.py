"""Recreate sealed synthetic pilot inputs; no solver or Eye/parent access."""
from tk1231_model import *
def main():
    clock('synthetic_input_replay',True);rows=[];dest=G/'reproduction';dest.mkdir(exist_ok=True)
    for r in read(R/'PILOT1231.json')['rows']:
        ct,a,states=plant(r['language'],r['seed'],r['count'],r['pool']);tag=f"{r['pool']}_{r['language']}_{r['count']}_{r['i']}";ip=dest/(tag+'_input.json');ap=dest/(tag+'_answer.json');write(ip,dict(ciphertext=ct,obs=observations_replay(ct)));write(ap,a)
        for p,expected in [(ip,r['input']),(ap,r['answer'])]:
            actual=pin(p);assert actual['bytes']==expected['bytes'] and actual['sha256']==expected['sha256'],(tag,p)
        rows.append(dict(tag=tag,input_sha256=pin(ip)['sha256'],answer_sha256=pin(ap)['sha256']))
    dump('INPUT_REPLAY1231',dict(utc=utc(),status='PASS',packets=len(rows),hash_comparisons=2*len(rows),rows=rows,Eye_parent_bytes_read=0,solver_calls=0,gate_credit=0,method='Regenerate using the frozen source and seed recipe into a new owned destination; compare bytes/hash to the committed input and answer commitments without opening original answer files.'))
def observations_replay(ct):return [[(ct[w['i']][w['start']+t],ct[w['j']][w['other_start']+t]) for t in range(w['length'])] for w in W]
if __name__=='__main__':main()
