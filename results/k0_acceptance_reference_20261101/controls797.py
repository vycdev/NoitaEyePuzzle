print('797_CONTROLS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common797 import *
import observer797 as O,kernel797 as K,pipeline797 as P,validator797 as V
from fractions import Fraction
from collections import defaultdict
def words_for(wf,wn,w,pairs):
    out=[]
    for x,y in pairs:
        cross=(x in wf)!=(y in wf);pool=(wn if cross else wf) if x in wf else (wf if cross else wn)
        ys=[z for z in pool if z!=x]
        out.extend([O.cuts(len(w))[w.index(x)],0 if cross else O.branch_cut(),O.cuts(len(ys))[ys.index(y)]])
    return out
def fixtures():
    normal=dict(S=list(range(5)),read=[0,1,2],WF=[0,1,2],WN=[3,4],W=[0,1,2,3,4])
    tape=[(0,3),(0,1)]+[(0,1)]*6
    fs=[]
    for name,updates,ps in [
      ('unequal_same_cross',{},tape),
      ('inverse_vs_forward',dict(read=[0,1]),tape),
      ('S_inverse',dict(S=[1,2,0,3,4],read=[0]),tape),
      ('immovable',dict(S=list(range(6)),read=[5]),tape),
      ('missing_escape',dict(read=list(range(5))),tape),
      ('rare_escape',{},tape),
      ('order_reversed',dict(WF=[2,1,0],WN=[4,3],W=[2,1,0,4,3]),tape),
      ('unrestricted_numeric',dict(WF=[2,1,0],WN=[4,3],W=list(range(5))),tape),
      ('two_site_even',dict(S=[0,1],read=[0],WF=[0],WN=[1],W=[0,1]),None),
      ('empty_pool',dict(S=[0,1],read=[0],WF=[0,1],WN=[],W=[0,1]),None),
      ('empty_universe',dict(S=[],read=[],WF=[],WN=[],W=[]),None),
      ('undefined_site',dict(WF=[0,1,None]),None)]:
        f=dict(normal,**updates);f['name']=name
        f['words']=words_for(f['WF'],f['WN'],f['W'],ps) if ps else [0]*24
        fs.append(f)
    return fs
def run(outdir):
    entry('controls');outdir=Path(outdir);outdir.mkdir(parents=True,exist_ok=True)
    assert sha(D/'observer797.py')==read(D/'OBSERVER_PIN.json')['observer_sha256']
    fs=fixtures();nodeout,err=node(D/'consumer797.cjs',stdin=canonical(fs));js=json.loads(nodeout)
    assert js['threshold']['h']==K.H==O.branch_cut()
    assert js['threshold']['before']==K.KTH-1 and js['threshold']['at']==K.KTH
    assert js['threshold']['cross_before'] and not js['threshold']['cross_at']
    rows=[];distcache={};physcount=0
    for f,j in zip(fs,js['rows']):
        n=len(f['S']);wf=f['WF'];wn=f['WN'];w=f['W']
        if not O.domain(n,wf,wn,w):
            assert j['domain']=='INVALID_DOMAIN'
            try:K.matrix(n,wf,wn,w)
            except (ValueError,TypeError):pass
            else:raise AssertionError('invalid pools admitted')
            rows.append(P.table(f['name'],None,'INVALID_DOMAIN',cap=2));continue
        pairs=O.extract(n,wf,wn,w,f['words']);cards,loc,hist=O.replay(n,pairs)
        assert j['pairs']==[list(p) for p in pairs] and j['T']==cards and j['loc']==loc
        assert j['accepted']==[O.accepted(f['S'],f['read'],a,pairs) for a in range(len(f['read']))]
        key=(n,tuple(wf),tuple(wn),tuple(w))
        if key not in distcache:distcache[key]=O.full_distribution(n,wf,wn,w)
        dist=distcache[key]
        probs=K.probabilities(n,wf,wn,w,f['read']);nums=[probs[f['S'].index(r)] for r in f['read']]
        physcount+=V.check_physical(f['S'],f['read'],dist,nums,K.DEN)
        rows.append(P.table(f['name'],nums,cap=2))
        physicalq=defaultdict(int)
        for x,y,m in O.physical_edges(n,wf,wn,w):physicalq[x,y]+=m
        q=K.pair_matrix(n,wf,wn,w)
        assert all(q[x][y]==physicalq[x,y] for x in range(n) for y in range(n))
        m=K.matrix(n,wf,wn,w)
        assert all(sum(row)==K.D and min(row)>=0 for row in m)
        if f['name']=='immovable':assert m[5][5]==K.D and nums==[0]
        if f['name']=='missing_escape':assert all(x==0 for x in nums)
        if f['name']=='rare_escape':assert 0<nums[0]<K.DEN//10
    # The two-site physical word has even parity despite an apparent escape.
    cards,loc,_=O.replay(2,[(0,1)]*8);assert cards==loc==[0,1]
    assert len(set(O.cuts(3)[i+1]-O.cuts(3)[i] for i in range(3)))==2
    # Actual consumer fixtures distinguish forward from inverse orientation.
    inv=js['rows'][1];assert inv['loc'][0] not in [0,1] and inv['T'][0] in [0,1]
    si=js['rows'][2];assert (si['loc'][2] not in [0])!=(si['loc'][1] not in [0])
    mutants=[]
    def rejects(name,fun):
        try:fun()
        except (AssertionError,ValueError,TypeError,KeyError):mutants.append(name);return
        raise AssertionError('MUTANT_SURVIVED:'+name)
    def equal(a,b):assert a==b
    rejects('S(r)_instead_of_inverse',lambda:equal(si['loc'][1] not in [0],si['accepted'][0]))
    rejects('forward_acceptance',lambda:equal(inv['T'][0] not in [0,1],inv['accepted'][0]))
    q=K.pair_matrix(5,[0,1,2],[3,4],list(range(5)))
    rejects('uniform_unordered_pairs',lambda:exec('assert len(set(q[x][y]+q[y][x] for x in range(5) for y in range(x+1,5)))==1',{'q':q}))
    rejects('omitted_branch_mass',lambda:exec('assert sum(q[x][y] for x in range(5) for y in range(5) if (x<3)==(y<3))==D',{'q':q,'D':K.D}))
    rejects('self_swap_padding',lambda:exec('assert O.replay(2,[(0,1)]*8)[1][0] == O.replay(2,[(0,1)])[1][0]',{'O':O}))
    rare=rows[5]['letters'][0]
    bad=json.loads(canonical(rows));bad[5]['letters'][0]['numerator']=str(K.DEN)
    rejects('existence_as_likelihood',lambda:V.validate_rows(bad,P.render(bad,{}),{},'REFERENCE_COMPLETE'))
    txt=P.render(rows,{})
    rejects('iid_cap_as_seeded_cap',lambda:P.parse_rendered(txt.replace('IID_UNIFORM32_REFERENCE_ONLY','ACTUAL_SEEDED_CAP')))
    rejects('omitted_diagonal',lambda:exec('assert sum(row)==D',{'row':[0]+K.matrix(5,[0,1,2],[3,4],list(range(5)))[0][1:],'D':K.D}))
    rejects('false_key_credit',lambda:P.render([dict(rows[0],actual_key_bits=1)],{}))
    rejects('rendered_number',lambda:V.validate_rows(rows,txt.replace(rare['p'][0],'1',1),{},'REFERENCE_COMPLETE'))
    states=[({'failed_control':True,'late_control':True},'FAILED_CONTROL'),({'late_control':True},'CONTROL_ORDER_MISSED'),({'input_missing':True},'INPUT_LIMITED'),({'incomplete':True},'INCOMPLETE'),({'weak':True},'INSTRUMENT_WEAK'),({'slow':True},'PILOT_TOO_SLOW'),({'native_not_measured':True},'REFERENCE_PARTIAL'),({},'REFERENCE_COMPLETE')]
    serialized=json.loads(canonical(rows));cellcount=0
    for state,label in states:
        assert P.finalizer(state)==label
        text=P.render(serialized,state);cellcount+=V.validate_rows(serialized,text,state,label)
        (outdir/(label+'.md')).write_text(text)
    write(outdir/'tables.json',serialized)
    result=dict(passed=True,fixtures=len(fs),physical_letter_checks=physcount,rendered_cells=cellcount,labels=[v for _,v in states],mutants_rejected=mutants,threshold=js['threshold'],branch_mass=f'{K.H}/{K.B}',table_sha256=sha(outdir/'tables.json'),all_controls_before_enumeration=True)
    write(outdir/'summary.json',result);checkpoint('controls_complete',fixtures=len(fs),mutants=len(mutants));return result
if __name__=='__main__':
    try:
        r=run(G/'controls');write(D/'CONTROLS.json',r);seal_controls()
    except BaseException as e:
        write(D/'FAILED_CONTROL.json',dict(stage='controls',error=repr(e)));raise
