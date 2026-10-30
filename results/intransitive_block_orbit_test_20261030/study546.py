"""Real aggregation, pre-packet exporter rehearsals, pilot, main and replay."""
from common546 import *
import collections, copy, csv, itertools, math, shutil, statistics
def rows(p):return [json.loads(s) for s in pathlib.Path(p).read_text().splitlines() if s.strip()]
def signedrank(d):
    v=[x for x in d if x];ab=sorted(map(abs,v));rank={x:sum(i+1 for i,z in enumerate(ab) if z==x)/ab.count(x) for x in set(ab)}
    rr=[int(2*rank[abs(x)]) for x in v];observed=sum(r if x>0 else -r for x,r in zip(v,rr))
    count=sum(sum(s*r for s,r in zip(signs,rr))>=observed for signs in itertools.product((-1,1),repeat=len(v)))
    return dict(differences=d,nonzero=len(v),observed_doubled_signed_rank=observed,numerator=count,denominator=2**len(v),p=count/2**len(v))
def pilotgate(rs):
    by={(r['id'],r['trial']):r for r in rs};trials=sorted(r['trial'] for r in rs if r['id']=='K0');z={}
    for name in ('a','b'):
        x=[by['DICE24',t][name] for t in trials];y=[by['K0',t][name] for t in trials]
        z[name]=dict(dice=x,k0=y,strict_separation=max(x)<min(y),exact_rank=signedrank([b-a for a,b in zip(x,y)]))
        z[name]['pass']=z[name]['strict_separation'] or z[name]['exact_rank']['p']<=.01
    return dict(status='PASS' if any(v['pass'] for v in z.values()) else 'NOT_SEPARABLE',pass_gate=any(v['pass'] for v in z.values()),endpoints=z)
