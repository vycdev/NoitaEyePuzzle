"""C: complete independently written physical consumer, no A/B engine imports."""
from collections import Counter
from domain849 import CONTRACT

def physical(b,meter):
    s=b['spec']; n=s['N']; aa=s['A']; labels=s['names']; word=s['word']; errors=Counter()
    meter.add(physical_visits=1,consumer_bodies=1)
    legal=(n>0 and len(aa)==2 and all(a>0 and 2*a<=n for a in aa)
           and set(labels)==set(range(n)) and len(labels)==n and s['p'] in labels
           and s['feedback'] in ('own','global')
           and all(v in (0,1) and 0<=a<aa[v] for v,a in word))
    if not legal:
        wanted=dict(spec=s,status='IMPOSSIBLE',out=[],states=[],decoded=[[],[]],merged=[],replay=[])
        errors['impossible_record']+=int(b!=wanted)
        return dict(errors={k:v for k,v in errors.items() if v},doubles=0),{}
    meter.setup(n)
    coordinates=dict(zip(labels,range(n)))
    partitions=[{labels[k]:k%a for k in range(n)} for a in aa]
    def selector(v,a,previous):
        if a is None or not 0<=a<aa[v]: return None
        candidates=list(range(a,n,aa[v])); q=coordinates.get(previous)
        meter.add(label_charges=len(candidates),selector_incidences=len(candidates))
        if q not in candidates: return labels[candidates[0]]
        larger=[k for k in candidates if k>q]
        return labels[larger[0] if larger else candidates[0]]
    p=s['p']; own=[p,p]; replay_p=p; replay_own=[p,p]; decoded=[[],[]]; merged=[]; replay=[]; doubles=0
    errors['status']+=int(b['status']!='OK')
    errors['state']+=int(b['states']!=[p]+b['out'])
    errors['length']+=int(len(b['out'])!=len(word))
    for k,(voice,letter) in enumerate(word):
        c=b['out'][k] if k<len(b['out']) else None
        actual_letter=partitions[voice].get(c)
        decoded[voice].append(actual_letter);merged.append([voice,actual_letter])
        before=own[voice] if s['feedback']=='own' else p
        errors['rule']+=int(c!=selector(voice,letter,before))
        doubles+=int(c==p)
        errors['double']+=int(c==p and s['feedback']=='global')
        errors['source']+=int(actual_letter!=letter)
        rq=replay_own[voice] if s['feedback']=='own' else replay_p
        rc=selector(voice,actual_letter,rq);replay.append(rc)
        replay_p=rc;replay_own[voice]=rc;own[voice]=c;p=c
        meter.event('consumer');meter.add(transitions=2,pair_checks=1,label_charges=4)
    # Component records are separately checked; bad inverses remain semantic values.
    component={}
    if b['decoded']!=decoded: component['inverse_record']=1
    if b['merged']!=merged: component['merged_record']=1
    if b['replay']!=replay: component['replay_record']=1
    # Reproduce observer source/merged/replay errors from the reported inverse path.
    indices=[0,0]
    errors['source']=0;errors['merged']=0;errors['replay']=0
    for k,(v,a) in enumerate(word):
        j=indices[v];indices[v]+=1
        errors['source']+=int(j>=len(b['decoded'][v]) or b['decoded'][v][j]!=a)
        errors['merged']+=int(k>=len(b['merged']) or b['merged'][k]!=[v,a])
        errors['replay']+=int(k>=len(b['replay']) or b['replay'][k]!=b['out'][k])
        meter.add(label_charges=8,component_incidences=1)
    return dict(errors={k:v for k,v in errors.items() if v},doubles=doubles),component

def copy_relation(kind,bodies,meter):
    if kind=='none': return True
    x=bodies[0]['out'];y=bodies[1]['out'];meter.add(pair_checks=max(len(x),len(y)),label_charges=4*max(len(x),len(y)))
    if kind=='same': return x==y
    if kind=='prefix': return x==y[:len(x)]
    if kind=='feedback_effect': return len(x)==3 and len(y)==3 and x!=y and x[2]!=y[2]
    if kind=='copy_nonbijective':
        return len(set(x))==3 and len(set(y))==2 and y[0]==y[-1]
    if kind=='three_bin': return x==y and set(x)==set(range(0,6,2))
    if kind=='other_source': return x[:1]==y[:1] and x[-1]!=y[-1]
    if kind=='transport': return y==[bodies[1]['spec']['names'][c] for c in x]
    if kind=='empty_copy': return not x and not y
    return False

