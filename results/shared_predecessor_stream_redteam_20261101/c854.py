"""Complete independent semantic consumer. Imports neither A, B nor observer."""

def reference(s,word,m,phase):
    t=dict(s,word=word); m.body(t,phase)
    palette=s['names']; bins=[]
    for alphabet in s['A']:
        groups=[]
        for a in range(alphabet):
            groups.append([palette[j] for j in range(s['N']) if j%alphabet==a])
        bins.append(groups)
    previous=s['p']; slots={0:previous,1:previous}; stream=[]; trace=[]
    for voice,letter in word:
        history=slots[voice] if s['feedback']=='own' else previous
        candidates=bins[voice][letter]
        successors=dict(zip(candidates,candidates[1:]+candidates[:1]))
        wire=successors.get(history,candidates[0])
        stream.append(wire); previous=wire; slots[voice]=wire
        trace.append([previous,slots[0],slots[1]])
    return dict(out=stream,path=trace,final=[previous,slots[0],slots[1]])

def pair_contract(kind,specs,bs,m):
    if kind=='none': return True
    left,right=bs[0]['out'],bs[1]['out']; m.pair(max(len(left),len(right)))
    if kind in ('same','three_bin'):
        return left==right and (kind=='same' or sorted(set(left))==[0,2,4])
    if kind=='prefix': return right[0:len(left)]==left
    if kind=='feedback_effect': return len(left)==len(right)==3 and left[-1]!=right[-1]
    if kind=='copy_nonbijective':
        return len(set(left))==3 and len(set(right))==2 and right[0]==right[2]
    if kind=='other_source': return left[:1]==right[:1] and left[-1]!=right[-1]
    if kind=='transport': return [specs[1]['names'][u] for u in left]==right
    if kind=='empty_copy': return not left and not right
    return False

