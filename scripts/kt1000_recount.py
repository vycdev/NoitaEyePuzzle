"""Separate input parser, card replay, seals and finite positional-tree oracles."""
from kt1000_common import *
from kt1000_models import encode
from fpm991_physical import encrypt as original27
from kt1000_menu import all_count,prefix
from kt1000_tree_recount import census as independent

def parse(p):
    v=Path(p).read_text().split();N,A,B,base=map(int,v[:4]);cap=float(v[4]);i=9;dom=[]
    for _ in range(4):
        n=int(v[i]);i+=1;dom.append(list(map(int,v[i:i+n])));i+=n
    q=list(map(int,v[i:i+83]));i+=83;ct=[];crib=[]
    for _ in range(B):
        n,c=map(int,v[i:i+2]);i+=2;ct.append(list(map(int,v[i:i+n])));i+=n;crib.append(list(map(int,v[i:i+c])));i+=c
    assert i==len(v)and N==83 and base==A and B==9
    return A,dom,ct,crib

def tiny_oracle():
    texts=['aab'+'m'*21+c+'r'*35 for c in 'def']
    texts+=['aacdde'+'r'*54,'aacddghhhi'+'r'*50,'aacddf'+'r'*54]
    texts+=['aacddghhhj'+'k'*10+c+'r'*39 for c in 'mno']
    for i,j,f in TREE:assert texts[i][:f]==texts[j][:f]and texts[i][f]!=texts[j][f]
    out=[]
    for copies in [1,2]:
        rows=[dict(line=9*k+i+1,runo=k+1,text=s)for k in range(copies)for i,s in enumerate(texts)]
        answers=[]
        def brute(chosen):
            b=len(chosen)
            if b==9:answers.append(chosen);return
            for r in rows:
                if all(r['text'][:f]==z['text'][:f]and r['text'][f]!=z['text'][f]for a,z in enumerate(chosen)for i,j,f in TREE if(i,j)==(a,b)):
                    brute(chosen+[r])
        brute([])
        def tier(rs):
            if len({r['runo']for r in rs})>1:return 'C'
            return'A'if [r['line']for r in rs]==sorted(r['line']for r in rs)else'B'
        ordered=sorted(answers,key=lambda rs:(tier(rs),[r['line']for r in rs]));counts=collections.Counter(tier(rs)for rs in answers)
        assert len(answers)==all_count(rows)==independent(rows)['total']==72*copies**9
        exact=[];seen=set()
        for rs in ordered:
            strings=tuple(r['text'][:n]for r,n in zip(rs,SHAPES['A4']))
            if strings in seen:continue
            seen.add(strings);exact.append([r['line']for r in rs])
        actual,stats,_=prefix(rows,1000)
        assert [e['lines']for e in actual]==exact[:1000]
        assert all(stats[t]==counts[t]for t in ['A','B','C'])
        out.append(dict(copies=copies,total=len(answers),tiers=dict(counts),distinct_cribs=len(exact),canonical_prefix_equal=True))
    return out

def main():
    clock('stage5_recount_before');calls=[json.loads(s)for s in(G/'calls1000.jsonl').read_text().splitlines()]
    assert len({s['name']for s in calls})==len(calls)==2000
    witnesses=characters=caps=0;blocks=0
    for row in calls+[dict(name='replay30'),dict(name='replay27')]:
        name=row['name'];ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl')
        if 'input_sha256'in row:assert sha(ip)==row['input_sha256']and sha(op)==row['output_sha256']
        A,domains,ct,crib=parse(ip);validate_framing(ct)
        rs=[json.loads(s)for s in op.read_text().splitlines()];summary=rs[-1];hh=rs[:-1]
        assert summary['summary']and summary['hits']==len(hh);caps+=not summary['exhaustive']
        if summary['exhaustive']:assert summary['words']==math.prod(map(len,domains))
        for h in hh:
            assert all(w in d for w,d in zip(h['w'],domains))and sorted(h['q'])==list(range(83))
            assert list(map(len,h['text']))==L and all(0<=a<A for b in h['text']for a in b)
            assert all(b[:len(c)]==c for b,c in zip(h['text'],crib))
            assert encode('M61_A4',h['w'],h['q'],h['text'],A)==ct
            if A==27:assert original27('M61_A4',h['w'],h['q'],h['text'])==ct
            witnesses+=1;characters+=sum(map(len,h['text']))
    power=read(R/'POWER1000.json');assert power['total_calls']==len(calls)and power['witnesses']==2
    stored=read(G/'POWER_CALLS1000.json');seal=read(R/'POWER_OUTPUT_SEAL1000.json')
    assert sha(G/'POWER_CALLS1000.json')==seal['inventory_sha256']
    assert digest({s['name']:s['output_sha256']for s in stored})==seal['outputs_digest']
    for r in read(R/'POWER_INPUT_SEAL1000.json')['plants']:
        ip=ROOT/r['input'];ap=G/'answers'/ip.name
        assert sha(ip)==r['input_sha256']and sha(ap)==r['answer_sha256']
        ct=read(ip)['ciphertext'];ans=read(ap);pt=ans['text']
        for bs,ss in GROUPS:
            for j,b in enumerate(bs):
                for k,c in enumerate(bs[j+1:],j+1):
                    assert pt[b][ss[j]:ss[j]+34]==pt[c][ss[k]:ss[k]+34]
                    assert pattern(ct[b][ss[j]:ss[j]+34])==pattern(ct[c][ss[k]:ss[k]+34]);blocks+=1
        assert original27('M61_A4',ans['w'],ans['q'],pt)==ct
    assert blocks==36
    for p,x in read(R/'PINS1000.json')['files'].items():assert sha(ROOT/p)==x['sha256']
    for p,h in read(R/'FREEZE1000.json')['task_files'].items():assert sha(ROOT/p)==h
    assert not list((G/'inputs').glob('EYE*'))and not list((G/'inputs').glob('GATE*'))
    tests=tiny_oracle()
    write(R/'RECOUNT1000.json',dict(passed=True,calls=2002,power_calls=2000,replay_calls=2,witnesses=witnesses,witness_characters=characters,physical_reencryptions=witnesses,planted_cipher_copy_pairs_checked=blocks,caps=caps,fresh_owner_gate_calls=0,eye_parent_calls=0,eye_null_calls=0,eye_packet_read_or_hash=False,input_output_seals_pass=True,historical_pins_pass=True,frozen_task_files_pass=True,tiny_exhaustive=tests,scope='No raw/truth/private inputs. Independent deck-pull encode and original991physicalcard replay; separate input parser; all returned fulltext witnesses.'))
    clock('stage5_recount_checkpoint',calls=2002,witnesses=witnesses,characters=characters,caps=caps)
if __name__=='__main__':main()
