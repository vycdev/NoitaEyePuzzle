#!/usr/bin/env python3
"""Serialized task-owned fixtures through the actual exporter and finalizer."""
import collections,copy,itertools,json,random
from pathlib import Path
from pipeline_history import O,G,canon,digest,export,validate,measure,render,write_bundle,read_bundle,validate_bundle,physical

def varied_key(key,j):
    perm=list(range(7));a=list(itertools.permutations((0,1,2)))[j%6];b=list(itertools.permutations((4,5,6)))[(j//6)%6]
    for old,new in zip((0,1,2),a):perm[old]=new
    for old,new in zip((4,5,6),b):perm[old]=new
    deck=[None]*7
    for pos,label in enumerate(key['deck']):deck[perm[pos]]=(label+j%7)%7
    actions=[]
    for action in key['actions']:
      u=[None]*7
      for pos,old in enumerate(action):u[perm[pos]]=perm[old]
      actions.append(u)
    return {'deck':deck,'read':[perm[p] for p in key['read']],'actions':actions}

def direct_class_shift(p,x):
    counts=collections.Counter()
    for i in range(9):
      for j in range(i+1,9):
        n=min(len(p['pt'][i]),len(p['pt'][j]));S=x['S']
        d={a:next((t for t in range(n) if S[a][i][t]!=S[a][j][t]),n) for a in ('K0','LF4')}
        assert d['K0']==d['LF4']
        if not 0<d['K0']<n:continue
        for t in range(d['K0']+1,min(n,d['K0']+33)):
          diff=int(S['K0'][i][t]==S['K0'][j][t])-int(S['LF4'][i][t]==S['LF4'][j][t])
          u,v=p['provenance'][i][t],p['provenance'][j][t]
          c='background' if u is None and v is None else 'one_copied' if (u is None)!=(v is None) else 'copied_aligned' if u==v else 'copied_misaligned'
          counts[c]+=diff
    return {k:v for k,v in counts.items() if v}

def packet(trial,key,words,self_control=False):
    pt=[w[:] for w in words];pro=[[None]*len(w) for w in pt];be=[[False]*len(w) for w in pt];over=[[False]*len(w) for w in pt];writes=[]
    for i,w in enumerate(pt):
      for t,v in enumerate(w):writes.append({'kind':'base','body':i,'at':t,'value':v,'source':100+t})
    # All writes retain letters, including overlapping motif and BE3 writes.
    for i,w in enumerate(pt):
      for t in range(3,len(w)):
        if (t+i)%4!=0:
          source=300+t if i%3==0 else 400+t if i%3==1 else 500+t
          writes.append({'kind':'motif','body':i,'at':t,'value':w[t],'phrase':0,'source':source});pro[i][t]=[0,source]
        if (t+i)%11==0:
          writes.append({'kind':'motif','body':i,'at':t,'value':w[t],'phrase':1,'source':700+t});pro[i][t]=[1,700+t]
          writes.append({'kind':'BE3','body':i,'at':t,'value':w[t],'source':900+t});over[i][t]=True;pro[i][t]=None;be[i][t]=True
    p={'trial':trial,'language':'en' if trial%2==0 else 'fi','book':{'id':'seven-site','language':'synthetic'},'pt':pt,'key':key,'provenance':pro,'be3':be,'overwritten':over,'writes':writes}
    if self_control:p['arm_modes']={'K0':'K0','LF4':'K0'}
    return p

def main():
    examples=json.loads((G/'toy_controls.json').read_text())['examples'];items=[];own=[]
    for j in range(64):
      ex=examples['loss' if j%2==0 else 'gain'];key=varied_key(ex['key'],j);words=[ex['words'][(i+j)%2][:] for i in range(9)]
      p=packet(336000000+j,key,words);x=export(p);m=measure(x);gap=m['arms']['K0']['S2']-m['arms']['LF4']['S2']
      assert gap==20*ex['gap'],(j,gap,ex['gap'])
      assert {k:v for k,v in m['signed_class'].items() if v}==direct_class_shift(p,x)
      items.append((p,x));p0=packet(336000100+j,key,words,True);x0=export(p0);m0=measure(x0)
      assert m0['arms']['K0']['S2']==m0['arms']['LF4']['S2'] and m0['transition'].get('K0_only',0)==m0['transition'].get('LF4_only',0)==0
      own.append((p0,x0))
    f=G/'fixtures.jsonl';write_bundle(f,items);ms=validate_bundle(f,[336000000+j for j in range(64)])
    (G/'fixture_report.md').write_text(render(ms));assert (G/'fixture_report.md').read_text()==render([measure(x) for p,x in read_bundle(f)])
    clean=G/'fixture_clean';clean.mkdir();regenerated=[]
    for j in range(64):
      ex=examples['loss' if j%2==0 else 'gain'];key=varied_key(ex['key'],j)
      p=packet(336000000+j,key,[ex['words'][(i+j)%2][:] for i in range(9)]);regenerated.append((p,export(p)))
    write_bundle(clean/'fixtures.jsonl',regenerated)
    assert (clean/'fixtures.jsonl').read_bytes()==f.read_bytes()
    clean_ms=validate_bundle(clean/'fixtures.jsonl',[336000000+j for j in range(64)])
    (clean/'fixture_report.md').write_text(render(clean_ms));assert (clean/'fixture_report.md').read_bytes()==(G/'fixture_report.md').read_bytes()
    f0=G/'self_controls.jsonl';write_bundle(f0,own);validate_bundle(f0,[336000100+j for j in range(64)])
    # Mixed multi-digit numeric histogram keys in the real serialized exporter.
    key={'deck':list(range(7)),'read':[0,1,2],'actions':[list(range(7)) for _ in range(3)]}
    a=[i%2 for i in range(50)];b=a[:]
    for t in (2,5,19,37):b[t]=2
    p=packet(336000200,key,[a,b]+[a[:] for _ in range(7)],True);x=export(p)
    assert all(str(k) in x['run_hist']['K0'] for k in (2,13,17)),x['run_hist']
    mixed=G/'mixed_hist.jsonl';write_bundle(mixed,[(p,x)]);validate_bundle(mixed,[p['trial']])
    # The decks are equal but previous outputs differ: historical R2 is R3 under the complete-state rule.
    rr=[r for r in x['rows'] if r['i']==0 and r['j']==1 and r['tick']==3][0]['arms']['K0']
    assert rr['return'] and rr['relation']=='R3' and not rr['historical_R2'] and not rr['previous_equal']
    assert any(r['arms']['K0']['relation']=='R2' for r in x['rows'])
    from pipeline_history import relation
    left={'deck':list(range(7)),'hist':[3]*12,'prev':4,'raw':0,'effective':0,'guard':False,'selected_guard':False}
    right={**left,'prev':5}
    z=relation(left,right,True);assert z['relation']=='R3' and z['historical_R2']
    pairrows=[r for r in x['rows'] if r['i']==0 and r['j']==1]
    assert {1,8,32}.issubset({r['arms']['K0']['lag'] for r in pairrows})
    assert all(r['arms']['K0']['lag'] is None or r['arms']['K0']['lag']<=32 for r in pairrows)
    _,s1=physical(key,a,'LF4');_,s2=physical(key,b,'LF4')
    assert s1[3]['deck']==s2[3]['deck'] and s1[3]['hist']!=s2[3]['hist'] and s1[3]['prev']!=s2[3]['prev']
    c=a[:];c[0]=2;boundary=packet(336000201,key,[a,c]+[a[:] for _ in range(7)],True);xb=export(boundary)
    assert next(q for q in xb['pairs'] if q['i']==0 and q['j']==1)['divergence']['K0']==0
    assert not any(q['i']==0 and q['j']==1 for q in xb['rows'])
    assert next(q for q in xb['pairs'] if q['i']==0 and q['j']==2)['divergence']['K0']==len(a)
    bf=G/'boundary.jsonl';write_bundle(bf,[(boundary,xb)]);validate_bundle(bf,[boundary['trial']])
    # Semantic changes remain invalid even when the outer hash is recomputed.
    for name,mutate in [
        ('missing',lambda q:q['export']['rows'].pop()),
        ('duplicate',lambda q:q['export']['rows'].append(copy.deepcopy(q['export']['rows'][0]))),
        ('coordinate',lambda q:q['export']['rows'][0]['coords'].__setitem__(0,[999,999])),
        ('reader',lambda q:q['export']['rows'][0]['arms']['K0'].__setitem__('effective',[99,99]))]:
      bad=copy.deepcopy({'source':items[0][0],'export':items[0][1]});mutate(bad);path=G/('bad_'+name+'.jsonl')
      path.write_text(canon({'payload':bad,'sha256':digest(bad)})+'\n')
      try:validate_bundle(path,[bad['source']['trial']])
      except (AssertionError,ValueError,IndexError,KeyError):pass
      else:raise AssertionError('failed to reject '+name)
    classes={r['class'] for p,x in items for r in x['rows']};assert len(classes)==4,classes
    guards=sum(sum(z['guard_bank']) for p,x in items for r in x['rows'] for z in r['arms'].values())
    selected=sum(sum(z['guard_selected']) for p,x in items for r in x['rows'] for z in r['arms'].values())
    result={'groups':64,'loss_groups':32,'gain_groups':32,'known_abs_shift':60,'self_controls':64,'classes':sorted(classes),'guard_bank_endpoints':guards,'selected_guard_endpoints':selected,'mixed_histogram':x['run_hist']['K0'],'semantic_rejections':['missing','duplicate','coordinate','reader'],'serialized_export_validate_render':True,'R2_R3_different_reader':True,'equal_deck_unequal_history_and_previous':True,'no_positive_prefix_divergence':True,'clipped_lags_1_8_32':True,'fixture_model':'arbitrary seven-site permutations and identity-action control, not TC8 prior'}
    (O/'REHEARSAL_HISTORY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
