from alph969_common import *
from alph969_source import packet,provenance
from alph969_ring import *
from alph969_nulls import null904
from alph969_nullcheck import certcheck

def main():
 clock('stage1_mismatch_before');book=read(R/'SOURCES.json')['chosen']['English'][0];rows=[];certs=[];seals=[]
 freeze=dict(before_generation=True,statistic='MISMATCH_FRESH_FREEZE from967: MIMICS_DEATH iff strictly more than half of all declared body comparisons BOTH end before full length AND lie inside four matched-null min..max; full-length bodies never count as death.',machines=RING,directions=[['A26','A27'],['A27','A26']],cases_per_direction=2,source_seed=969800000,key_seed=969810000,null_seed=969820000,book=book,source_sha256=sha(R/'SOURCES.json'),files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('alph969_*'))if p.is_file()},binary_sha256=sha(G/'ring969.dylib'),null_binary_sha256=sha(G/'null969.dylib'))
 write(R/'MISMATCH_M62_FREEZE.json',freeze)
 for j,m in enumerate(RING):
  for d,(plantalpha,searchalpha)in enumerate(freeze['directions']):
   for i in range(2):
    base=1000*j+100*d+i;A=len(ALPH[plantalpha]);key=drawkey(m,A,969810000+base);src=packet(plantalpha,book,969800000+base);provenance(src);ct=encode(m,A,key,src['plaintext']);validate_framing(ct);assert physical(m,A,key,src['plaintext'])==ct
    name=f'MISMATCH_FRESH_{m}_{d}_{i}';write(G/'answers'/f'{name}.json',dict(key=key,source=src));inp=dict(model=m,alphabet=searchalpha,ciphertext=ct);write(G/'inputs'/f'{name}.json',inp);baseline=solve(dict(model=m,alphabet=plantalpha,ciphertext=ct));assert baseline['status']=='EXHAUSTIVE'and baseline['depths']==L;out=solve(inp);write(G/'outputs'/f'{name}.json',out);nulls=[]
    for k in range(4):
     seed=969820000+4000*j+400*d+4*i+k;null,cert=null904(ct,seed,src['pairs']);assert null is not None,cert;certcheck(ct,null,cert,src['pairs']);certs.append(dict(name=name,index=k,certificate=cert));npkt=dict(model=m,alphabet=searchalpha,ciphertext=null);no=solve(npkt);p=G/'outputs'/f'{name}_N{k}.json';write(p,no);write(G/'inputs'/f'{name}_N{k}.json',npkt);nulls.append(dict(seed=seed,legal=len(no['hits']),depths=no['depths']));seals.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
    mn=[min(n['depths'][b]for n in nulls)for b in range(9)];mx=[max(n['depths'][b]for n in nulls)for b in range(9)];inside=[mn[b]<=out['depths'][b]<=mx[b]for b in range(9)];death=[inside[b]and out['depths'][b]<L[b]for b in range(9)]
    rows.append(dict(model=m,plant_alphabet=plantalpha,search_alphabet=searchalpha,case=i,legal=len(out['hits']),depths=out['depths'],correct_alphabet_legal=len(baseline['hits']),correct_alphabet_depths=baseline['depths'],null_min=mn,null_max=mx,nulls=nulls,within_null_range=inside,early_death_within_null_range=death));p=G/'outputs'/f'{name}.json';seals.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)));write(R/'MISMATCH_M62_CHECKPOINT.json',dict(rows=rows));clock('mismatch_case_checkpoint',model=m,direction=d,case=i)
 total=9*len(rows);deaths=sum(sum(r['early_death_within_null_range'])for r in rows);write(R/'MISMATCH_M62.json',dict(label='ALPHABET_MISMATCH_MIMICS_DEATH'if deaths>total/2 else'MISMATCH_TOLERANT',body_comparisons=total,early_death_within_null_depth_range=deaths,rows=rows,scope='Four alphabet-dependent M62 keyword rings; synthetic diagnostic only. No family exclusion or Eye-key fit.'))
 write(R/'MISMATCH_M62_NULL_CERTIFICATES.json',dict(rows=certs));write(R/'MISMATCH_M62_OUTPUT_SEAL.json',dict(rows=seals));clock('stage1_mismatch_checkpoint',deaths=deaths,total=total)
if __name__=='__main__':stage('mismatch',main)
