"""Pre-freeze end-to-end controls and semantically rehashed corruption tests."""
import copy,itertools as it,json,math,shutil,subprocess,time
from fractions import Fraction as Q
from pathlib import Path
from core507 import *
from oracle507 import NamedPrior,literal_source_probability

def fixture_source(p,flat):
    if 'fixture_source' in p:return Q(p['fixture_source'].get(''.join(map(str,canon(flat))),'0'))
    return Q(1,p['a']**len(flat))
def make_key(n,a):
    R=tuple(range(a));pairs=list(it.combinations(range(n),2))
    for S in it.permutations(range(n)):
        opts=[]
        for target in R:
            legal=[]
            for k,(x,y) in enumerate(pairs):
                if all(S[y if r==x else x if r==y else r]!=target for r in R):legal.append(k)
            opts.append(legal)
        if all(opts):return R,S,tuple(v[0] for v in opts)
    raise AssertionError('no legal fixture key')
def encode(n,plaintext,key):
    R,S,T=key;pairs=list(it.combinations(range(n),2));out=[]
    for row in plaintext:
        D=list(range(n));ct=[]
        for letter in row:
            ct.append(D[R[letter]]);x,y=pairs[T[letter]];tr=list(range(n));tr[x],tr[y]=tr[y],tr[x];D=[D[S[z]] for z in tr]
        out.append(ct)
    return out

def manifest_bundle(dest):
    paths=sorted(p for p in dest.iterdir() if p.is_file() and p.name!='BUNDLE_MANIFEST.json')
    dump(dest/'BUNDLE_MANIFEST.json',{'files':[dict(path=p.name,bytes=p.stat().st_size,sha256=digest(p)) for p in paths]})
def finish_bundle(cat,dest):
    dump(dest/'REFERENCE.json',ref_schema(cat));(dest/'NUMERICAL_PROSE.txt').write_text(numerical_prose(cat)+'\n');manifest_bundle(dest)
def rebuild_bundle(src,dest):
    man=json.loads((src/'BUNDLE_MANIFEST.json').read_text())
    for row in man['files']:
        p=src/row['path'];assert digest(p)==row['sha256'] and p.stat().st_size==row['bytes']
    packetpath=next(src.glob('*.packet.json'));packet=json.loads(packetpath.read_text())
    likelihood=frozen_flat_likelihood(dest) if 'prefix' in packet['params'] else fixture_source
    cat,receipt=enumerate_packet(packet,dest,likelihood)
    saved=json.loads(next(src.glob('*.catalogue.json')).read_text());assert saved==cat,'catalogue reconstruction'
    assert next(src.glob('*.keys.tsv')).read_bytes()==next(dest.glob('*.keys.tsv')).read_bytes(),'key reconstruction'
    ref=json.loads((src/'REFERENCE.json').read_text());assert compare(cat,ref)['match'],'historical schema comparator'
    assert (src/'NUMERICAL_PROSE.txt').read_text()==numerical_prose(cat)+'\n','prose reconstruction'
    finish_bundle(cat,dest);return receipt