def aggregate(rs,n):
    out={}
    for name in dict.fromkeys(r['id'] for r in rs):
        vs=[r for r in rs if r['id']==name];assert len(vs)==n and len(set(v['trial'] for v in vs))==n
        assert collections.Counter(v['language'] for v in vs)=={'en':n//2,'fi':n//2}
        z=dict(n=n)
        for k in ('a','b','c','c_multi','passages','unique_edges','multi_edges'):
            vals=[v[k] for v in vs];z[k]=dict(values=vals,min=min(vals),median=statistics.median(vals),max=max(vals),histogram=dict(sorted(collections.Counter(vals).items())))
        for k in ('guaranteed_edges','accidental_edges','cross_block_arrow_occurrences','equal_input_witness_edges','whole_common_passages','partial_passages'):
            z[k]=sum(v[k] for v in vs)
        total=z['guaranteed_edges']+z['accidental_edges'];z['accidental_share']=z['accidental_edges']/total if total else None
        z['cross_block_share']=z['cross_block_arrow_occurrences']/total if total else None
        z['guaranteed_graph_a_max']=max(v['guaranteed_graph']['a'] for v in vs)
        out[name]=z
    return out
def evaluate(summary,eye=None,pilot=True,controls=True):
    v=dict(verdict='FAILED_CONTROL',excluded=[],Bstar=None,labelling_bits_removed=None,eye=eye,arms={})
    if not controls:return v
    v['verdict']='NOT_SEPARABLE'
    if not pilot or eye is None:return v
    for name in [a for a in ARMS+['K0']+FAMILY if a in summary]:
        z=summary[name]
        aa=sum(x>=eye['a'] for x in z['a']['values']);bb=sum(x>=eye['b'] for x in z['b']['values']);joint=sum(x>=eye['a'] and y>=eye['b'] for x,y in zip(z['a']['values'],z['b']['values']))
        v['arms'][name]=dict(n=z['n'],reach_a=aa,reach_b=bb,reach_both=joint,fraction_a=aa/z['n'],fraction_b=bb/z['n'],fraction_both=joint/z['n'],add_one_joint_tail=(joint+1)/(z['n']+1),excluded=name in ARMS and aa<=1 and bb<=1)
    v['excluded']=[a for a in ARMS if v['arms'][a]['excluded']]
    consistent=[max(b,83-b) for b,name in zip(BS,FAMILY) if v['arms'][name]['add_one_joint_tail']>=.05]
    if consistent:
        v['Bstar']=min(consistent);b=v['Bstar'];v['labelling_bits_removed']=(math.lgamma(84)-math.lgamma(b+1)-math.lgamma(84-b))/math.log(2)
    if len(v['excluded'])==4 and v['Bstar'] is not None:v['verdict']='INTRANSITIVE_EXCLUDED'
    elif 0<len(v['excluded'])<4:v['verdict']='PARTIAL_EXCLUSION'
    return v
def render(summary,verdict):
    lines=[f"Verdict: {verdict['verdict']}",f"Eye: {verdict['eye']}; B*: {verdict['Bstar']}; relative labelling bits removed: {verdict['labelling_bits_removed']}",'',
      '|Arm|n|a min / median / max|b min / median / max|Guaranteed / accidental arrows|Accidental share|Cross-block unique edges (sum)|Reach a / b / both|',
      '|---|---:|---|---|---|---:|---:|---|']
    for name in [a for a in ARMS+['K0']+FAMILY if a in summary]:
        z=summary[name]
        x=verdict['arms'].get(name)
        def dist(k):return ' / '.join(str(z[k][f]) for f in ('min','median','max'))
        share='undefined' if z['accidental_share'] is None else f"{z['accidental_share']:.6f}"
        reach='unavailable' if x is None else f"{x['reach_a']} / {x['reach_b']} / {x['reach_both']} of {x['n']}"
        lines.append(f"|{name}|{z['n']}|{dist('a')}|{dist('b')}|{z['guaranteed_edges']} / {z['accidental_edges']}|{share}|{sum(z['c']['values'])}|{reach}|")
    return '\n'.join(lines)+'\n'
def export(base,stem,rs,n,eye=None,pilot=True,controls=True):
    summary=aggregate(rs,n);verdict=evaluate(summary,eye,pilot,controls)
    obj=dict(summary=summary,verdict=verdict);save(stem+'.json',obj,base=base)
    loaded=read(base/(stem+'.json'));text=render(loaded['summary'],loaded['verdict']);(base/(stem+'.md')).write_text(text)
    assert text==render(summary,verdict)
    return obj
def fake_rows(n=32,high=None):
    high=high or {};out=[]
    for name in ARMS+['K0']+FAMILY:
        for i in range(n):
            hi=i<high.get(name,0);a,b=(83,83) if hi else (24,12)
            out.append(dict(id=name,trial=i,language='en' if i<n//2 else 'fi',a=a,b=b,c=0,c_multi=0,passages=2,unique_edges=4,multi_edges=2,guaranteed_edges=3,accidental_edges=1,cross_block_arrow_occurrences=0,equal_input_witness_edges=3,whole_common_passages=1,partial_passages=0,guaranteed_graph=dict(a=24)))
    return out
def fixtures(base):
    base.mkdir(parents=True,exist_ok=False)
    cases=[('all_excluded',dict(BLOCK55=1),True,True,'INTRANSITIVE_EXCLUDED'),
      ('partial_DICE',dict(LOCK18=2,HARP83=2,DUET83=2,BLOCK79=1),True,True,'PARTIAL_EXCLUSION'),
      ('partial_other',dict(DICE24=2,DUET83=2,BLOCK66=1),True,True,'PARTIAL_EXCLUSION'),
      ('none',dict.fromkeys(ARMS,2),True,True,'NOT_SEPARABLE'),
      ('one_tail_boundary',dict(DICE24=1,BLOCK41=1),True,True,'INTRANSITIVE_EXCLUDED'),
      ('no_bound',{},True,True,'NOT_SEPARABLE'),('pilot_fail',dict(BLOCK41=1),False,True,'NOT_SEPARABLE'),
      ('control_fail',dict(BLOCK41=1),True,False,'FAILED_CONTROL')]
    receipts=[]
    for name,high,pilot,controls,expected in cases:
        rs=fake_rows(high=high);save(name+'_input.json',dict(rows=rs,eye=dict(a=81,b=35),pilot=pilot,controls=controls),base=base)
        q=read(base/(name+'_input.json'));o=export(base,name,q['rows'],32,q['eye'],q['pilot'],q['controls']);assert o['verdict']['verdict']==expected
        assert all(a in (base/(name+'.md')).read_text() for a in ARMS+['K0']+FAMILY)
        assert read(base/(name+'.json'))['verdict']==evaluate(aggregate(q['rows'],32),q['eye'],q['pilot'],q['controls'])
        if name=='all_excluded':assert o['verdict']['Bstar']==55
        if name=='one_tail_boundary':assert o['verdict']['Bstar']==42
        receipts.append(dict(name=name,verdict=expected,report_sha256=hashlib.sha256((base/(name+'.md')).read_bytes()).hexdigest()))
    # Check orientation, zero/tied ranks and the actual OR pilot gate.
    assert signedrank([1]*8)['p']==1/256 and signedrank([0]*8)['p']==1 and signedrank([-1]*8)['p']==1
    pp=fake_rows(8);assert not pilotgate(pp)['pass_gate']
    for r in pp:
        if r['id']=='K0':r['a']=40
    assert pilotgate(pp)['pass_gate']
    save('receipt.json',dict(status='PASS',cases=receipts,actual_arm_names=ARMS+['K0']+FAMILY),base=base)
    return receipts
def prepare_controls():
    clock('stage1_before_controls')
    preflight=G/'PREPACKET_INPUT_CLOSURE.json'
    node('worker546.cjs','preflight',preflight)
    extra=read(preflight)['files'];inputs=read(D/'INPUTS.json');by={x['path']:x for x in inputs['files']}
    for x in extra:
        # Owned output pins are included in FREEZE, not self-referential INPUTS.
        if not x['path'].startswith(str(D.relative_to(ROOT))+'/'):by[x['path']]=x
    inputs['files']=list(sorted(by.values(),key=lambda x:x['path']));save('INPUTS.json',inputs)
    first=G/'control_first';first.mkdir(exist_ok=False)
    node('controls546.cjs',first/'graphs.json')
    cases=fixtures(first/'exporter')
    second=G/'second_tree';second.mkdir(exist_ok=False)
    changed=['common546.py','study546.py','graph546.cjs','controls546.cjs','setup546.py','worker546.cjs','eye546.cjs']
    copies=changed+['detector.cjs','machines523.cjs']
    for name in copies:shutil.copyfile(D/name,second/name)
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(second/'controls546.cjs'),str(second/'graphs.json')],check=True,env=env())
    subprocess.run([PY,'-B',str(second/'study546.py'),'fixtures',str(second/'exporter')],check=True,env=env())
    equal=[]
    for p in first.rglob('*'):
        if p.is_file():
            q=second/p.relative_to(first);assert p.read_bytes()==q.read_bytes(),str(p);equal.append(str(p.relative_to(first)))
    assert all((D/n).read_bytes()==(second/n).read_bytes() for n in copies)
    # Semantic mutations must fail the hand graph, exporter comparison or rank assertion.
    faulty=G/'faulty_tree';faulty.mkdir(exist_ok=False)
    for n in ('graph546.cjs','controls546.cjs','detector.cjs','machines523.cjs'):shutil.copyfile(D/n,faulty/n)
    f=faulty/'graph546.cjs';f.write_text(f.read_text().replace('a:ca[0].length','a:ca[0].length+1'))
    p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(faulty/'controls546.cjs'),str(faulty/'output.json')],capture_output=True,text=True,env=env());assert p.returncode!=0 and 'hand packet' in p.stderr
    z=read(first/'graphs.json');save('CONTROLS.json',dict(status='PASS',hand_packet=z['hand_packet']['graph'],support_oracle=z['support_oracle'],all_guaranteed={k:v for k,v in z['all_guaranteed']['graph'].items() if k!='details'},cross_block_accidental={k:v for k,v in z['cross_block_accidental']['graph'].items() if k!='details'},exporter=cases,second_tree=dict(changed_file_names=changed,all_source_bytes_equal=True,scientific_and_report_files_byte_equal=equal,semantically_recomputed=True),fault_injection=dict(wrong_component_size_rejected=True,returncode=p.returncode)))
    paths=[p for p in D.iterdir() if p.suffix in ('.py','.cjs')]+[D/x for x in ('FAMILY.json','INPUTS.json','PROTOCOL.json','CONTROLS.json')]
    save('FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(paths)]))
    clock('stage1_controls_and_freeze_checkpoint')
def stage(name,base,n,arms):
    clock('stage_'+name+'_before');checkfreeze()
    g=G/name;g.mkdir(exist_ok=False)
    jobs=[dict(id=a,trial=t,stage=name) for t in balanced(base,n) for a in arms];save('jobs.json',jobs,base=g)
    node('worker546.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-1200,timeout=max(1,int(clock(name+'_before_generate')-1200)))
    rs=rows(g/'packets.jsonl.scores.jsonl');qs=rows(g/'packets.jsonl');assert len(qs)==n*len(arms)
    # Second independently written supplied-key encoder, full physical replay.
    sys.path.insert(0,str(OLD));from second523 import verify
    chars=sum(verify(q) for q in qs)
    for t in balanced(base,n):
        group=[r for r in rs if r['trial']==t];assert len({r['source_hash'] for r in group})==1
        if name=='main':
            u=next(r for r in group if r['id']=='DUET83');v=next(r for r in group if r['id']=='BLOCK41')
            for field in ('a','b','c','c_multi','guaranteed_edges','accidental_edges'):assert u[field]==v[field],field
    o=export(D,name.upper()+'_SUMMARY',rs,n)
    with (D/(name.upper()+'_FEATURES.csv')).open('w') as f:
        cols=['id','trial','stage','language','a','b','c','c_multi','passages','unique_edges','multi_edges','guaranteed_edges','accidental_edges','cross_block_arrow_occurrences','whole_common_passages','partial_passages','source_hash','key_hash','packet_hash'];w=csv.DictWriter(f,cols,extrasaction='ignore');w.writeheader();w.writerows(rs)
    save(name.upper()+'_CHECKPOINT.json',dict(status='COMPLETE',n=n,arms=arms,groups=len(qs),physical_reencrypted_decoded_characters=chars,detectors='523 and PMG exact equality on every packet',files=[pin(p) for p in sorted(g.iterdir())]))
    if name=='pilot':save('PILOT_GATE.json',pilotgate(rs))
    clock('stage_'+name+'_checkpoint')
    return o
def main():
    mode=sys.argv[1]
    if mode=='fixtures':fixtures(pathlib.Path(sys.argv[2]));return
    if mode=='controls':prepare_controls();return
    if mode=='pilot':stage('pilot',546100000,8,ARMS+['K0']);return
    if mode=='main':
        assert read(D/'PILOT_GATE.json')['pass_gate'],'pilot stop rule'
        stage('main',546200000,32,ARMS+['K0']+FAMILY);return
    raise ValueError(mode)
if __name__=='__main__':main()
