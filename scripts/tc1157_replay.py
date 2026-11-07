"""Regenerate attempted tiny puzzle inputs and replay sealed keys; no new search."""
from tc1157_models import *
import argparse

def rotated_frame(pt,T,q,n,a):
    # Independent direct evaluation of B_t, without arrays or the pulled encoder.
    out=[];bank=banks(n,a);tapes=[canonical_tape(p) for p in T]
    for text in pt:
        state=list(range(n));row=[]
        for t,x in enumerate(text):
            row.append(q.index(state[(bank[x]+t)%n]))
            for u,v in tapes[x]:
                u=(u+t+1)%n;v=(v+t+1)%n
                state[u],state[v]=state[v],state[u]
        out.append(row)
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--destination',type=Path);args=ap.parse_args()
    if args.destination:
        dest=args.destination.resolve();assert dest.is_relative_to(G) and not dest.exists()
        dest.mkdir(parents=True)
    else:dest=None
    clock('stage5_replay_before');memory('stage5')
    controls=read(R/'CONTROLS1157.json');rows=[];keys=characters=0
    for row in controls['packets']:
        for k in ('input','output'):assert pin(ROOT/row[k]['path'])==row[k]
        i=row['case'];packet=read(ROOT/row['input']['path']);n=packet['n'];a=packet['a']
        key=uniform_key(1154000100+i,n,a);pt=[[0]*n,[1]+[0]*n,[0,1,1,0,1,0]*2]
        ct=encode(pt,pulls(key['T'],n),key['q'],n,a)
        assert ct==packet['ciphertext']==physical(pt,key['T'],key['q'],n,a)==rotated_frame(pt,key['T'],key['q'],n,a)
        result=read(ROOT/row['output']['path'])
        for k in result['keys']:
            assert legal(k['T'],n,a) and sorted(k['q'])==list(range(n))
            assert ct==physical(k['plaintext'],k['T'],k['q'],n,a)==encode(k['plaintext'],pulls(k['T'],n),k['q'],n,a)==rotated_frame(k['plaintext'],k['T'],k['q'],n,a)
            keys+=1;characters+=sum(map(len,k['plaintext']))
        if dest:write(dest/f'control{i}.json',packet)
        rows.append(dict(case=i,input_regenerated=True,source_characters=sum(map(len,pt)),sealed_witnesses=len(result['keys']),status=result['status']))
    old=read(R/'STAGE0_1157.json')['historical_pins']
    for p in old:assert pin(ROOT/p['path'])==p
    children=[json.loads(s) for s in (R/'CHILDREN1157.jsonl').read_text().splitlines()]
    assert all(c['reaped'] for c in children)
    receipt=dict(status='PASS',rows=rows,regenerated_inputs=len(rows),source_characters=sum(r['source_characters'] for r in rows),witness_keys=keys,reencrypted_witness_characters=characters,independent_methods=['pulled encoder','physical rotate/swap cards','rotation-free shifted endpoint evaluation'],historical_pins_preserved=len(old),children_reaped=len(children),decoder_searches=0,Eye_reads=0,Eye_solver_calls=0,private_fixture_access=0)
    write((dest/'REPLAY1157.json') if dest else R/'REPLAY1157.json',receipt)
    clock('stage5_replay_checkpoint',keys=keys,characters=characters)
    print(json.dumps(receipt),flush=True)

if __name__=='__main__':main()
