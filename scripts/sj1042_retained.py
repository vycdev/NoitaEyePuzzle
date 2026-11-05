"""Read-only scoring of explicitly allowlisted synthetic decoder emissions."""
from sj1042_common import *
from sj1042_judge import Judge
from sj1042_fit import score
import numpy as np
L1=ROOT.with_name('NoitaEyePuzzle')
def guarded(p):
    p=Path(p);low=str(p).lower()
    assert not any(s in low for s in ['joint_long_964','jl964','longjob','long_job'])
    assert not any(s in p.name.lower() for s in ['eye','private'])
    return p
def checked(meta):
    p=guarded(meta['path'])
    if not p.is_file():return None
    assert sha(p)==meta['sha256'],('retained asset changed',str(p))
    return p
def cl_moves(n,A,w):
    readers=[3*x for x in range(A)];rest=sorted(set(range(n))-set(readers));result=[]
    for letter in range(A):
        setting=w[letter%4];dest=[None]*n
        for group in [readers,rest]:
            m=len(group)
            if not m:continue
            ordered=sorted(range(m),key=lambda r:((r+letter+3*setting)%5,(r+2*setting+letter//3)%m))
            for j,rank in enumerate(ordered):dest[group[ordered[(j+1+letter%3)%m]]]=(group[rank]-1)%n
        assert sorted(dest)==list(range(n));result.append(dest)
    return readers,result
def p1_moves(n,A,w):
    assert w[2:]==[0,0];x,k=w[:2];bank=[2*i for i in range(A)];rest=[i for i in range(n) if i not in bank]
    readers=[3*i for i in range(A)] if A==27 else [n*i//A for i in range(A)];h=[None]*n
    for t in range(A):h[readers[t]]=bank[(t+k)%A]
    remaining=[i for i in range(n) if i not in h]
    for site,val in zip([i for i in range(n) if h[i] is None],remaining):h[site]=val
    inv=[h.index(i) for i in range(n)];moves=[]
    for letter in range(A):
        b=(letter+k)%A;t=list(range(n))
        if b:
            for seq,shift in [(bank,b+x),(rest,3*b+x)]:
                for rank,site in enumerate(seq):t[site]=seq[(rank+shift)%len(seq)]
        pull=[inv[t[(h[site]+1)%n]] for site in range(n)]
        moves.append([pull.index(i) for i in range(n)])
    return readers,moves
def decode(ct,w,q,A,family):
    n=len(q);assert sorted(q)==list(range(n));assert len(w)==4 and all(0<=v<A for v in w)
    readers,moves=(cl_moves if family=='CL' else p1_moves)(n,A,w);pt=[]
    for body in ct:
        positions=q[:];text=[]
        for glyph in body:
            assert positions[glyph] in readers,'incomplete physical emission'
            letter=readers.index(positions[glyph]);text.append(letter);positions=[moves[letter][s] for s in positions]
        pt.append(text)
    replay=[]
    for body in pt:
        pos=q[:];out=[]
        for letter in body:out.append(pos.index(readers[letter]));pos=[moves[letter][s] for s in pos]
        replay.append(out)
    assert replay==ct
    return [''.join(ABC[A][v] for v in body) for body in pt]
def events(ct,depth):
    out=[]
    for pos in range(depth):
        groups={}
        for b,body in enumerate(ct):groups.setdefault(tuple(body[:pos+1]),[]).append(b)
        out.extend((pos,ids) for ids in groups.values())
    return out
def grow_input(p):
    t=iter(p.read_text().split());n,A,M=int(next(t)),int(next(t)),int(next(t));cap=float(next(t));width,depth,kind=[int(next(t)) for _ in range(3)];ct=[]
    for _ in range(M):
        length,known=int(next(t)),int(next(t));ct.append([int(next(t)) for _ in range(length)])
        crib=[int(next(t)) for _ in range(known)]
        assert not crib,'only empty-crib synthetic growth packets are supported'
    return A,M,events(ct,depth)
def freeze_protocol():
    write(R/'RETAINED_PROTOCOL1042.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
      full_emissions='All complete witness records in1031and1037synthetic owner gates and1019A27/A30gates. Zero-emission calls are counted separately; they supply no negative-text specificity evidence.',
      beam_emissions='All unique prefix-code states in every retained frontier in1025pilot null beams and1029armBnull beams, across all waves. LDS visit traces are not beam emissions and are excluded; no rerun or new decoder search.',
      framing='Keep original nine-body resets. Every growth event-code is expanded by ciphertext-prefix group schedule. All partial lengths are diagnostic transfer only.',
      authority='Frozen LOW_POWER arms are diagnostic only. No new fitting, heldout scoring, adoption, gate credit or Eye access.',
      code=pin(ROOT/'scripts/sj1042_retained.py')))
def main():
    clock('stage4_retained_begin');freeze_protocol();judges={A:Judge(A) for A in [27,30]};rows=[];calls=[];missing=[];assets=[];complete_texts=[]
    # CL gate emissions; metadata supplies labels without reopening evaluator answers.
    for step,dirname,gradefile,key in [(1031,'cl_ladder_1031_20261104','GATE1031.json','grades'),(1037,'cl_redteam_1037_20261104','GATE1037.json','rows')]:
        base=ROOT/'results'/dirname;meta=read(base/gradefile);assets.append(pin(base/gradefile))
        ins=read(base/('OWNER_GATE_INPUT_SEAL1031.json' if step==1031 else 'GATE_INPUT_SEAL1037.json'))
        inp={c['name']:c['packet'] for c in ins['calls']}
        for c in meta[key]:
            s=c['summary'];p=checked(s['output']);calls.append(dict(step=step,name=c['name'],kind=c['kind'],emissions=s.get('hits',s.get('keys',0))))
            if p is None:missing.append(s['output']);continue
            assets.append(pin(p));ws=[json.loads(l) for l in p.open() if l.strip()];ws=[w for w in ws if 'q' in w and ('w' in w or 'keyword' in w) and not w.get('summary') and w.get('type') not in ['summary','anneal_best']]
            if not ws:continue
            pp=checked(inp[c['name']]);assert pp is not None;packet=read(pp);assets.append(pin(pp));ct=packet.get('ct',packet.get('cipher'))
            for i,w in enumerate(ws):
                text=decode(ct,w.get('w',w.get('keyword')),w['q'],27,'CL')
                if 'text' in w:assert text==[''.join(ABC[27][v] for v in b) for b in w['text']]
                true=c.get('passed',c.get('grade',{}).get('owner_pass',False)) and c['kind']=='positive'
                z=judges[27].evaluate(text);row=dict(id=f'{step}:{c["name"]}:{i}',step=step,kind=c['kind'],expected_readable=bool(true),text_sha256=hashlib.sha256(json.dumps(text).encode()).hexdigest(),physical_replay=True,**z)
                rows.append(row);complete_texts.append(dict(id=row['id'],A=27,text=text))
    # P1 complete gate witnesses, never parent/Eye menus or packets.
    hroot=ROOT.with_name('NoitaEyePuzzle-lane3')/'results/hybrid_naming_1019_20261104'
    for A in [27,30]:
        meta=read(ROOT/f'results/hybrid_naming_1019_20261104/GATE_A{A}.json')
        seal=read(ROOT/f'results/hybrid_naming_1019_20261104/GATE_INPUT_SEAL_A{A}.json');jobs={f'gate_A{A}_p{r["plant"]}_{r["kind"]}':r for r in seal['jobs']}
        for c in meta['records']:
            if 'keys' not in c:continue
            calls.append(dict(step=1019,A=A,name=c['name'],kind=c['kind'],emissions=c['keys']))
            for name in c.get('stage_calls',[]):
                p=guarded(hroot/'generated/outputs'/f'{name}.jsonl')
                if not p.is_file():missing.append(dict(path=str(p),reason='historical retained output absent'));continue
                assets.append(pin(p));witness=[json.loads(l) for l in p.open() if l.strip()];witness=[w for w in witness if w.get('type')=='witness']
                if not witness:continue
                pp=guarded(jobs[c['name']]['path']);assert sha(pp)==jobs[c['name']]['sha256'];packet=read(pp);assets.append(pin(pp))
                for i,w in enumerate(witness):
                    text=decode(packet['ct'],w['keyword'],w['q'],A,'P1');z=judges[A].evaluate(text)
                    row=dict(id=f'1019:{name}:{i}',step=1019,kind=c['kind'],expected_readable=c['kind']=='plant' and c.get('pass_owner',False),text_sha256=hashlib.sha256(json.dumps(text).encode()).hexdigest(),physical_replay=True,**z)
                    rows.append(row);complete_texts.append(dict(id=row['id'],A=A,text=text))
    write(G/'retained_complete_texts.json',complete_texts)
    p=G/'retained_complete_scores.jsonl'
    with p.open('w') as f:
        for row in rows:f.write(json.dumps(row)+'\n')
    complete_pin=pin(p);growth=[];gp=G/'retained_beam_scores.jsonl'
    with gp.open('w') as stream:
        for step,rel,sealname,variant in [(1025,'marathon76_1025_20261104','PILOT_OUTPUT_SEAL1025.json','kind'),(1029,'grow2_1029_20261104','ARM_OUTPUT_SEAL1029.json','variant')]:
            sealpath=L1/'results'/rel/sealname;seal=read(sealpath);assets.append(pin(sealpath))
            for c in seal['records']:
                if c.get(variant)!='null' or step==1029 and c['arm']!='B':continue
                call=c['call'];op=checked(call['output']);ip=checked(call['input'])
                if op is None or ip is None:missing.extend([x for x in [call['output'],call['input']] if not Path(x['path']).is_file()]);continue
                assets.extend([pin(op),pin(ip)]);A,M,ev=grow_input(ip);judge=judges[A];rule=judge.freeze['rule'];seen=set();n=accepted=short=0;lengths=collections.Counter();best=None
                for line in op.open():
                    row=json.loads(line)
                    if row.get('type')!='frontier':continue
                    for cell in row['prefixes']:
                        code=cell[0]
                        if code in seen:continue
                        seen.add(code);text=[[] for _ in range(M)]
                        for ch,(pos,bodies) in zip(code,ev):
                            val=ord(ch)-97;assert 0<=val<A
                            for b in bodies:
                                assert len(text[b])==pos;text[b].append(ABC[A][val])
                        bodies=[''.join(b) for b in text];length=sum(map(len,bodies));closed=sum(len([w for w in s.split(' ')[1:-1] if w]) for s in bodies);N=min([110,300,1027],key=lambda x:abs(x-length));lengths[length]+=1
                        if closed<8:res=dict(score=None,decoder_salad_tail_rank=None,accepted=False);short+=1
                        else:res=score(dict(length=N,features=judge.model.features(bodies),closed_tokens=closed),rule)
                        ok=res['accepted'];accepted+=ok;n+=1
                        item=dict(id=f'{step}:{call["name"]}:{n}',A=A,length=length,reference_length=N,closed_tokens=closed,code_sha256=hashlib.sha256(code.encode()).hexdigest(),threshold=rule['thresholds'][str(N)],contrast_score=res['score'],decoder_salad_tail_rank=res['decoder_salad_tail_rank'],diagnostic_acceptance=ok,certification_eligible=False)
                        stream.write(json.dumps(item)+'\n')
                        if res['score'] is not None and (best is None or res['score']>best['contrast_score']):best=item
                growth.append(dict(step=step,name=call['name'],A=A,frontier_codes=n,diagnostic_accepted=accepted,below8closed_tokens=short,length_counts=dict(lengths),best=best))
                print('BEAM',step,call['name'],n,'diagnostic accepts',accepted,flush=True)
    grouped=[]
    for step,A in sorted({(r['step'],r['A']) for r in rows}):
        sub=[r for r in rows if r['step']==step and r['A']==A];grouped.append(dict(step=step,A=A,complete_emissions=len(sub),true_recoveries=sum(r['expected_readable'] for r in sub),diagnostic_accepted=sum(r['diagnostic_acceptance'] for r in sub),disagreements=[r['id'] for r in sub if r['diagnostic_acceptance']!=r['expected_readable']]))
    disagreements=[dict(id=r['id'],A=r['A'],expected_readable=r['expected_readable'],diagnostic_acceptance=r['diagnostic_acceptance'],contrast_score=r['contrast_score']) for r in rows if r['diagnostic_acceptance']!=r['expected_readable']]
    write(R/'RETAINED1042.json',dict(status='DIAGNOSTIC_ONLY_LOW_POWER',complete_groups=grouped,calls=calls,complete_scores=complete_pin,beam_groups=growth,beam_scores=pin(gp),
       disagreements=disagreements,missing=missing,assets=assets,adoption_eligible={'27':False,'30':False},
       interpretation='No complete negative text emitted in calls with0witnesses. Partial growth texts and nearest-length scores are descriptive, not validated readability decisions. All operational acceptance/null-clause values remain null. No heldout score or model tuning.',
       historical_sources_preserved=True))
    clock('stage4_complete',complete_texts=len(rows),beam_codes=sum(g['frontier_codes'] for g in growth),disagreements=len(disagreements))
if __name__=='__main__':main()
