"""Read-only inventory of explicitly allowlisted historical Eye receipts."""
from efrt959_common import *
from efrt959_nulls import *
ROOTS={933:'c1k1_eye_run_20261102',938:'m60_eye_run_20261102',943:'m61_gate_eye_20261102',
 944:'form_templates_20261102',945:'marathon62_20261102',947:'a27_eye_run_20261102',
 948:'joint_labelprop_20261102/M62D',950:'framing_variants_20261103',951:'naming_nonaffine_20261103',
 952:'a27_eye_run_952_20261103',953:'marathon63_20261103',954:'a30_queue_954_20261103',
 955:'m63_rest_955_20261103',956:'cyclewalk_geometry_956_20261103',9540:'m62_a30_20261103'}
PACKET='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def nodes(x,path=''):
    yield path,x
    if isinstance(x,dict):
        for k,v in x.items():yield from nodes(v,path+'/'+str(k))
    elif isinstance(x,list):
        for k,v in enumerate(x):yield from nodes(v,path+'/'+str(k))
def tracked(root):return [ROOT/p for p in subprocess.check_output(['git','ls-files','--','results/'+root+'/'],text=True,cwd=ROOT).splitlines()]
def hashed_generated(root,entry):
    p=Path(entry['path']);p=ROOT/p if str(p).startswith('results/')else ROOT/'results'/root/p
    rel=p.relative_to(ROOT)
    for lane in [3]+[i for i in range(1,16)if i!=3]:
        base=ROOT if lane==3 else Path('/Users/vycdev/code')/('NoitaEyePuzzle'if lane==1 else f'NoitaEyePuzzle-lane{lane}')
        q=base/rel
        if q.exists():
            assert sha(q)==entry['sha256'],('HISTORICAL_MANIFEST_PIN',str(q))
            return q
    return None