def consume(parsed,expected,meter,capped=False):
    meta,rows,dec=parsed;problems=Counter();summary=Counter(); observations=[]
    escape_labels=[set(),set()];escape_letters=[set(),set()]
    meter.add(consumer_documents=1,consumer_rows=len(rows))
    if meta.get('contract')!=CONTRACT: problems['contract']=1
    if meta.get('capped')!=capped: problems['cap_flag']=1
    if meta.get('planned_rows')!=(len(expected)+int(capped)): problems['planned_rows']=1
    if meta.get('ids')!=[r['id'] for r in expected]: problems['metadata_domain']=1
    if [r.get('id') for r in rows]!=[r['id'] for r in expected]: problems['complete_domain']=1
    lookup={r['id']:r for r in expected}
    for r in rows:
        exp=lookup.get(r.get('id'))
        if exp is None:
            problems['unexpected_row']+=1
        elif {k:r.get(k) for k in ('id','kind','relation')}!={k:exp[k] for k in ('id','kind','relation')} or [b['spec'] for b in r['bodies']]!=exp['bodies']:
            problems['recipe']+=1
        obs=[]
        for b in r['bodies']:
            o,component=physical(b,meter);obs.append(o);problems.update(component)
            summary.update(o['errors']);summary['physical_doubles']+=o['doubles']
            summary['bodies']+=1;summary['events']+=len(b['spec']['word'])
            summary['epsilon']+=int(not b['spec']['word'])
            summary['impossible']+=int(b['status']=='IMPOSSIBLE')
            summary['global_doubles']+=o['doubles'] if b['spec']['feedback']=='global' else 0
            if b['spec']['N']==83 and r['id'].endswith(('recipe3','recipe4')):
                summary['native_coverage_words']+=1
                summary['native_coverage_failures']+=int(set(b['out'])!=set(range(83)))
            if r['kind']=='base' and b['spec']['N']==4 and b['spec']['A']==[2,2]:
                for (v,a),c in zip(b['spec']['word'],b['out']):
                    escape_labels[v].add(c);escape_letters[v].add(a)
                    meter.add(label_charges=2,escape_incidences=1)
        rel=copy_relation(r['relation'],r['bodies'],meter)
        o=dict(ok=not any(x['errors'] for x in obs) and rel,bodies=obs,relation_ok=rel)
        observations.append(o)
        if r.get('observation')!=o: problems['observation']+=1
        summary['rows']+=1;summary['base_rows']+=int(r['kind']=='base')
        summary['bad_rows']+=int(not o['ok']);summary['bad_base']+=int(r['kind']=='base' and not o['ok'])
        summary['unchanged_rows']+=int(o['ok']);summary['relation_failures']+=int(not rel)
    wanted=dict(verdict='FAIL' if summary['bad_rows'] else ('INCOMPLETE' if capped else 'PASS'),
                rows=len(rows),bad_rows=summary['bad_rows'],base_rows=summary['base_rows'],empty_bodies=summary['epsilon'])
    if dec!=wanted: problems['decision']=1
    # The mandatory zeros are emitted even when no event or error occurred.
    for k in ('rule','source','double','merged','replay','state','status','length','bad_rows','bad_base','events','epsilon','global_doubles','physical_doubles','impossible','native_coverage_words','native_coverage_failures'):
        summary[k]+=0
    summary['shared_palette_N4']=len(escape_labels[0]&escape_labels[1])
    summary['multi_letter_voices_N4']=sum(len(s)==2 for s in escape_letters)
    return dict(integrity_ok=not problems,errors=dict(problems),decision=wanted,
                summary=dict(summary),physical_law_ok=not summary['bad_rows'])
