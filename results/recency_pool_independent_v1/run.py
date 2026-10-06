"""Independent recency-pool scalar census; the only actual input is the pinned first-eight snapshot."""
from __future__ import annotations
import hashlib, itertools, json, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve()
OUT=HERE.parent
BRIEF_REL='scratch/luna_breadth_brief_v3.md'
PROOF_REL='results/recency_selection_design_v1/attempt_02/PROOF.md'
INPUT_REL='scratch/luna_first_eight_input_v1.json'
INPUT_NAMES=['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS=[98,102,117,101,136,123,118,119]
LABELS=83
CAP_SECONDS=30.0

# This scalar implementation is deliberately independent of the prior pool-projection code.
def scalar_census(bodies):
    rows=[]; global_edges=set(); all_dup=[]; all_aba=[]; all_returns=[]
    for name, values in bodies:
        adj=[i for i in range(1,len(values)) if values[i]==values[i-1]]
        abas=[]
        for i in range(len(values)-2):
            a,b,c=values[i:i+3]
            if a==c and a!=b:
                abas.append({'left':i,'middle':i+1,'right':i+2,'A':a,'B':b})
                global_edges.add(tuple(sorted((a,b))))
        returns=[]
        by_label=[[] for _ in range(LABELS)]
        for i,x in enumerate(values): by_label[x].append(i)
        for label, positions in enumerate(by_label):
            for left,right in zip(positions,positions[1:]):
                returns.append({'label':label,'left':left,'right':right,'d':right-left-1})
        min_gap=min((r['d'] for r in returns),default=None)
        min_witnesses=[r for r in returns if r['d']==min_gap] if min_gap is not None else []
        row={'body':name,'length':len(values),'adjacent_duplicate_positions':adj,
             'adjacent_duplicate_count':len(adj),'ABA_witnesses':abas,'ABA_count':len(abas),
             'same_label_consecutive_returns':returns,'return_count':len(returns),
             'minimum_gap_d':min_gap,'all_minimum_gap_witnesses':min_witnesses}
        rows.append(row)
        all_dup.extend((name,i) for i in adj); all_aba.extend((name,x) for x in abas)
        all_returns.extend((name,x) for x in returns)
    parent=list(range(LABELS))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for a,b in sorted(global_edges):
        ra,rb=find(a),find(b)
        if ra!=rb: parent[rb]=ra
    groups={}
    for label in range(LABELS): groups.setdefault(find(label),[]).append(label)
    components=sorted((sorted(v) for v in groups.values()),key=lambda x:x[0])
    min_global=min((entry['d'] for _,entry in all_returns),default=None)
    all_min=[{'body':n,**entry} for n,entry in all_returns if entry['d']==min_global]
    adj_count=len(all_dup); aba_count=len(all_aba)
    impossible={
      'r_ge_2_from_ABA':aba_count>0,
      'r_eq_1_from_adjacent_repeat':adj_count>0,
      'r_values_impossible_by_global_return_gap':{str(r):any(entry['d']<r for _,entry in all_returns) for r in (1,2,3)},
      'one_pool_compatible_by_r':{str(r):not any(entry['d']<r for _,entry in all_returns) for r in (1,2,3)} }
    return {'bodies':rows,'total_events':sum(len(v) for _,v in bodies),
      'global_adjacent_duplicate_count':adj_count,'global_ABA_count':aba_count,
      'global_forced_same_pool_edges':[list(e) for e in sorted(global_edges)],
      'forced_edge_count':len(global_edges),'forced_equality_components':components,
      'necessary_maximum_pool_count_from_forced_components':len(components),
      'global_minimum_return_gap_d':min_global,'all_global_minimum_gap_witnesses':all_min,
      'necessary_impossibility':impossible,
      'interpretation':'If any same-label return has fewer than r intervening events, no disjoint fixed-pool assignment can satisfy recency r: no more than d pool outputs can intervene. For r=1, ABA forces A and B into one pool. Forced components give an upper bound on pool count, not a minimum or a complete characterization. One pool may trivially fit some r values without identifying plaintext.'}

def rgs_partitions(n):
    if n==0: yield (); return
    a=[0]*n
    def rec(i,m):
        if i==n: yield tuple(a); return
        for x in range(m+2):
            a[i]=x
            yield from rec(i+1,max(m,x))
    yield from rec(1,0)

def direct_pool_ok(words, part, r):
    # each body starts with empty memory; pool symbols are disjoint by partition class
    for word in words:
        for cls in set(part):
            projected=[word[i] for i in range(len(word)) if part[word[i]]==cls]
            for j,x in enumerate(projected):
                if x in projected[max(0,j-r):j]: return False
    return True

def synthetic_controls():
    # Compare scalar necessary rules against direct projected-pool replay for every
    # 3-label word up to width 5, every partition, r=1..3. Body reset is explicit.
    checked=0; gap_rejections=0; aba_edge_checks=0; one_pool_exact=0
    partitions=list(rgs_partitions(3))
    for n in range(1,6):
      for w in itertools.product(range(3),repeat=n):
       # Build scalar facts for a single synthetic body.
       c=scalar_census([('toy',list(w))])
       returns=c['bodies'][0]['same_label_consecutive_returns']
       adj=c['bodies'][0]['adjacent_duplicate_count']
       abas=c['bodies'][0]['ABA_witnesses']
       for r in (1,2,3):
        for p in partitions:
         legal=direct_pool_ok([w],p,r)
         scalar_gap_bad=any(z['d']<r for z in returns)
         if scalar_gap_bad:
          if legal: raise AssertionError(('gap theorem counterexample',w,p,r))
          gap_rejections+=1
         if r==1 and abas and legal:
          for item in abas:
           if p[item['A']]!=p[item['B']]: raise AssertionError(('ABA edge counterexample',w,p,item))
          aba_edge_checks+=len(abas)
         checked+=1
       # For one pool, direct legality equals every consecutive global same-label gap >= r.
       for r in (1,2,3):
        expected=not any(z['d']<r for z in returns)
        if direct_pool_ok([w],(0,0,0),r)!=expected: raise AssertionError(('one-pool equivalence',w,r))
        one_pool_exact+=1
    # Multi-body resets: a return split across two bodies creates no forced constraint.
    split=scalar_census([('first',[1,0]),('second',[0,2])])
    if split['global_adjacent_duplicate_count']!=0 or split['global_ABA_count']!=0:
        raise AssertionError('inter-body reset leaked into within-body features')
    return {'status':'PASS_SYNTHETIC_CONTROLS','alphabet_size':3,'word_lengths':'1..5',
      'partitions_per_word':len(partitions),'r_values':[1,2,3],
      'direct_projected_partition_checks':checked,'gap_theorem_rejections_checked':gap_rejections,
      'ABA_forced_edge_checks':aba_edge_checks,'one_pool_exact_checks':one_pool_exact,
      'interbody_reset_control':'PASS','actual_input_access':False}

def source_sha(rel): return hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()
def digest(b): return hashlib.sha256(b).hexdigest()
def exclusive_write(path,obj):
    with path.open('x',encoding='utf-8',newline='\n') as f: json.dump(obj,f,indent=2); f.write('\n')

def freeze():
    receipt_path=OUT/'CONTROL_RECEIPT.json'
    control=json.loads(receipt_path.read_text(encoding='utf-8'))
    if control.get('status')!='PASS_SYNTHETIC_CONTROLS' or control.get('actual_input_access') is not False: raise RuntimeError('synthetic control receipt invalid')
    brief_raw=(ROOT/BRIEF_REL).read_bytes()
    import re
    brief_text=brief_raw.decode('utf-8-sig')
    matches=re.findall(r'(?im)^SHA256:\s*([0-9a-f]{64})\s*$',brief_text)
    if len(matches)!=1: raise RuntimeError('expected one literal SHA256 line in brief')
    menu={'input_path':INPUT_REL,'input_sha256_from_brief':matches[0],
      'body_names':INPUT_NAMES,'body_lengths':LENGTHS,'body_count':8,'event_count':914,
      'label_domain':{'minimum':0,'maximum':82,'count':LABELS},'r_menu':[1,2,3],
      'resets':'arbitrary between bodies; within-body fixed disjoint pools and no internal reset or skipped output',
      'statistics':['all within-body consecutive same-label returns (left/right zero-based positions and d=right-left-1)','minimum d and every minimizing witness per body and pooled across bodies','all within-body adjacent duplicate positions','all within-body ABA witnesses A!=B','forced same-pool edges from ABA when r=1','union-find components over labels 0..82'],
      'cap_seconds':CAP_SECONDS,
      'decision':'r>=2 impossible if any ABA; r=1 impossible if any adjacent repeat; for any r, any same-label return with d<r is impossible. Components provide a necessary maximum pool count, not a minimum. One-pool compatibility is reported separately and is not meaningful plaintext recovery.',
      'synthetic_control_receipt_path':str((OUT/'CONTROL_RECEIPT.json').relative_to(ROOT)),
      'synthetic_control_receipt_sha256':digest(receipt_path.read_bytes()),
      'frozen_sources':[{'path':BRIEF_REL,'sha256':digest(brief_raw)},
        {'path':PROOF_REL,'sha256':source_sha(PROOF_REL)},
        {'path':str(HERE.relative_to(ROOT)),'sha256':digest(HERE.read_bytes())}],
      'input_policy':'Do not open or hash the input until this exclusive STARTED is saved and source hashes are revalidated.'}
    marker={'schema':'recency-pool-independent-v1','status':'STARTED','frozen_utc_note':'local run; no clock claim',**menu}
    exclusive_write(OUT/'STARTED.json',marker)
    print(json.dumps({'status':'FROZEN','expected_input_sha256':matches[0],'driver_sha256':digest(HERE.read_bytes()),'control_receipt_sha256':menu['synthetic_control_receipt_sha256']}))

def actual():
    started_path=OUT/'STARTED.json'; marker_raw=started_path.read_bytes(); marker=json.loads(marker_raw.decode('utf-8'))
    if marker.get('status')!='STARTED' or marker.get('schema')!='recency-pool-independent-v1': raise RuntimeError('missing frozen STARTED')
    for row in marker['frozen_sources']:
      p=ROOT/row['path']
      if digest(p.read_bytes())!=row['sha256']: raise RuntimeError('frozen source hash mismatch: '+row['path'])
    cp=ROOT/marker['synthetic_control_receipt_path']
    if digest(cp.read_bytes())!=marker['synthetic_control_receipt_sha256']: raise RuntimeError('control receipt hash mismatch')
    deadline=time.monotonic()+CAP_SECONDS
    inp=ROOT/marker['input_path']; raw=inp.read_bytes(); observed=digest(raw)
    if observed!=marker['input_sha256_from_brief']: raise RuntimeError('input hash differs from literal brief SHA')
    obj=json.loads(raw.decode('utf-8-sig')); rows=obj.get('body_rows')
    if not isinstance(rows,list) or len(rows)!=8: raise RuntimeError('input does not contain 8 body_rows')
    bodies=[]
    for expected,(name,values) in zip(INPUT_NAMES,rows):
      if name!=expected: raise RuntimeError('body name/order mismatch')
      if not isinstance(values,list) or len(values)!=LENGTHS[len(bodies)]: raise RuntimeError('body length mismatch '+name)
      if any(type(x) is not int or x<0 or x>=LABELS for x in values): raise RuntimeError('label outside 0..82 '+name)
      bodies.append((name,values))
    if sum(len(v) for _,v in bodies)!=914 or time.monotonic()>deadline: raise RuntimeError('dimension/cap validation failed')
    census=scalar_census(bodies)
    if time.monotonic()>deadline:
      result={'status':'UNKNOWN_TIME_CAP','input_sha256':observed,'checked_partial':False}
    else:
      result={'status':'COMPLETE','input_path':marker['input_path'],'input_sha256':observed,
       'started_sha256':digest(marker_raw),'driver_sha256':digest(HERE.read_bytes()),
       'control_receipt_sha256':marker['synthetic_control_receipt_sha256'],
       'body_names':INPUT_NAMES,'body_lengths':LENGTHS,'label_domain':[0,82],
       'r_menu':[1,2,3],'cap_seconds':CAP_SECONDS,'elapsed_seconds':round(CAP_SECONDS-(deadline-time.monotonic()),6),
       **census,'actual_input_access':True,
       'scope':'Necessary conditions for fixed disjoint pools with uniform r, no within-body reset or skipped pool outputs, and arbitrary resets between bodies. Not a complete compatibility test, pool minimum, plaintext decoder, or general mechanism exclusion.'}
    exclusive_write(OUT/'result.json',result)
    exclusive_write(OUT/'COMPLETION.json',{'status':result['status'],'result_sha256':digest((OUT/'result.json').read_bytes()),'actual_input_access':True})
    print(json.dumps({'status':result['status'],'global_adjacent_duplicate_count':result.get('global_adjacent_duplicate_count'),'global_ABA_count':result.get('global_ABA_count'),'min_gap':result.get('global_minimum_return_gap_d'),'forced_components':result.get('necessary_maximum_pool_count_from_forced_components'),'impossible':result.get('necessary_impossibility')}))

def main():
    if sys.flags.optimize!=0: raise RuntimeError('must run with Python assertions enabled')
    if sys.argv[1:]==['controls']:
      obj=synthetic_controls(); exclusive_write(OUT/'CONTROL_RECEIPT.json',obj); print(json.dumps(obj)); return
    if sys.argv[1:]==['freeze']: freeze(); return
    if sys.argv[1:]==['actual']: actual(); return
    raise SystemExit('use controls, freeze, or actual')
if __name__=='__main__': main()