def run():
    clock('stage2_historical_before');t=time.monotonic();parent=read(G/'EYE_INPUT.json')['ciphertext'];parentdig=digest(parent);hits=independent_blocks(parent)
    certrows=[];sourcefiles=[];missing=[];runrows=[];factors=[];cache={}
    for step,root in ROOTS.items():
        ps=tracked(root);compact={}
        for p in ps:
            n=p.name
            if p.suffix=='.json'and(n.startswith(('EYE','INPUT'))or n in ['RAW_READ_STARTED.json','CACHE_READ_STARTED.json']):
                compact[str(p.relative_to(ROOT))]=read(p)
        evidence=[]
        for p,x in compact.items():
            for loc,z in nodes(x):
                if isinstance(z,str)and z in [PACKET,parentdig]:evidence.append(dict(path=p,field=loc,sha256=z,kind='serialized_packet'if z==PACKET else'canonical_arrays'))
        # One aggregate receipt per actual run, avoiding duplication with leaf receipts.
        rr=[]
        aggregate=ROOT/'results'/root/'EYE_RESULTS.json'
        if step==933:
            x=read(ROOT/'results'/root/'EYE_RESULT.json')['result']['summaries'];rr=[dict(model=k,**v)for k,v in x.items()]
        elif step==944:
            x=read(aggregate);rr=[dict(model=k,alphabet=A,**v)for k,z in x.items()for A,v in z.items()]
        elif step in [947,952]:
            p=ROOT/'results'/root/('EYE_RESULT_B3.json'if step==947 else'EYE_RESULT_L1.json');rr=[dict(model='B3'if step==947 else'L1',**read(p))]
        elif step==954:
            rr=[dict(model=k,**read(ROOT/'results'/root/f'EYE_{k}.json')['result'])for k in ['T1','H2','H3','B3','B2']]
        elif step==948:
            rr=[{**read(ROOT/'results'/root/f'EYE_{k}_RESULT.json'),'model':k}for k in ['D1','D2','D4']]
        elif step==955:
            rr=read(ROOT/'results'/root/'EYE_REST_RESULTS.json')['rows']+read(ROOT/'results'/root/'EYE_GX_RESULTS.json')['rows']
        elif aggregate.exists():
            z=read(aggregate);rr=z.get('rows',z.get('results',[]))
        for i,row in enumerate(rr):
            ident=row.get('cell',row.get('model',row.get('id',row.get('machine',str(i)))))
            label=row.get('label',row.get('result',{}).get('label','RECORDED'))
            actual=parentdig;framing='c1 onward'
            if step==950 and row.get('variant')=='K0':
                actual=read(ROOT/'results'/root/'INPUT_RECEIPT.json')['variants']['K0']['ciphertext_sha256'];framing='explicit frozen K0 retains c0'
            runrows.append(dict(step=954 if step==9540 else step,run=str(ident),alphabet=row.get('alphabet','as frozen'),label=label,
                serialized_parent_packet_sha256=PACKET if evidence else None,actual_arrays_sha256=actual,
                framing=framing,hash_evidence=evidence,receipt=str(aggregate.relative_to(ROOT))if aggregate.exists()else root))
        # Historical compact certificates, plus compact certificate packets pinned by manifests.
        sources=[]
        for p in ps:
            if p.suffix=='.json'and(('EYE'in p.name and('CERT'in p.name or 'RECOUNT'in p.name))):sources.append((str(p.relative_to(ROOT)),read(p)))
        manifest=ROOT/'results'/root/'GENERATED_MANIFEST.json'
        if manifest.exists():
            meta=read(manifest)
            if 'full_ignored_manifest'in meta:
                ent=dict(path=meta['full_ignored_manifest'],sha256=meta['full_manifest_sha256']);q=hashed_generated(root,ent)
                if q:meta=read(q)
                else:missing.append(dict(root=root,path=ent['path'],reason='historical bulk manifest absent in all clones'))
            entries=meta.get('files',meta.get('rows',[]))
            if isinstance(entries,list):
                for ent in entries:
                    s=ent.get('path','');n=Path(s).name
                    allowed=('eye'in s.lower()and'NULL_CERTIFICATES'in n and 'standin'not in s.lower())or(step in[950,951]and'generated/eye/inputs/'in s and '_NULL'in n and '_SEARCH'not in n)
                    if not allowed:continue
                    q=hashed_generated(root,ent)
                    if q:sources.append((str(q),read(q)))
                    elif step in[950,951]:missing.append(dict(root=root,path=s,reason='historical compact null packet absent in all clones'))
        # Deduplicate exact certificates repeated in recounts and generated receipts.
        seen=set()
        for source,x in sources:
            sourcefiles.append(dict(path=source,source_sha256=sha(source)if Path(source).is_absolute()else sha(ROOT/source)))
            for loc,c in nodes(x):
                if not isinstance(c,dict)or'seed'not in c:continue
                if not('null_sha256'in c or('kernel'in c and'changed'in c)):continue
                sig=(c['seed'],c.get('null_sha256'),c.get('parent_sha256'))
                if sig in seen:continue
                seen.add(sig)
                if step in[950,951]and 'ciphertext'in x:
                    null=x['ciphertext'];is_k0=c.get('c0_fixed',False)
                    base=[b[1:]for b in null]if is_k0 else null
                    # All full-framed K0 blocks were additionally held literally fixed.
                    # Infer an extendable common permutation from observed protected sites.
                    ma,fi=masks(parent,hits);mapping={};reverse={};ok=True
                    for p,z in enumerate(ma):
                        if z:
                            a=sum(parent,[])[p];b=sum(base,[])[p]
                            if (a in mapping and mapping[a]!=b)or(b in reverse and reverse[b]!=a):ok=False
                            mapping[a]=b;reverse[b]=a
                    for p,z in enumerate(fi):
                        if z:
                            a=sum(parent,[])[p]
                            if (a in mapping and mapping[a]!=a)or(a in reverse and reverse[a]!=a):ok=False
                            mapping[a]=a;reverse[a]=a
                    for a,b in zip([a for a in range(83)if a not in mapping],[b for b in range(83)if b not in reverse]):mapping[a]=b
                    cert=certificate(parent,base,[mapping[a]for a in range(83)],hits)
                    extra=dict(manifest_packet_authenticated=True,common_permutation_extendable=ok,keep_c0=is_k0)
                    if is_k0:
                        # Authenticate original c0 values using the pinned historical framing receipt.
                        oldmeta=read(ROOT/'results'/root/'GENERATED_MANIFEST.json')
                        en=next(z for z in oldmeta['files']if z['path']=='generated/eye/RAW_FRAMED.json');q=hashed_generated(root,en);assert q
                        original=read(q)['keep0'];assert [b[1:]for b in original]==parent
                        fh=independent_blocks(original)
                        extra.update(c0_values_preserved=all(a[0]==b[0]for a,b in zip(original,null)),
                            full_lengths=list(map(len,null))==list(map(len,original)),
                            full_no_doubles=all(a!=b for row in null for a,b in zip(row,row[1:])),
                            full_block_count=len(fh),full_blocks_and_borders_literal=all(null[b][max(0,s-1):min(len(null[b]),e+1)]==original[b][max(0,s-1):min(len(null[b]),e+1)]for h in fh for b,s,e in[(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])]))
                    good=cert['label']=='NULL_CERTIFIED'and ok and all(v for k,v in extra.items()if k not in['keep_c0','full_block_count'])
                    if c.get('changed')!=cert['changed_positions']:good=False
                else:
                    key=c['seed']
                    if key not in cache:cache[key]=generate(parent,key,'938_943',hits)
                    null,cert=cache[key];extra={};good=cert['label']=='NULL_CERTIFIED'
                    for k in ['parent_sha256','null_sha256','permutation','info','mask_sha256','fixed_sha256','mask_positions','fixed_positions','changed_positions','protected_spans','blocks']:
                        if k in c and c[k]!=cert[k]:good=False;extra[k+'_matches']=False
                    if 'changed'in c and c['changed']!=cert['changed_positions']:good=False
                certrows.append(dict(step=954 if step==9540 else step,source=source,field=loc,seed=c['seed'],pass_certificate=good,
                    null_sha256=cert['null_sha256'],changed=cert['changed_positions'],free_changed_fraction=cert['nonpreserved_change_fraction'],**extra))
    # The 948 L1 slot result has its own frozen receipt and is not another M62 run.
    p=ROOT/'results/joint_labelprop_20261102/STAGE_G/L1_EYE_RESULT.json'
    if p.exists():runrows.append(dict(step=948,run='L1/A30 slot',label=read(p).get('label',read(p).get('result',{}).get('label','RECORDED')),serialized_parent_packet_sha256=PACKET,actual_arrays_sha256=parentdig,framing='c1 onward',receipt=str(p.relative_to(ROOT))))
    write(R/'HISTORICAL_NULL_AUDIT.json',dict(label='NULLS_SOUND'if all(x['pass_certificate']for x in certrows)and not missing else'INCOMPLETE'if missing else'NULL_BUILDER_FAULT',scope='Every committed Eye-parent null certificate in the allowlisted 933–956 runs, plus manifest-authenticated compact null packets; historical seeds are replayed, new seeds use959. Synthetic gate certificates are outside this Eye-parent scope.',rows=certrows,source_files=sourcefiles,missing=missing,certificates=len(certrows),unique_seed_rebuilds=len(cache)))
    write(R/'HISTORICAL_PACKET_INVENTORY.json',dict(rows=runrows,canonical_array_sha256=parentdig,serialized_packet_sha256=PACKET,scope='Committed finished933–956 receipts only;957/958 in-progress files not read. K0 deliberately keeps c0 and therefore has a different inner-array hash. Canonical hashes are not packet-file hashes.',no_fitting=True))
    charge('stage2_historical_certificates_and_packet_inventory',time.monotonic()-t);clock('stage2_historical_checkpoint',certificates=len(certrows),faults=sum(not x['pass_certificate']for x in certrows))
    print('historical certificates',len(certrows),'faults',sum(not x['pass_certificate']for x in certrows),'missing',len(missing),'run inventory',len(runrows))
if __name__=='__main__':run()
