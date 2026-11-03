"""Audit all standard-law certificates in finished run compact receipts.

Includes synthetic pilot/gate controls and Eye-parent depth/family controls.
Only ciphertext input packets authenticated by historical manifests are read;
answer directories, plaintext/source answers and historical Eye runners are not.
"""
from efrt959_history import ROOTS,tracked,nodes,hashed_generated
from efrt959_nulls import *
from efrt959_port_frame import MAP_GROUPS
def extras():
    out=[]
    for bodies,starts in MAP_GROUPS:
        out.extend((b,starts[i],bodies[j],starts[j],34)for i,b in enumerate(bodies)for j in range(i+1,len(bodies)))
    return out
def run():
    clock('all_historical_certificates_before');t=time.monotonic();records=[];metas={};missing=[];sources=[]
    for step,root in ROOTS.items():
        for p in tracked(root):
            if p.suffix!='.json'or not('NULL'in p.name and'CERT'in p.name):continue
            x=read(p);source=str(p.relative_to(ROOT))
            if isinstance(x,dict)and x.get('label')=='BULK_RECEIPT_MANIFEST':
                q=hashed_generated(root,x)
                if not q:missing.append(dict(path=x['path'],reason='manifest-authenticated historical certificate bulk absent in all clones'));continue
                x=read(q);source=str(q)
            sources.append(dict(path=source,sha256=sha(Path(source)if Path(source).is_absolute()else ROOT/source)))
            for loc,c in nodes(x):
                if isinstance(c,dict)and all(k in c for k in ['seed','parent_sha256','null_sha256']):records.append(dict(step=step,root=root,source=source,field=loc,certificate=c))
        mp=ROOT/'results'/root/'GENERATED_MANIFEST.json'
        if mp.exists():
            x=read(mp)
            if 'full_ignored_manifest'in x:
                q=hashed_generated(root,dict(path=x['full_ignored_manifest'],sha256=x['full_manifest_sha256']))
                if q:x=read(q)
            metas[root]=x
    needed={r['certificate']['parent_sha256']for r in records};parents={};provenance={}
    parent=read(G/'EYE_INPUT.json')['ciphertext'];parents[digest(parent)]=parent;provenance[digest(parent)]=dict(path=str(G/'EYE_INPUT.json'),sha256=sha(G/'EYE_INPUT.json'))
    scanned=0
    for root,meta in metas.items():
        entries=meta.get('files',meta.get('rows',[]))
        if not isinstance(entries,list):continue
        for ent in entries:
            s=ent.get('path','');low=s.lower()
            if not s.endswith('.json')or ent.get('bytes',0)>200000 or 'sha256'not in ent:continue
            if not('/inputs/'in low or 'input'in Path(s).name.lower()):continue
            if any(x in low for x in ['/answers/','/outputs/','standin','truth','private']):continue
            q=hashed_generated(root,ent)
            if not q:continue
            x=read(q);scanned+=1
            if not isinstance(x,dict)or'ciphertext'not in x:continue
            ct=x['ciphertext']
            if not isinstance(ct,list)or len(ct)!=9 or not all(isinstance(b,list)for b in ct):continue
            h=digest(ct)
            if h in needed and h not in parents:parents[h]=ct;provenance[h]=dict(path=str(q),sha256=sha(q))
        if needed<=parents.keys():break
    write(R/'ALL_CERTIFICATES_PARENT_CUSTODY.json',dict(required=len(needed),located=len(needed&parents.keys()),scanned_manifest_inputs=scanned,parents=provenance,missing_parent_hashes=sorted(needed-parents.keys())))
    # Cache independent detectors by ciphertext, and literal seed replay by
    # parent/seed/extra-pair law. Certificates themselves are never trusted.
    hitcache={};replaycache={};rows=[];pairs=extras()
    for idx,r in enumerate(records):
        c=r['certificate'];h=c['parent_sha256'];key=(h,c['seed'],c.get('additional_planted_copy_pairs',0))
        if h not in parents:
            missing.append(dict(source=r['source'],parent_sha256=h,seed=c['seed'],reason='historical ciphertext input absent from committed-manifest input packets in all clones'));continue
        if key not in replaycache:
            pt=parents[h]
            if h not in hitcache:hitcache[h]=independent_blocks(pt)
            ep=pairs if key[2]else()
            if ep:assert len(ep)==key[2],('UNSUPPORTED_PLANTED_COPY_LAW',key)
            null,cert=generate(pt,c['seed'],hits=hitcache[h],extra_pairs=ep);replaycache[key]=cert
        cert=replaycache[key];bad=[]
        for k in ['parent_sha256','null_sha256','permutation','info','mask_sha256','fixed_sha256','mask_positions','fixed_positions','changed_positions','protected_spans','blocks']:
            if k in c and c[k]!=cert[k]:bad.append(k)
        if cert['label']!='NULL_CERTIFIED':bad.extend(k for k,v in cert['checks'].items()if not v)
        rows.append(dict(step=954 if r['step']==9540 else r['step'],source=r['source'],field=r['field'],seed=c['seed'],parent_sha256=h,null_sha256=cert['null_sha256'],pass_certificate=not bad,bad_fields=bad,changed=cert['changed_positions'],free_changed_fraction=cert['nonpreserved_change_fraction']))
        if idx%100==0:
            write(G/'ALL_CERT_PROGRESS.json',dict(done=idx,total=len(records),parents_checked=len(hitcache),failures=sum(not z['pass_certificate']for z in rows),utc=utc()))
            print('certificates',idx,'/',len(records),'parents',len(hitcache),flush=True)
            clock('all_certificate_checkpoint',done=idx,total=len(records))
    label='NULL_BUILDER_FAULT'if any(not z['pass_certificate']for z in rows)else'INCOMPLETE'if missing else'NULLS_SOUND'
    write(R/'ALL_HISTORICAL_CERTIFICATES.json',dict(label=label,records=len(records),checked=len(rows),unique_seed_replays=len(replaycache),unique_parents=len(hitcache),rows=rows,missing=missing,sources=sources,scope='All standard null_sha256/parent_sha256/seed certificates in compact NULL_CERTIFICATE receipts of finished933–956 run packages, including512 family nulls,128 depth nulls and synthetic pilot/gate/power controls. Differently shaped933,944,950/951 receipts are separately checked in HISTORICAL_NULL_AUDIT and NULL_MASK_EXTENSIONS.'))
    charge('all_historical_standard_certificates',time.monotonic()-t);clock('all_historical_certificates_checkpoint',label=label,checked=len(rows),missing=len(missing));print(label,len(rows),'checked;',len(missing),'missing')
if __name__=='__main__':run()
