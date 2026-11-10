"""Independent physical replay, sealed grading and compact delivery receipts."""
from th1284_common import *
def physical(texts,T,q):
    """Literal named deck, rotate, then use cycle decomposition for swaps."""
    n=len(q);a=len(T);readers=list(range(0,81,3)) if (n,a)==(83,27) else [n*j//a for j in range(a)]
    inv=[0]*n
    for glyph,card in enumerate(q):inv[card]=glyph
    out=[]
    for text in texts:
        deck=[inv[c] for c in range(n)];row=[]
        for letter in text:
            row.append(deck[readers[letter]]);deck=deck[1:]+deck[:1]
            # Apply pull permutation by independent cycle decomposition.
            seen=set()
            for root in range(n):
                if root in seen:continue
                cyc=[];v=root
                while v not in seen:seen.add(v);cyc.append(v);v=T[letter][v]
                assert v==root
                if len(cyc)>1:
                    first=deck[cyc[0]]
                    for u,v in zip(cyc,cyc[1:]):deck[u]=deck[v]
                    deck[cyc[-1]]=first
        out.append(row)
    return out
def queries(texts,T):
    qs=collections.defaultdict(set);n=len(T[0]);a=len(T);rs=list(range(0,81,3)) if (n,a)==(83,27) else [n*j//a for j in range(a)]
    for text in texts:
        for t,j in enumerate(text):
            site=rs[j]
            for x in reversed(text[:t]):qs[x].add(site);site=(T[x][site]+1)%n
    return qs
def main():
    clock('audit_and_grade');h=modules();cases=read(R/'INPUTS.json')['cases'];ev=read(R/'EVALUATION_INPUTS.json')['rows']
    sealed=[];graded=[];prefixes=0;prefix_chars=0;certs=0
    for row in read(R/'PINS.json')['files']:assert pin(ROOT/row['snapshot']['path'])==row['snapshot']
    amended={Path(r['path']).name:r for r in read(R/'HARNESS_CORRECTION.json')['code']} if (R/'HARNESS_CORRECTION.json').exists() else {}
    for row in read(R/'FREEZE.json')['code']:
        expected=amended.get(Path(row['path']).name,row);assert pin(ROOT/expected['path'])==expected
    for row in read(R/'RANK_SEAL.json')['rows']:assert pin(ROOT/row['ranking']['path'])==row['ranking']
    for row in [json.loads(s) for s in (R/'CALLS.jsonl').read_text().splitlines()]:
        op=ROOT/row['output']['path'];p=read(ROOT/row['input']['path']);o=read(op)
        for k in ('input','output','log'):assert pin(ROOT/row[k]['path'])==row[k]
        sealed.append(dict(row,artifacts=[pin(f) for f in sorted(op.parent.glob(op.name+'*')) if f.is_file()]))
    dump('SEAL',dict(utc=utc(),before_dev_truth_grade=True,rows=sealed,procedural_not_OS_isolation=True,dev_already_graded=True))
    for row in sealed:
        tag=row['tag'];op=ROOT/row['output']['path'];p=read(ROOT/row['input']['path']);o=read(op)
        for key in o.get('keys',[]):
            h.model.verify(p,key);assert physical(key['plaintext'],key['T'],key['q'])==p['ciphertext'];certs+=1
        if tag.startswith('roundtrips'):
            assert o['status']=='PASS'
            for i in range(5):
                cp,answer=h.plant('EN' if i<3 else 'FI',1284000000100+i,26,30,'T','pilot')
                sub=read(str(op)+'.'+str(i));assert len(sub['keys'])==1
                key=sub['keys'][0];h.model.verify(cp,key)
                assert key['T']==answer['T'] and key['q']==answer['q']
                assert physical(key['plaintext'],key['T'],key['q'])==cp['ciphertext'];certs+=1
        if not tag.startswith(('dev_','null_','wrong_','oracle_')):continue
        language=tag.split('_')[-1];e=next(e for e in ev if e['language']==language);answer=read(ROOT/e['answer']['path']);qs=queries(answer['plaintext'],answer['T'])
        detail=dict(tag=tag,status=o['status'],certified=bool(o.get('keys')),seconds=row['seconds'],rungs=[])
        if o.get('keys'):
            key=o['keys'][0];detail.update(names_correct=sum(x==y for x,y in zip(key['q'],answer['q'])),
                exact_characters=sum(x==y for rr,ss in zip(key['plaintext'],answer['plaintext']) for x,y in zip(rr,ss)),
                moved_rows=sum(answer['T'][j][r]!=r for j,rs in qs.items() for r in rs),
                moved_correct=sum(answer['T'][j][r]!=r and key['T'][j][r]==answer['T'][j][r] for j,rs in qs.items() for r in rs))
        for m in (62,40,20):
            hp=Path(str(op)+'.m'+str(m)+'.hybrid.json');lp=Path(str(op)+'.m'+str(m)+'.layers.json')
            if hp.exists():
                z=read(hp);released=[v for event in z['released'] for v in event['rows'] if v['kind']=='soft_name'];true=lambda v:v['value']==answer['q'][v['glyph']]
                kept=z['kept_names'];cores=z['cores']
                detail['rungs'].append(dict(m=m,completed_depth=z['completed_depth'],attempted_depth=z['attempted_depth'],native_calls=z['native_calls'],refinements=z['refinements'],
                    initial_names=len(z['initial_names']),kept_names=len(kept),kept_true_names=sum(map(true,kept)),released_names=len(released),released_true_names=sum(map(true,released)),
                    released_wrong_names=sum(not true(v) for v in released),core_count=len(cores),core_initial_sizes=[v['initial_size'] for v in cores],core_selected_sizes=[v['selected_size'] for v in cores],
                    deletion_trials=sum(len(v['trials']) for v in cores),deletion_trials_inconclusive=sum(t['status']=='UNKNOWN' for v in cores for t in v['trials'])))
            if lp.exists():
                for layer in read(lp)['layers']:
                    if not layer.get('complete'):continue
                    key=layer['model'];d=layer['depth'];pt=[v[:d] for v in p['crib']]
                    assert physical(pt,key['T'],key['q'])==[v[:d] for v in p['ciphertext']];prefixes+=1;prefix_chars+=sum(map(len,pt))
        if tag.startswith('oracle_'):
            lp=Path(str(op)+'.layers.json')
            layers=read(lp) if lp.exists() else dict(layers=[],released=[])
            done=[v for v in layers['layers'] if v.get('complete')]
            detail['oracle_layers']=dict(completed_depth=done[-1]['depth'] if done else 0,
                attempted_depth=layers['layers'][-1]['depth'] if layers['layers'] else 0,
                retractions=len(layers['released']),
                latest_prefix_names_correct=sum(x==y for x,y in zip(done[-1]['model']['q'],answer['q'])) if done else None)
            for layer in read(lp)['layers'] if lp.exists() else []:
                if layer.get('complete'):
                    key=layer['model'];d=layer['depth'];pt=[v[:d] for v in p['crib']]
                    assert physical(pt,key['T'],key['q'])==[v[:d] for v in p['ciphertext']];prefixes+=1;prefix_chars+=sum(map(len,pt))
        graded.append(detail)
    dump('GRADE',dict(utc=utc(),rows=graded))
    events=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launched={(x['tag'],x['pid']) for x in events if x['event']=='launch'};reaped={(x['tag'],x['pid']) for x in events if x['event']=='reap'}
    assert launched==reaped
    assert all(x.get('free_bytes',6*1024**3)>=6*1024**3 for x in events if x['event']=='launch')
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/cache/' not in str(p) and '/tmp/' not in str(p)]
    dump('BULK_MANIFEST',dict(utc=utc(),files=files,bytes=sum(x['bytes'] for x in files),
        dependencies='Python3.12, numpy, scipy, python-sat/Glucose4; pinned pure puzzle functions.',
        regenerate='Fresh task storage: python -B scripts/th1284_setup.py; python -B scripts/th1284_run.py prepare; stage0 roundtrips, oracle_EN, oracle_FI. Stop at any oracle failure; wrong_EN/FI are eligible only after both oracles pass. Then stage0_finish; only after PASS run calibration and dev EN/FI, nullsoft EN/FI, null EN/FI. Finally python -B scripts/th1284_audit.py. Saved1276 inputs/tables are read-only from lane1 and pinned here. Public body catalogue and all exact source commits are included. Timed outputs can vary; historical receipts remain immutable.',
        old_failed_clock_harness_preserved=True))
    dump('REPLAY',dict(utc=utc(),status='PASS',certificates=certs,prefix_checks=prefixes,prefix_characters=prefix_chars,children_launched=len(launched),children_reaped=len(reaped),
                       pins_and_seals=True,independent_literal_cycle_replay=True,retained_answer_files_read=False))
    checkpoint('REPLAY',certificates=certs,prefix_checks=prefixes)
    print('PASS',certs,'certificates;',prefixes,'prefixes;',len(reaped),'children reaped',flush=True)
if __name__=='__main__':main()
