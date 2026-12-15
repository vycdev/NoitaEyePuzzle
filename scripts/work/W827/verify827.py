"""Check compact W827 receipts and rerun the independent proof of lower coverage."""
import hashlib
from common827 import load,OUT,W,time,TMP,ct
import minimum827 as reference
from minimum827 import Menu,candidates,independent
from longplans import menu

def audit():
    prior=W.load('sparse')['packets']
    first=load('first')['packets']
    direct=load('check_old')['packets']
    decisions=load('decision')
    front=load('front')
    assert set(prior)==set(first)==set(direct)==set(decisions)==set(front)
    for name,p in first.items():
        history={(m,f):z for m,f,k,*z in prior[name]['cells'] if k==5}
        initial={(z['m'],z['f']):z['old'] for z in p['cells']}
        assert initial==history and len(initial)==12
        done={(m,f):(code,splits,dead,best) for m,f,code,splits,dead,queries,best in direct[name]}
        opens={k for k,z in history.items() if z[0]==-1}
        assert set(done)==set(history)-opens
        for k,(code,splits,dead,best) in done.items():
            assert history[k][:4]==[0,splits,splits+1,0] and dead==splits+1
            assert best==history[k][6] and code==0
        assert {(z['m'],z['f']) for z in decisions[name]}==opens
        assert len(decisions[name])==len(opens)
        assert len(front[name])==12 and {(z['m'],z['f']) for z in front[name]}==set(initial)
        for z in decisions[name]:
            assert z['code'] in (0,-1)
            assert z['nodes']==z['splits']+1<=5000001
            if z['code']==-1:assert z['splits']==5000000 and name!='eye'
        for z in front[name]:
            assert z['code'] in (0,-1)
            if z['code']==-1:assert z['splits']==5000000 and name!='eye'
            if not z.get('old'):
                assert z['dead']==z['mark']+z['pair']
                if not z['code']:assert z['dead']==z['splits']+1
    assert len(decisions['eye'])==8
    for z in load('practice')['cases']:
        assert z['min_use']>=2 and z['short']['code']==z['full']['code']==1
    assert [z['pass_count'] for z in load('tiny')['exhaust']]==[6414,167688]
    assert len(load('six_controls')['practice'])==48
    for name in ['six_eye','six_comparisons']:
        if not (OUT/(name+'.json')).exists():continue
        for packet,cells in load(name).items():
            for z in cells:
                if z['code']==-2:continue
                assert z['nodes']==z['splits']+1<=5000001
                if z['code']==0:assert z['conditional']==z['skipped']+z['splits']
    x=load('shortcheck')
    assert len(x['packets']['eye'])==12
    assert x['plan']==load('minimum')['plan']
    for name,cells in x['packets'].items():
        if cells[-1]['domains']['code']==1:
            assert cells[-1]['domains']['bank']<=37 and name!='eye'
        else:
            assert len(cells)==12 and all(z['repair']['code']==z['domains']['code']==0 for z in cells)

def verify_cover(which):
    start=time.process_time()
    fn=ct.CDLL(str(TMP/'dual.dylib')).cover
    fn.argtypes=reference.project.argtypes
    fn.restype=reference.project.restype
    reference.project=fn
    small=which=='minimum'
    record=load(which)
    raw=[w[1:(13 if small else 48)] for w in W.eyes()[0]]
    if small:
        plans=candidates(raw)
        assert plans==independent(raw)
        rows=[(i,m,f,new,splits) for i,m,f,ok,splits,_,_,_,_,new in record['trials'] if ok==1]
    else:
        plans=menu(raw,47)
        rows=record['witnesses']
    mm=Menu(raw,W.deals(),5,37,plans)
    assert hashlib.sha256(mm.seq).hexdigest()==record['sha']
    # The same assignments must independently establish coverage even
    # when the set of prefix vectors is traversed in reverse order.
    seen=0
    for i,m,f,new,splits in rows:
        result,mask=mm.trial(i,m,f)
        assert result[3]==1 and result[4]==splits
        assert bin(mask&~seen).count('1')==new
        seen|=mask
    assert bin(seen).count('1')==record['covered']
    first=((seen+1)&~seen).bit_length()-1
    assert first==record['first' if small else 'lower_index']
    assert seen & ((1<<first)-1) == (1<<first)-1
    return dict(first=first,plan=list(plans[first]),cost=sum(plans[first]),witnesses=len(rows),
                all_covered=bin(seen).count('1'),cpu=time.process_time()-start)
if __name__=='__main__':
    audit()
    print('Chronological proof, physical decisions and compact counts agree',flush=True)
    for stage in ('minimum','longmin'):
        if (OUT/(stage+'.json')).exists():
            print(stage,verify_cover(stage),flush=True)
