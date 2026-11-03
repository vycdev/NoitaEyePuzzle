"""Additional literal-mask variants found in the historical receipt inventory.

Audits944 fixed64 and950 keep-c0 laws, without calling their runners or touching
their outputs. Historical compact packets are read only via committed manifests.
"""
from efrt959_nulls import *
from efrt959_history import hashed_generated
def extendable_permutation(parent,null,hits,fixed):
    mask,_=masks(parent,hits);a=sum(parent,[]);b=sum(null,[]);f={};rev={}
    pairs=[(a[p],b[p])for p in range(1027)if mask[p]]+[(a[p],a[p])for p in range(1027)if fixed[p]]
    for x,y in pairs:
        assert x not in f or f[x]==y;assert y not in rev or rev[y]==x
        f[x]=y;rev[y]=x
    for x,y in zip([x for x in range(83)if x not in f],[y for y in range(83)if y not in rev]):f[x]=y
    return [f[x]for x in range(83)]
def full_framed_original():
    root='framing_variants_20261103';meta=read(ROOT/'results'/root/'GENERATED_MANIFEST.json')
    ent=next(z for z in meta['files']if z['path']=='generated/eye/RAW_FRAMED.json')
    q=hashed_generated(root,ent);assert q
    return read(q)['keep0'],dict(path=str(q),sha256=sha(q))
def custom_masks(parent,hits,kind,original=None):
    mask,fixed=masks(parent,hits);full=[]
    if kind=='fixed64':
        for b in range(9):fixed[OFF[b]:OFF[b]+64]=[1]*64
    else:
        full=independent_blocks(original)
        for h in full:
            for b,s,e in[(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])]:
                for t in range(max(1,s-1),min(LENGTHS[b]+1,e+1)):fixed[OFF[b]+t-1]=1
    return mask,fixed,full
def check(parent,null,kind,hits,original=None,perm=None):
    mask,fixed,full=custom_masks(parent,hits,kind,original)
    base=[r[1:]for r in null]if kind=='keep0'else null
    perm=extendable_permutation(parent,base,hits,fixed)if perm is None else perm
    cert=certificate(parent,base,perm,hits);a=sum(parent,[]);b=sum(base,[])
    extra=dict(extra_fixed_values=all(not f or a[p]==b[p]for p,f in enumerate(fixed)))
    if kind=='fixed64':extra['first64_values']=all(x[:64]==y[:64]for x,y in zip(parent,base))
    else:extra.update(c0_values=all(x[0]==y[0]for x,y in zip(original,null)),
      full_lengths=list(map(len,original))==list(map(len,null)),
      full_no_doubles=all(x!=y for row in null for x,y in zip(row,row[1:])),
      full_histograms=all(collections.Counter(x)==collections.Counter(y)for x,y in zip(original,null)),
      full_blocks_and_borders_literal=all(null[b][max(0,s-1):min(len(null[b]),e+1)]==original[b][max(0,s-1):min(len(null[b]),e+1)]for h in full for b,s,e in[(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])]))
    free=[p for p in range(1027)if not mask[p]and not fixed[p]];changed=sum(a[p]!=b[p]for p in free)
    extra['nonpreserved_change_fraction']=changed/max(1,len(free));extra['nontrivial_share']=changed>=max(1,len(free)//10)
    ok=cert['label']=='NULL_CERTIFIED'and all(v for k,v in extra.items()if k!='nonpreserved_change_fraction')
    return dict(kind=kind,pass_certificate=ok,changed=cert['changed_positions'],combined_fixed_positions=sum(fixed),free_positions=len(free),full_framed_blocks=len(full),**extra)
def run():
    clock('stage2_extensions_before');t=time.monotonic();parent=read(G/'EYE_INPUT.json')['ciphertext'];hits=independent_blocks(parent);original,provenance=full_framed_original();assert [r[1:]for r in original]==parent
    fresh=[]
    for kind in ['fixed64','keep0']:
        mask,fixed,full=custom_masks(parent,hits,kind,original)
        for i in range(16):
            seed=959900000+i;out=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
            rc=library().null759(arr(sum(parent,[])),arr(mask),arr(fixed),arr(OFF),arr(LENGTHS),seed,out,perm,info);assert rc==0
            null=[list(out[o:o+n])for o,n in zip(OFF,LENGTHS)]
            if kind=='keep0':null=[[original[b][0]]+r for b,r in enumerate(null)]
            cert=check(parent,null,kind,hits,original,list(perm));assert cert['pass_certificate'],cert
            fresh.append(dict(seed=seed,null_sha256=digest(null),**cert))
    #944's eight compact certificates were not in the ordinary null_sha256 schema.
    historical=[];root='form_templates_20261102';rows=read(ROOT/'results'/root/'EYE_DECOYS.json')['rows'];meta=read(ROOT/'results'/root/'GENERATED_MANIFEST.json')
    for row in rows:
        stem=f'eye_decoy_{row["A"]}_{row["i"]}.json';ent=next(e for e in meta['files']if Path(e['path']).name==stem)
        q=hashed_generated(root,ent);assert q,('MISSING_HISTORICAL_RECEIPT',stem)
        packet=read(q);null=packet['ciphertext'];cert=check(parent,null,'fixed64',hits);c=row['certificate']
        assert cert['pass_certificate']and digest(null)==c['ciphertext_sha256']and cert['changed']==c['changed']
        assert sha(q)==row['input_sha256']
        historical.append(dict(step=944,seed=row['seed'],path=str(q),input_sha256=sha(q),**cert))
    write(R/'NULL_MASK_EXTENSIONS.json',dict(label='NULLS_SOUND',fresh=fresh,historical=historical,original_c0_provenance=provenance,scope='Additional same-kernel mask variants:944 first64 literally fixed;950 full-c0 detector blocks/borders literally fixed in addition to base law. All950/951 historical packets were already covered by HISTORICAL_NULL_AUDIT.'))
    charge('stage2_extended_masks_32_fresh_and_8_historical',time.monotonic()-t);clock('stage2_extensions_checkpoint',label='NULLS_SOUND')
    print('NULLS_SOUND;32additional fresh;8historical944 certificates')
if __name__=='__main__':run()
