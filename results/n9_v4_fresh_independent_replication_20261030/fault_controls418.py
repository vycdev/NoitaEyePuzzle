"""Exercise controller fault paths and frozen pooling/stopping mechanisms."""
import copy
import json
import sys
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'source'))
from common import save,history,canon,digest
import solver349
from pool349 import pool
from pipeline418 import null,verify_result,canonical,replay_certificate,run,packet_path,output_path,read,text_report
from physical418 import legal,encode,decode,align
from finalizer418 import PLANTS,NULLS,finalize,seal

def reject(fn):
    try:fn()
    except (ValueError,KeyError,TypeError,AssertionError):return
    raise AssertionError('fault was not rejected')

def test_stopping():
    original_search,original_pool=solver349.search,solver349.pool
    try:
        for threshold in (2,3,4,None):
            count=[0]
            def search(packet,stem,cap,seed):
                count[0]+=1
                result={'stats':{'draws':1,'full_decode_hits':0,'best_decoded_prefix':0},'classes':[]}
                save(f'generated/solver/{stem}.output.json',result)
                return result
            def fakepool(results,a,radius):
                win=1.0 if threshold is not None and len(results)>=threshold else 0.0
                return [],None,{'bootstrap_win_probability':win,'stable':bool(win)}
            solver349.search=search;solver349.pool=fakepool
            solver349.solve({'tag':418000300,'params':{'a':3,'n':9,'lengths':[1]*9},'ciphertext':[]},f'faultstop{threshold}',1,418000301)
            assert count[0]==(threshold or 4)
    finally:
        solver349.search=original_search;solver349.pool=original_pool