def consume(document,expected,m,capped=False):
    errors=[]; law=[]; checks=0; actual_totals=dict(rule=0,source=0,doubles=0,state=0,replay=0)
    supplied=document['rows']; byid={}
    for r in supplied:
        if r['id'] in byid: errors.append('duplicate:'+r['id'])
        byid[r['id']]=r
    wanted_ids=[r['id'] for r in expected]
    if [r['id'] for r in supplied]!=wanted_ids: errors.append('entire ordered domain')
    bad=0
    for r in expected:
        m.count['consumer_rows']+=1
        got=byid.get(r['id']); row_ok=True; used=[]
        if got is None: errors.append('missing:'+r['id'])
        elif (got['kind'],got['relation'])!=(r['kind'],r['relation']): errors.append('row metadata:'+r['id'])
        if got is not None and len(got['bodies'])!=len(r['bodies']): errors.append('body count:'+r['id'])
        for j,s in enumerate(r['bodies']):
            checks+=10
            feasible=s['N']>=1 and min(s['A'])>=1 and 2*max(s['A'])<=s['N']
            b=got['bodies'][j] if got is not None and j<len(got['bodies']) else None
            if not feasible:
                for phase in ('C-reference','C-inverse','C-replay'): m.body(s,phase)
                good=b is not None and b['status']=='INFEASIBLE' and b['out']==[] and b['inverse']==[[],[]]
                if b is not None:
                    good &= (b['spec']==s and b['path']==[] and b['final']==[s['p']]*3
                      and b['replay']==dict(out=[],path=[],final=[s['p']]*3)
                      and b['observation']==dict(rule=0,source=0,doubles=0,state=0,replay=0,ok=True))
                if not good: errors.append('infeasible certificate:'+r['id'])
                used.append(b or {'out':[]}); row_ok &= good
                continue
            true=reference(s,s['word'],m,'C-reference')
            # Even an absent/short body triggers ALL expected reference work.
            wire=b['out'] if b is not None else true['out']
            m.body(s,'C-inverse'); inverse=[[],[]]; rule=source=doubles=state=0
            previous=s['p']; slots=[previous,previous]; actual_path=[]
            for t,(voice,letter) in enumerate(s['word']):
                if t>=len(wire):
                    source+=1; rule+=1; inverse[voice].append(-1); continue
                c=wire[t]
                rank=next((k for k,z in enumerate(s['names']) if z==c),-1)
                a=rank%s['A'][voice] if rank>=0 else -1
                inverse[voice].append(a); source+=a!=letter
                predecessor=slots[voice] if s['feedback']=='own' else previous
                members=[s['names'][k] for k in range(s['N']) if k%s['A'][voice]==letter]
                nxt=members[0]
                for k,z in enumerate(members):
                    if z==predecessor: nxt=members[(k+1)%len(members)]
                rule+=c!=nxt; doubles+=s['feedback']=='global' and c==previous
                previous=c; slots[voice]=c; actual_path.append([previous,*slots])
            wanted_source=[[x for v,x in s['word'] if v==voice] for voice in (0,1)]
            stored_inverse=b['inverse'] if b is not None else inverse
            source+=sum(x!=y for x,y in zip(wanted_source,stored_inverse))
            cursor=[0,0]; recovered=[]
            for voice,letter in s['word']:
                k=cursor[voice]; cursor[voice]+=1
                x=inverse[voice][k]
                recovered.append([voice,x if x>=0 else letter])
            replay=reference(s,recovered,m,'C-replay')
            replay_bad=int(replay['out']!=wire or replay['final']!=[previous,*slots] or replay['path']!=actual_path)
            if b is not None:
                state=sum(x!=y for x,y in zip(b['path'],actual_path))+(b['final']!=[previous,*slots])
                # Production replay uses its STORED inverse, which a fault may corrupt.
                if stored_inverse!=inverse:
                    errors.append('inverse:'+r['id'])
                    # Semantic integrity check remains complete; expected lawful replay is already built.
                if b['spec']!=s: errors.append('spec:'+r['id'])
                if b['status']!='COMPLETE': errors.append('status:'+r['id'])
                if b['out']!=true['out']: law.append(r['id']+':wire')
                if len(b['path'])!=len(s['word']) or b['path']!=actual_path: errors.append('actual path:'+r['id'])
                if b['final']!=[previous,*slots]: errors.append('actual final:'+r['id'])
                if b['replay']!=replay: errors.append('replay:'+r['id'])
                # For an inverse fault, observer's own replay may differ from the static inverse replay.
                production_replay_bad=int(b['replay']['out']!=wire or b['replay']['final']!=b['final'] or b['replay']['path']!=b['path'])
                ob=dict(rule=rule,source=source,doubles=doubles,state=state,replay=production_replay_bad,
                        ok=not any((rule,source,doubles,state,production_replay_bad)))
                if b['observation']!=ob: errors.append('observation:'+r['id'])
                for k in actual_totals: actual_totals[k]+=ob[k]
                row_ok &= ob['ok']; used.append(b)
            else:
                row_ok=False; used.append(dict(out=true['out']))
        pair=pair_contract(r['relation'],r['bodies'],used,m)
        row_ok &= pair
        if got is not None:
            ob={'ok':bool(row_ok),'relation':bool(pair)}
            if got['observation']!=ob: errors.append('row observation:'+r['id'])
        bad+=not row_ok
    expected_decision=dict(verdict='FAIL' if bad else ('INCOMPLETE' if capped else 'PASS'),
      rows=len(expected),bad_rows=bad,base_rows=sum(r['kind']=='base' for r in expected),
      empty_bodies=sum(not s['word'] for r in expected for s in r['bodies']))
    if document['decision']!=expected_decision: errors.append('decision')
    return dict(accepted=not errors and not law and not bad,report_integrity=not errors,
      law_ok=not law and not bad,errors=errors,law_failures=law,checks=checks,rows_checked=len(expected),
      diagnostics=actual_totals,decision=expected_decision)