def run(dest):
    dest.mkdir(parents=True,exist_ok=True);t0=time.monotonic();results=[]
    cases=[('multi',4,2,2,[[0,1,0],[1,0,0]]),('unused',4,2,2,[[0,0,0]]),('F_extension',5,2,3,[[0,1],[1,0]]),('two_unused',5,3,3,[[0]])]
    for name,n,a,f,text in cases:
        key=make_key(n,a);p=dict(n=n,a=a,f=f,m=1,lengths=list(map(len,text)))
        packet=dict(tag=name,params=p,ciphertext=encode(n,text,key));dump(dest/f'{name}.json',packet);packet=json.loads((dest/f'{name}.json').read_text())
        cat,r=enumerate_packet(packet,dest/name,fixture_source)
        oracle,orr=enumerate_packet(packet,dest/(name+'_oracle'),fixture_source,binary=ROOT/'generated/named_oracle507',named=True,prior_class=NamedPrior)
        a1={x['plaintext']:Q(x['key_mass']) for x in cat['rows']};a2={x['plaintext']:Q(x['key_mass']) for x in oracle['rows']};assert a1==a2 and a1
        assert any(x['effective_keys']>1 for x in cat['rows'])
        finish_bundle(cat,dest/name);rebuild_bundle(dest/name,dest/(name+'_rebuild'))
        results.append(dict(name=name,classes=len(a1),exact_sets_and_masses=True,keys=r['physical_keys'],oracle_keys=orr['physical_keys'],mass=str(sum(a1.values())),F_extensions=math.comb(n-a,f-a)))
    # Empty physical fibre, tested by the fully unpruned named-key loop as well.
    packet=dict(tag='empty',params=dict(n=4,a=2,f=2,m=1,lengths=[2]),ciphertext=[[0,0]])
    cat,_=enumerate_packet(packet,dest/'empty',fixture_source)
    oracle,_=enumerate_packet(packet,dest/'empty_oracle',fixture_source,binary=ROOT/'generated/named_oracle507',named=True,prior_class=NamedPrior)
    assert not cat['rows'] and not oracle['rows'];finish_bundle(cat,dest/'empty');rebuild_bundle(dest/'empty',dest/'empty_rebuild')
    # Realizable ties from an explicit label-invariant finite source distribution.
    base=json.loads((dest/'multi/casemulti.catalogue.json').read_text());packet=json.loads((dest/'multi/casemulti.packet.json').read_text())
    masses={r['plaintext']:Q(r['key_mass']) for r in base['rows']};assert len(masses)>1 and len(set(masses.values()))>1,'unequal class masses fixture'
    inv={t:1/w for t,w in masses.items()};normal=sum(inv.values())*2
    packet['tag']='tied';packet['params']['fixture_source']={t:str(w/normal) for t,w in inv.items()}
    cat,_=enumerate_packet(packet,dest/'tied',fixture_source);assert len(cat['primary_centres'])==len(masses)>1
    finish_bundle(cat,dest/'tied');rebuild_bundle(dest/'tied',dest/'tied_rebuild')
    # Primary historical rule, and the DIFFERENT ambient decision problem.
    w={(0,0,0,0):Q(1,2),(0,0,1,1):Q(1,2)}
    balls,pc,chosen=primary(w,2,1);ab,ac=ambient(w,2,1)
    assert pc==sorted(w) and all(balls[t]==Q(1,2) for t in pc)
    assert len(ac)==4 and all(t not in w and ab[t]==1 for t in ac)
    assert distance((0,0,1,1),(1,1,0,0),2)==0 and distance((0,0),(2,2),3)==0
    assert canon((2,2,0,1))==(0,0,1,2)
    centres=dict(primary_centres=pc,primary_ball='1/2',ambient_centres=ac,ambient_ball='1',different_decision_problem=True,unused_label_alignment=True)
    # All corruption manifests are recomputed: semantic reconstruction catches them.
    faults=[];original=dest/'tied'
    for fault in ['omission','duplicate','gauge','normalizer','F_region','Fraction','centre','prose','key_omission','key_duplicate']:
        bad=dest/('fault_'+fault);shutil.copytree(original,bad)
        cp=next(bad.glob('*.catalogue.json'));v=json.loads(cp.read_text())
        if fault=='omission':v['rows'].pop()
        if fault=='duplicate':v['rows'].append(v['rows'][0])
        if fault=='gauge':v['rows'][0]['key_mass']=str(Q(v['rows'][0]['key_mass'])*2)
        if fault=='normalizer':v['rows'][0]['key_mass']=str(Q(v['rows'][0]['key_mass'])+Q(1,17))
        if fault=='F_region':v['rows'][0]['F_terms']+=1
        if fault=='Fraction':v['rows'][0]['key_mass']='1/0'
        if fault=='centre':v['primary_centres']=v['primary_centres'][:1]
        if fault=='prose':(bad/'NUMERICAL_PROSE.txt').write_text('Case tied: complete physical classes 0.\n')
        if fault.startswith('key_'):
            kp=next(bad.glob('*.keys.tsv'));lines=kp.read_text().splitlines();lines=lines[1:] if fault=='key_omission' else lines+[lines[0]];kp.write_text('\n'.join(lines)+'\n')
        dump(cp,v);manifest_bundle(bad)
        try:rebuild_bundle(bad,dest/('fault_rebuilt_'+fault))
        except (AssertionError,ValueError,ZeroDivisionError) as e:faults.append(dict(fault=fault,rehashed=True,rejected=True,reason=str(e)))
        else:raise AssertionError(('undetected fault',fault))
    # The actual comparator is already exercised on serialized producer schema.
    ref=json.loads((original/'REFERENCE.json').read_text());assert compare(cat,ref)['match']
    for field in ['masses','positive','posterior']:
        bad=copy.deepcopy(ref);k=next(iter(bad[field]));bad[field][k]=str(Q(bad[field][k])*2);assert not compare(cat,bad)['match']
    bad=copy.deepcopy(ref);bad['selected_balls']=[];assert not compare(cat,bad)['match']
    # Independent directed recipes vs effective-action sums, including m=2 repeats.
    action_checks=[]
    for m in [1,2]:
        p=dict(n=4,a=2,f=2,m=m);op=NamedPrior(p);_,direct=op.region((0,1));eff=effective_distribution(4,(0,1),m);assert direct==eff
        action_checks.append(dict(m=m,effects=len(eff),directed_recipe_sum='1',match=True))
    # Shared frozen likelihood vs a separately authored finite latent sum.
    from packets507 import load_factory
    factory=load_factory(dest/'source');frozen=source_loader(dest/'source')
    p=factory.params(6);p['f']=3;p.update(lengths=[11]*9,a=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
    rng=factory.rng('step507_source_control');samples=[]
    for attempt in range(10000):
        sample=factory.source(p,rng)
        if sample is not None:samples.append(sample['pt'])
        if len(samples)==2:break
    assert len(samples)==2
    zero=[r[:] for r in samples[0]];zero[1][6:]=[0]*5;zero[2][6:]=[0,1,1,1,1]
    assert factory.tree(zero)==p['prefix']
    broken=[r[:] for r in samples[0]];broken[0][0]=(broken[0][0]+1)%3
    samples.extend([zero,broken,[[[2,0,1][x] for x in row] for row in samples[0]]])
    source_checks=[]
    for i,text in enumerate(samples):
        shared=frozen(p,text);independent=literal_source_probability(p,text)
        assert shared==independent,('source latent sum',i,shared,independent)
        if i in (2,3):assert shared==0
        else:assert shared>0
        source_checks.append(dict(index=i,exact_match=True,probability=str(shared),zero=not bool(shared)))
    assert source_checks[0]['probability']==source_checks[4]['probability']
    dump(dest/'source/FIXTURES.json',dict(params=p,texts=samples,checks=source_checks))
    # Complete frozen-source serialized route, on a deterministic N5 fixture.
    p5={**p,'n':5};packet,discarded=factory.plant(p5,507100000);del discarded
    packet=dict(tag=507100000,params=p5,ciphertext=packet['ciphertext'])
    dump(dest/'source/packet.json',packet);packet=json.loads((dest/'source/packet.json').read_text())
    likelihood=frozen_flat_likelihood(dest/'frozen_route')
    realcat,rr=enumerate_packet(packet,dest/'frozen_route',likelihood)
    realoracle,ro=enumerate_packet(packet,dest/'frozen_route_oracle',likelihood,binary=ROOT/'generated/named_oracle507',named=True,prior_class=NamedPrior)
    assert ref_schema(realcat)==ref_schema(realoracle) and realcat['positive_classes']>0
    finish_bundle(realcat,dest/'frozen_route');rebuild_bundle(dest/'frozen_route',dest/'frozen_route_rebuild')
    source_route=dict(physical_classes=realcat['physical_classes'],positive_classes=realcat['positive_classes'],sets_masses_posteriors_centres_match=True,serialized=True,empty_rebuild=True,keys=rr['physical_keys'],oracle_keys=ro['physical_keys'])
    summary=dict(status='PASS',fixtures=results,empty_fibre=True,unequal_class_masses=True,multi_witness=True,unused_entries=True,centres=centres,faults=faults,action_checks=action_checks,source_latent_checks=source_checks,frozen_source_route=source_route,serialized_comparator=True,empty_rebuild=True,seconds=time.monotonic()-t0)
    dump(ROOT/'CONTROLS.json',summary);return summary

if __name__=='__main__':print(json.dumps(run(ROOT/'generated/controls'),indent=2))
