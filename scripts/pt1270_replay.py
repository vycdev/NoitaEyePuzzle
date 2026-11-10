"""Input-only TCPARTIAL replay; optional strict-hash public-body restoration.

Never imports historical task runtimes or reads historical answer files.
This file is outside the frozen fitting path and runs no puzzle solver.
"""
from pt1270_puzzle import *
import html, urllib.request

def restore():
    for b in read(R/'SOURCES.json')['books']:
        bp=ROOT/b['body']['path']
        if bp.exists() and pin(bp)==b['body']:continue
        raw=urllib.request.urlopen(urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (public prose practice-puzzle replay)'}),timeout=30).read()
        assert sha(raw)==b['raw']['sha256'],('PUBLIC_RAW_HASH_CHANGED',b['id'])
        rp=ROOT/b['raw']['path'];rp.write_bytes(raw);s=raw.decode('utf-8-sig')
        if b['id'].startswith('WS:'):
            ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)]
            ps=[v for v in ps if len(v)>160 and len(v.split())>25]
        else:
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s)
            ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()]) if len(v)>200 and len(v.split())>35]
        write(bp,ps);assert pin(bp)==b['body']

def main():
    clock('input_only_replay',True)
    if '--fetch-sources' in sys.argv:restore()
    from pt1270_campaign import verify_freeze,shuffle
    verify_freeze()
    rows=[];sealed=0;posterior_checks=0;certificates=0
    for sp in sorted(R.glob('SEAL_*.json')):
        for x in read(sp)['files']:
            assert pin(ROOT/x['path'])==x,('SEALED_OUTPUT_CHANGED',x['path'])
            sealed+=1
    # Use only exact owned input paths named in completed stage call receipts.
    for stage in ('PILOT','LADDER','COHORT'):
        path=R/(stage+'.json')
        if not path.exists():continue
        data=read(path);groups=data['rows'] if stage=='LADDER' else [data]
        for item in groups:
            for call in item['calls']:
                tag=call['tag'];old=read(ROOT/call['input']['path'])
                if tag.startswith('pilot_'):
                    lang=tag.split('_')[1];i=('EN','FI').index(lang);p,_=plant(lang,1270000001000+i,.75)
                    p=condition(p,tag.split('_')[-1],1270000001500+i)
                elif tag.startswith('ladder_'):
                    f=int(tag.split('_')[1])/100;ri=(.75,.5,.25).index(f)
                    lang='EN' if tag.endswith('shuffle') else tag.split('_')[2];i=('EN','FI').index(lang)
                    p,_=plant(lang,1270000002000+ri*10+i,f)
                    p=shuffle(p,1270000002900+ri) if tag.endswith('shuffle') else condition(p,tag.split('_')[-1],1270)
                else:
                    if tag=='cohort_shuffle':i=0;lang='EN'
                    elif tag=='cohort_wrong':i=2;lang='FI'
                    else:i=int(tag.split('_')[1]);lang=tag.split('_')[2]
                    p,_=plant(lang,1270000003000+i,data['fraction'])
                    p=shuffle(p,1270000003900) if tag=='cohort_shuffle' else condition(p,'wrong',1270000003901) if tag=='cohort_wrong' else condition(p,'true',1270)
                assert p==old,tag
                assert pin(ROOT/call['input']['path'])==call['input']
                out=read(ROOT/call['output']['path'])
                assert pin(ROOT/call['output']['path'])==call['output']
                for k in out.get('keys',[]):
                    model.verify(old,k);certificates+=1
                lp=G/'outputs'/(tag+'.json.letters.npz')
                if lp.exists():
                    import numpy as np
                    probs=np.load(lp)
                    for b in range(9):
                        Q=probs[str(b)];assert np.isfinite(Q).all() and np.min(Q)>=0
                        assert np.max(abs(Q.sum(axis=1)-1))<1e-10
                    for b,t,c,u,length in old.get('copies',[]):
                        assert np.array_equal(probs[str(b)][t:t+length],probs[str(c)][u:u+length])
                    for b,row in enumerate(old['crib']):
                        for t,v in enumerate(row):
                            if v is not None:assert probs[str(b)][t,v]==1
                    posterior_checks+=1
                rows.append(dict(tag=tag,identical=True))
    children=[json.loads(v) for v in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launched=[r['pid'] for r in children if r['event']=='launch'];reaped=[r['pid'] for r in children if r['event'] in ('reap','emergency_reap')]
    assert set(launched)==set(reaped),'UNREAPED_OWN_CHILD'
    active=set();maximum=0;duplicate_waits=0
    for row in children:
        if row['event']=='launch':active.add(row['pid'])
        elif row['pid'] in active:active.remove(row['pid'])
        else:duplicate_waits+=1
        maximum=max(maximum,len(active));assert len(active)<=2
    assert not active
    clocks=[json.loads(v) for v in (R/'CLOCK.jsonl').read_text().splitlines()]
    minimum_free=min(v['free_bytes'] for v in clocks if v['stage'].startswith('child_'))
    assert minimum_free>=6*1024**3
    continued=0
    if (R/'CONTROLLER_REPAIR.json').exists():
        continuation=read(R/'CONTROLLER_REPAIR.json')['continuation']
        assert read(ROOT/continuation['input']['path'])==read(G/'inputs/ladder_75_FI_none.json')
        for kind in ('input','output','log'):assert pin(ROOT/continuation[kind]['path'])==continuation[kind]
        continued=1
    dump('REPLAY',dict(utc=utc(),status='PASS',input_seed_replays=rows,children_launched=len(set(launched)),children_reaped=len(set(reaped)),duplicate_wait_audit_events=duplicate_waits,max_concurrent_solver_workers=maximum,min_free_bytes_before_solver=minimum_free,frozen_pins_unchanged=True,sealed_file_pins_verified=sealed,posterior_simplex_tie_clamp_checks=posterior_checks,legal_certificates_replayed=certificates,bounded_continuation_inputs_verified=continued,scope='No fitting or new solver call; regenerate input packets from exact public bodies and seeds, verify sealed artifacts and posterior constraints.'))
    print('REPLAY PASS',len(rows),'inputs;',len(set(reaped)),'children reaped',flush=True)
if __name__=='__main__':main()