def main():
    test_stopping()
    def row(t,m,source='1'):
        return {'plaintext':t,'source':source,'importance_conditional_class_mass':m,'hits':1}
    def rep(draws,rows):return {'stats':{'draws':draws},'classes':rows}
    a=(0,0,1,1);b=(0,1,0,1)
    rows,selected,stable=pool([rep(1,[row(a,'1/2'),row(b,'1/2')]),rep(3,[row(a,'1/6'),row(b,'1/2')])],2,0)
    assert selected==b and {tuple(x['plaintext']):x['class_mass'] for x in rows}=={a:'1/4',b:'1/2'}
    _,selected,_=pool([rep(1,[row(a,'1'),row(b,'1')]),rep(1,[row(a,'1'),row(b,'1')])],2,0)
    assert selected==min(a,b)
    _,selected,stability=pool([rep(1,[row(a,'1')]),rep(1,[row(b,'1')])],2,0)
    assert selected==a and not stability['stable'] and stability['bootstrap_win_probability']==.75
    _,selected,stability=pool([rep(1,[row(a,'1')]),rep(1,[row(a,'1')])],2,0)
    assert selected==a and stability['stable'] and stability['bootstrap_win_probability']==1.
    _,selected,stability=pool([rep(1,[row(a,'1','0')]),rep(1,[row(a,'1','0')])],2,0)
    assert selected is None and not stability['stable']
    p,ct,answer=history().make_case(9,4,418000400);k=answer['key'];truth=answer['plaintext'];packet={'tag':418000400,'params':p,'ciphertext':ct}
    assert legal(k) and encode(k,truth)==ct and decode(k,ct)==truth
    p2,ct2,answer2=history().make_case(9,4,418000400)
    assert (p,ct,answer)==(p2,ct2,answer2)
    _,_,other=history().make_case(9,4,418000403)
    assert legal(other['key']) and encode(other['key'],truth)!=ct
    wrong=copy.deepcopy(k);wrong['pairs'][0][0]=[0,0];assert not legal(wrong) and encode(wrong,truth) is None
    corrupt=copy.deepcopy(ct);corrupt[0][0]=(corrupt[0][0]+1)%9;assert encode(k,truth)!=corrupt
    bad=copy.deepcopy(truth);bad[0][0]=(bad[0][0]+1)%3;assert encode(k,bad)!=ct
    shuffled=[[((v+1)%3) for v in row] for row in truth];assert align(truth,shuffled,3)[0]==0
    nul=null(packet,418000401);assert all(x[:7]==y[:7] and len(x)==len(y) for x,y in zip(nul['ciphertext'],ct))
    assert all(x!=y for row in nul['ciphertext'] for x,y in zip(row[7:],row[6:]))
    # A real positive-source witness is enough to accept a purported null.
    from source_probability import probability
    names={};order=[]
    for x in (x for body in truth for x in body):
        if x not in names:names[x]=len(names);order.append(x)
    order += sorted(set(range(3))-set(order))
    named=[[names[x] for x in body] for body in truth]
    key={**k,**{f:[k[f][j] for j in order] for f in ('read','actions','pairs')}}
    flat=canon(x for body in named for x in body)
    source=probability(p,named);assert source>0
    one={'plaintext':flat,'source':str(source),'importance_conditional_class_mass':'1','hits':1}
    reps=[rep(10,[one]),rep(10,[one])];stems=['faultpositive0','faultpositive1']
    for stem,r in zip(stems,reps):save(output_path(stem),r)
    pooled,chosen,stability=pool(reps,3,476//50);assert chosen==flat
    result={'accepted':True,'selected_text':named,'selected_key':key,'classes':pooled,'stability':stability,'replicate_stems':stems}
    assert verify_result(packet,result)
    badresult=copy.deepcopy(result);badresult['selected_key']['pairs'][0][0]=[0,0]
    reject(lambda:verify_result(packet,badresult))
    distance,perm=align(truth,named,3);aligned=[[perm[x] for x in row] for row in named];indices=[perm.index(j) for j in range(3)]
    alignedkey={**key,**{f:[key[f][j] for j in indices] for f in ('read','actions','pairs')}}
    residual=[[b,i] for b,(x,y) in enumerate(zip(truth,aligned)) for i,(u,v) in enumerate(zip(x,y)) if u!=v]
    cert={'tag':packet['tag'],'ciphertext':ct,'planted':answer,'returned':{'key':alignedkey,'plaintext':aligned},'residual':residual,'global_permutation':perm}
    assert replay_certificate(cert,packet,answer,result)
    broken=copy.deepcopy(cert);broken['residual']=[[0,0]];reject(lambda:replay_certificate(broken,packet,answer,result))
    broken=copy.deepcopy(cert);broken['global_permutation']=[0,0,1];reject(lambda:replay_certificate(broken,packet,answer,result))
    save(packet_path(418000400),packet)
    assert run(418000400,418000402,'faulttimeout',seconds=.1)=='TIMEOUT'
    assert read(output_path('faulttimeout'),'test_timeout')['return_status']=='WHOLE_CASE_TIMEOUT'
    plants=[dict(tag=t,status='COMPLETE',distance=9,length=476,certified=True,classification=None) for t in PLANTS]
    nulls=[dict(tag=t,status='COMPLETE',accepted=False) for t in NULLS]
    science=finalize(plants,nulls); h=seal(science)
    serialized=R/'generated/reconstruction/rehearsal_science.json'
    serialized.parent.mkdir(parents=True,exist_ok=True)
    serialized.write_bytes(canonical(science))
    prose=text_report(science)
    (serialized.parent/'rehearsal_science.txt').write_text(prose)
    assert canonical(finalize(plants,nulls))==serialized.read_bytes() and text_report(finalize(plants,nulls))==prose
    altered=copy.deepcopy(science);altered['verdict']='DOES_NOT_REPLICATE';newhash=seal(altered)
    assert newhash!=h and canonical(finalize(plants,nulls))!=canonical(altered) and text_report(finalize(plants,nulls))!=text_report(altered)
    no=copy.deepcopy(nulls);no[0]['accepted']=True;assert finalize(plants,no)['verdict']=='DOES_NOT_REPLICATE'
    no[0]['status']='TIMEOUT';assert finalize(plants,no)['verdict']=='INCOMPLETE'
    reject(lambda:finalize(plants[:-1],nulls));reject(lambda:finalize(plants[:-1]+plants[:1],nulls))
    badp=copy.deepcopy(plants);badp[0]['distance']='9';reject(lambda:finalize(badp,nulls))
    save('FAULT_CONTROLS.json',{'status':'PASS','stop_counts':[2,3,4,4],'pool':'exact grouped Fraction, ties, zero source','physical':'supplied, corrupted ciphertext/text, illegal tape, global naming, residual mismatch','null':'shape, first 7, no doubles, legal positive witness accepted','finalizer':'8+4, accepted null, timeout, missing, duplicate, malformed and recomputed status','actual_whole_case_timeout':'PASS'})
if __name__=='__main__':main()
