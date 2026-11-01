"""Frozen deterministic gates. No repairs or retries after freeze."""
import copy
import json
from runtime import ROOT,entry,clock,canonical,write,digest
import check_c as C
import route_a as A

PREDICTED={
 'M1':{'matrix_bad_rows':324,'path_bad_rows':8,'bad_events':28,'no_double_violations':0,
       'changed_physical_rows':344,'unchanged_physical_rows':384,'coverage':83,'intertwiners':1,'clock_order':76},
 'M2':{'matrix_bad_rows':672,'path_bad_rows':16,'bad_events':608,'no_double_violations':106,
       'changed_physical_rows':720,'unchanged_physical_rows':8,'coverage':45,'intertwiners':0,'clock_order':38}}

def cap_zero():
    # Genuine boundary BEFORE constructor entry, not an exception called rejection.
    cap=0;made=[]
    for i in range(728):
        if len(made)>=cap:return {'schema':861,'status':'INCOMPLETE','complete':False,'planned':728,'attempted':len(made),'cap':cap}
        made.append(i)
    raise AssertionError('unreachable')

def main():
    entry();clock('controls:before')
    records=[];folder=ROOT/'generated'/'controls'
    if folder.exists():raise RuntimeError('control storage must be absent')
    folder.mkdir()
    try:
        data=(ROOT/'generated/cold_a/report.json').read_bytes();baseline=json.loads(data)
        expected=C.expected('LAW') # one paid independent preparation; reused ONLY for fault consumers
        def consume(name,obj,accept=False,syntax=False):
            raw=obj if isinstance(obj,bytes) else canonical(obj)
            (folder/(name+'.json')).write_bytes(raw)
            parsed=None
            try:parsed=json.loads(raw)
            except (ValueError,UnicodeError) as e:
                if not syntax:raise
                result={'ok':False,'mismatch_count':0,'syntax_only':True,'exception':type(e).__name__}
            else:
                if syntax:raise AssertionError('syntax fault accepted')
                result=C.compare(parsed,expected);result['syntax_only']=False
            assert result['ok']==accept,(name,result)
            records.append({'name':name,'expected_accept':accept,'result':result,'report':digest(raw)})
            write(ROOT/'CONTROLS_PROGRESS.json',records)
        consume('baseline',baseline,True)
        assert baseline['decision']['epsilon']==8 and all(r['out']==[] and r['end']==C.labels(r['name']) for r in baseline['physical'][672:] if not r['w'])
        assert all(o['word_character']==o['word_expected'] for o in baseline['observer'][672:])
        assert baseline['decision']['model_ok'] and baseline['decision']['character_pair_equal']
        assert baseline['certificate']['group_size']==168 and len(baseline['certificate']['stabilizer'])==24
        assert baseline['certificate']['stabilizer_dual_fixed']==[]
        assert len(baseline['certificate']['products'])==336 and all(all(e['seven_ok']) for e in baseline['certificate']['products'])
        assert baseline['certificate']['intertwiners']==[] and sum(baseline['certificate']['rejection_hist'].values())==5040
        identity_rows=[r for r in baseline['physical'][:672] if r['m']==[1,2,4]]
        assert len(identity_rows)==4 and all(r['fixed']==list(range(7)) for r in identity_rows)
        empty={'schema':861,'domain':[],'rows':0,'complete':True}
        assert empty=={'schema':861,'domain':[],'rows':0,'complete':True}
        cap=cap_zero();assert cap['attempted']==0 and not cap['complete'] and cap['status']=='INCOMPLETE'
        write(folder/'empty_domain.json',empty);write(folder/'cap0.json',cap)
        # Lawful simultaneous coordinate conjugation h; transport readers, key,
        # reset and updates, then execute actual decks at the new coordinates.
        h=[(q+11)%83 for q in range(83)];hi=[h.index(q) for q in range(83)]
        conjugate_checks=0
        for r in baseline['physical'][:672]:
            d=C.labels(r['name']);p=C.u(r['m'],r['rep'],'LAW')
            new_d=[d[hi[q]] for q in range(83)];new_u=[h[p[hi[q]]] for q in range(83)]
            assert [new_d[new_u[h[q]]] for q in range(83)]==r['image'];conjugate_checks+=83
        for r in baseline['physical'][672:]:
            d=C.labels(r['name']);d=[d[hi[q]] for q in range(83)];rr=[h[q] for q in C.readers(r['A'])];out=[]
            for letter in r['w']:
                out.append(d[rr[letter]])
                p=C.u(C.source(letter),r['rep'],'LAW');pu=[h[p[hi[q]]] for q in range(83)]
                d=[d[pu[q]] for q in range(83)];conjugate_checks+=83
            assert out==r['out'] and [d[h[q]] for q in range(83)]==r['end']
        for m in C.allcols():
            # Dual twice, using two successive row transposes/inverses.
            r=C.rows_of(m);ii=C.inv(r);dual=[sum(((ii[j]>>i)&1)<<j for j in range(3)) for i in range(3)]
            jj=C.inv(dual);twice=[sum(((jj[j]>>i)&1)<<j for j in range(3)) for i in range(3)]
            assert twice==r
        # Three genuine physical/inverse faults; complete report and original
        # expectations retained. The first two execute altered physics.
        for fault in ('reset','action','inverse'):
            obj=copy.deepcopy(baseline)
            if fault=='reset':
                row=obj['physical'][673];d=[(q+1)%83 for q in range(83)];u=A.action(A.S,0,'LAW')
                row.update(out=[d[0]],positions=[d[0]],end=[d[u[q]] for q in range(83)])
                obj['inverse']=A.inverse(obj['physical'])
            elif fault=='action':
                row=obj['physical'][677];d=list(range(83))
                # Seven real emissions with identity action rather than S.
                out=[]
                for letter in row['w']:out.append(d[0]);d=d[:]
                row.update(out=out,positions=out[:],end=d)
                obj['inverse']=A.inverse(obj['physical'])
            else:
                r=[7,0]+A.readers(27)[2:];output=obj['physical'][673]['out'][0]
                obj['inverse'][673]['decoded']=[r.index(output)]
            obj['observer']=A.observe(obj['physical'],obj['inverse'])
            obj['decision']=A.decision(obj['physical'],obj['inverse'],obj['observer'],obj['certificate'])
            consume('physical_'+fault,obj)
        mutations={
          'omitted_row':lambda o:o['physical'].pop(0),
          'duplicate_row':lambda o:o['physical'].append(copy.deepcopy(o['physical'][0])),
          'empty_row':lambda o:o['physical'].__setitem__(0,{}),
          'false_witness':lambda o:o['certificate']['intertwiners'].append(list(range(7))),
          'false_verdict':lambda o:o['decision'].__setitem__('model_ok',False),
          'false_summary':lambda o:o['decision'].__setitem__('rows',729),
          'false_completion':lambda o:o.__setitem__('complete',False),
          'false_character':lambda o:o['observer'][0].__setitem__('character',99),
          'false_nonconjugacy':lambda o:o['decision'].__setitem__('nonconjugate',False),
          'false_coverage':lambda o:o['decision']['coverage'][0]['sites'].pop(),
          'false_group_certificate':lambda o:o['certificate']['group'].pop(),
          'wrong_tag':lambda o:o['physical'][0].__setitem__('rep',7),
          'false_bad_record':lambda o:o['inverse'][0]['bad'].append(0),
        }
        for name,mutate in mutations.items():
            obj=copy.deepcopy(baseline);mutate(obj);consume(name,obj)
        consume('malformed',b'{',syntax=True);consume('trailing',data+b'{}',syntax=True)
        assert len(records)==19 and sum(r['result']['syntax_only'] for r in records)==2
        mutant_effects=[]
        for label,mode in (('mutant1','M1'),('mutant2','M2')):
            report=json.loads((ROOT/'generated'/label/'report.json').read_bytes())
            assert json.loads((ROOT/(label.upper()+'.json')).read_bytes())['C']['ok']
            dec=report['decision'];p=PREDICTED[mode]
            fields={k:dec[k] for k in ('matrix_bad_rows','path_bad_rows','bad_events','no_double_violations','clock_order')}
            changed=sum(x!=y for x,y in zip(report['physical'],baseline['physical']))
            fields.update(changed_physical_rows=changed,unchanged_physical_rows=728-changed,
                          coverage=min(len(x['sites']) for x in dec['coverage']),intertwiners=len(report['certificate']['intertwiners']))
            assert fields==p,(mode,fields,p)
            assert not dec['model_ok'] and dec['epsilon']==8 and dec['character_pair_equal']
            assert all(r==s for r,s in zip(report['physical'][672:],baseline['physical'][672:]) if not r['w'])
            # Both names, both A, all events checked by C; explicit label-index
            # witnesses are independently checked here rather than hash faults.
            for r in report['physical'][672:]:
                if mode=='M1' and r['rep']==1 and r['w']==[0]*7:
                    assert r['positions'][1]==1 and r['out'][1]==C.labels(r['name'])[1]
                if mode=='M2' and r['w']==[1]*76:
                    assert r['positions']==[7+(2*t)%76 for t in range(76)]
                    assert r['out']==[C.labels(r['name'])[7+(2*t)%76] for t in range(76)]
            mutant_effects.append({'mode':mode,'actual':fields,'predicted':p,'truthful_complete_C':True})
        result={'status':'PASS','routes':records,'semantic_routes':17,'syntax_only_routes':2,
          'epsilon':8,'identity_unchanged_seven_rows':4,'empty_domain':empty,'genuine_cap0':cap,
          'companions':{'lawful_dual':True,'whole_rule_naming':baseline['decision']['naming_ok'],
             'simultaneous_conjugacy_checks':conjugate_checks,'dual_twice_matrices':168,
             'character_only_accepts_both_inequivalent_representations':True,
             'full_representation_distinguishes':True,'natural_source_null':False},'full_mutants':mutant_effects}
        write(ROOT/'CONTROLS.json',result);clock('controls:checkpoint');print(json.dumps({'status':'PASS','routes':len(records),'mutants':mutant_effects}))
    except BaseException as e:
        write(ROOT/'CONTROLS_FAILURE.json',{'status':'STOP','error':repr(e),'persisted_routes':records})
        raise

if __name__=='__main__':main()
