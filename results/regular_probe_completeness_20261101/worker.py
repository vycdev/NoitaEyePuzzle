import sys,json,copy,shutil,hashlib,datetime,time,csv,io
from pathlib import Path
import chain, independent
D=Path(__file__).resolve().parent

def stamp(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,x): (D/name).write_text(chain.canonical(x)+'\n')
def load_objects(root):
    return [json.loads(line) for line in (root/'SEMANTIC.jsonl').read_text().splitlines()]
def locate(obs,mid,gid,g,s,t):
    obj=next(o for o in obs if o['id']==mid and o['gid']==gid)
    return obj,next(r for r in obj['rows'] if (r['g'],r['s'],r['t'])==(g,s,t))

def mutate(obs,name):
    obs=copy.deepcopy(obs); kw={}
    po,p=locate(obs,'P','ALT',0,0,2)
    if name in ('grammar_restart','false_relative_from_universal_distinction'):
        p['r']=False; p['d']={'w':[0,0]}
    elif name=='forbidden_edge':
        po['G'][0][1]=0
    elif name=='missing_phase':
        _,r=locate(obs,'P','ALT',1,0,2); r['r']=True; r['d']=copy.deepcopy(p['d'])
    elif name=='inaccessible_merger':
        _,r=locate(obs,'ER','ANY',0,0,4); r['joint']=True; r['h']=[[],[0,2]]
    elif name=='empty_language_vacuity':
        o,r=locate(obs,'S017','G00',0,0,1); r['nonempty']=True
    elif name in ('depth_cap_equivalence','false_universal_from_relative'):
        p['u']=True; p['ud']={'closed':[2]}
    elif name in ('cross_fibre_surjectivity','invalid_cancellation_proof'):
        kw['claim']='ALL_REGULAR_CANCEL'
    elif name=='emission_timing':
        po['E'][0][0]=po['E'][po['T'][0][0]][0]
    elif name=='omitted_pair': po['rows'].pop()
    elif name=='omitted_grammar': obs.pop(0)
    elif name=='suppressed_counterexample': po['rows'].remove(p)
    elif name=='altered_final_label': kw['label']='UNIVERSAL_ERASURE_CERTIFIED'
    elif name=='altered_final_count': pass
    else: raise ValueError(name)
    return obs,kw

def scope(obs):
    po,p=locate(obs,'P','ALT',0,0,2)
    assert p['ud']=={'w':[0,0]} and p['r'] and not p['joint']
    _,p1=locate(obs,'P','ALT',1,0,2); assert p1['d']=={'w':[1,0]}
    er=next(o for o in obs if o['id']=='ER' and o['gid']=='ANY')
    assert all('w' not in r['um'] for r in er['rows'] if r['joint'])
    _,r=locate(obs,'ER','ANY',0,0,4); assert r['um']=={'w':[0]} and not r['joint']
    # Physical authentication is performed by B.audit for all words, including
    # these named witnesses. Freeze exact scope expectations before any outputs.
    return {'legal_P_alias_not_reset_reachable':True,'ER_reset_no_universal_merger':True}

def faults(base,oracle,names,root):
    outcomes=[]
    for name in names:
        obs,kw=mutate(base,name); out=root/name
        chain.render(obs,out,**kw)
        if name=='altered_final_count':
            with (out/'REPORT.tsv').open() as f: lines=list(csv.reader(f,delimiter='\t'))
            counts=json.loads(lines[2][1]); counts['rows']+=1; lines[2][1]=chain.canonical(counts)
            text=io.StringIO(); writer=csv.writer(text,delimiter='\t',lineterminator='\n'); writer.writerows(lines)
            (out/'REPORT.tsv').write_text(text.getvalue())
        try: chain.compare(oracle,out)
        except (AssertionError,ValueError,KeyError): outcomes.append({'fault':name,'detected':True})
        else: raise AssertionError('undetected isolated fault '+name)
    return outcomes

def main():
    mode=sys.argv[1]; root=Path(sys.argv[2]); profile=sys.argv[3] if len(sys.argv)>3 else 'pilot'
    if mode=='interrupt':
        print('INTERRUPT_READY',flush=True); time.sleep(60); return
    if mode in ('A','B'):
        assert not root.exists(), 'independent/new output storage must be empty'
        if mode=='A':
            import primary
            objects=primary.run(profile)
        else: objects=independent.run(profile)
        decision=chain.render(objects,root)
        sealed={'utc':stamp(),'route':mode,'profile':profile,'files':chain.seal(root),'decision':decision}
        (root/'PRECOMPARE_SEAL.json').write_text(chain.canonical(sealed)+'\n')
        print(chain.canonical({'route':mode,'rows':decision['totals']['rows'],'utc':stamp()}),flush=True)
    elif mode=='compare':
        comparison=chain.compare(root/'B',root/'A'); obs=load_objects(root/'B')
        scoped=scope(obs); audit=[independent.audit(o) for o in obs]
        decision=json.loads((root/'B/DECISION.json').read_text()); t=decision['totals']
        assert t['padding_theorem_failures']==t['target_pc_cancel_failures']==t['reversible_universal_mergers']==0
        expected=167049 if profile=='main' else 11529
        assert t['rows']==expected
        save('MAIN.json' if profile=='main' else 'PILOT_COMPARISON.json',{'utc':stamp(),'profile':profile,'files':comparison,'scope':scoped,'decision':decision,'physical_traces':sum(x[0] for x in audit),'physical_symbols':sum(x[1] for x in audit)})
        print('COMPLETE_BYTE_AND_PHYSICAL_COMPARISON',flush=True)
    elif mode=='controls':
        assert not root.exists(); root.mkdir(parents=True)
        import primary
        # Exact frozen tables/grammars, no external fixture population.
        wanted={'S000','S017','S255','P','ER','RL22'}
        a=[o for o in primary.run('pilot') if o['id'] in wanted]
        b=[o for o in independent.run('pilot') if o['id'] in wanted]
        chain.render(a,root/'A'); chain.render(b,root/'B')
        (root/'B/PRECOMPARE_SEAL.json').write_text(chain.canonical(chain.seal(root/'B'))+'\n')
        chain.compare(root/'B',root/'A'); scoped=scope(b)
        spec=json.loads((D/'CONTROLS_SPEC.json').read_text())
        outcomes=faults(a,root/'B',spec['faults'],root/'faults')
        companions=[]
        for name in spec['companions']:
            # Key insertion order is immaterial to canonical serialization.
            obj=a if name.endswith('exact_copy') else [dict(reversed(list(o.items()))) for o in a]
            chain.render(obj,root/name); chain.compare(root/'B',root/name)
            companions.append({'name':name,'status':'NO_CHANGE','sensitivity_credit':0})
        save('CONTROLS.json',{'utc':stamp(),'faults':outcomes,'companions':companions,'scope':scoped,'late_controls':0})
        print('ALL_ISOLATED_FAULTS_REJECTED',flush=True)
    elif mode=='pilot_faults':
        obs=load_objects(root/'A'); spec=json.loads((D/'CONTROLS_SPEC.json').read_text())
        outcomes=faults(obs,root/'B',spec['pilot_faults'],root/'planted')
        save('PILOT_FAULTS.json',{'utc':stamp(),'faults':outcomes})
        print('PILOT_CLAIMS_REJECTED',flush=True)
    else: raise ValueError(mode)

if __name__=='__main__': main()
