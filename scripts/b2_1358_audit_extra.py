"""Independent input-side replay of shuffled control and sealed fresh outputs."""
from b2_1358_common import *
import numpy as np
projection.__globals__['np']=np
def main():
    priority();clock('extra_output_audit_before',True)
    specs=[('null',read(R/'SEALED_null_two.json'))]
    specs += [(p.stem.removeprefix('FRESH_SEALED_'),read(p)) for p in sorted(R.glob('FRESH_SEALED_*.json'))]
    records=[]
    for tag,seal in specs:
        packet=read(G/f'inputs/{tag}.json')
        for v in [seal['output'],*seal['components']]:
            path=ROOT/v['path'];assert pin(path)==v;out=read(path);assert legal(out['key'],29)
            pr=projection(packet,out['key'])
            assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
            assert pr['reader_hits']==out['reader_hits'] and pr['crib_hits']==out['crib_hits']
            c=certificate(packet,out['key'],out['plaintext'])
            if c:assert physical(out['plaintext'],out['key'],29)==packet['ciphertext'] and decrypt(packet['ciphertext'],out['key'],29)==out['plaintext']
            records.append(dict(tag=tag,output=v,projection_and_score_pass=True,hit_counts_pass=True,physical_certificate=c,answer_opened=False))
    dump('OUTPUT_AUDIT_EXTRA',dict(status='PASS',utc=utc(),outputs=records,source=pin(Path(__file__)),fresh_answers_opened=False))
    clock('extra_output_audit_after')
if __name__=='__main__':main()
