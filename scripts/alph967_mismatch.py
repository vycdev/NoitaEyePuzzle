from alph967_common import *
from alph967_models import *
from alph967_source import packet,provenance
from alph967_search import solve
from alph967_nulls import null904
from alph967_nullcheck import certcheck
def main():
 fresh='--fresh-power' in sys.argv;tag='MISMATCH_FRESH'if fresh else'MISMATCH'
 clock('stage1_before_'+tag.lower());menu=read(R/'ALPHABET_MENU.json');book=read(R/'SOURCE_FREEZE.json')['chosen']['English'][0];rows=[];certs=[];seals=[]
 if fresh:
  menu['mismatch'].update(source_seed=967700000,key_seed=967710000,null_seed=967720000,verdict='MIMICS_DEATH iff strictly more than half all declared body comparisons BOTH end before full body length AND fall within four-null min..max. Full-length null-preserved bodies never count as early death. Otherwise MISMATCH_TOLERANT.')
 freeze=dict(protocol=menu['mismatch'],book=book,source_sha256=sha(R/'SOURCES.json'),files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('alph967_*'))if p.is_file()},binary_sha256=sha(G/'census967.dylib'),null_binary_sha256=sha(G/'null967.dylib'),before_study_generation=True)
 write(R/f'{tag}_FREEZE.json',freeze)
 for j,m in enumerate(menu['mismatch']['machines']):
  for d,(plantalpha,searchalpha)in enumerate(menu['mismatch']['directions']):
   for i in range(2):
    base=1000*j+100*d+i;key=drawkey(m,menu['mismatch']['key_seed']+base);src=packet(m,plantalpha,book,menu['mismatch']['source_seed']+base,key);assert provenance(src)>0;ct=encode(m,key,src['plaintext'],plantalpha);validate_framing(ct);assert all(a!=b for row in ct for a,b in zip(row,row[1:]));assert decode(m,key,ct,plantalpha)==src['plaintext']
    name=f'{tag}_{j}_{d}_{i}';write(G/'answers'/f'{name}.json',dict(key=key,source=src));inp=dict(model=m,alphabet=searchalpha,ciphertext=ct);write(G/'inputs'/f'{name}.json',inp)
    # Matched correct-alphabet baseline is a control, not a recovery gate.
    correct=solve(dict(model=m,alphabet=plantalpha,ciphertext=ct));assert correct['status']=='EXHAUSTIVE'and correct['depths']==L
    out=solve(inp);write(G/'outputs'/f'{name}.json',out);nulls=[]
    for k in range(4):
     seed=menu['mismatch']['null_seed']+4000*j+400*d+4*i+k;null,cert=null904(ct,seed,src['pairs']);assert null is not None,cert;certcheck(ct,null,cert,src['pairs']);certs.append(dict(label=name,index=k,certificate=cert));npkt=dict(model=m,alphabet=searchalpha,ciphertext=null);no=solve(npkt);path=G/'outputs'/f'{name}_N{k}.json';write(path,no);write(G/'inputs'/f'{name}_N{k}.json',npkt);seals.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)));nulls.append(dict(seed=seed,legal=no['legal'],depths=no['depths']))
    mn=[min(n['depths'][b]for n in nulls)for b in range(9)];mx=[max(n['depths'][b]for n in nulls)for b in range(9)];inside=[mn[b]<=out['depths'][b]<=mx[b]for b in range(9)];above=[out['depths'][b]>mx[b]for b in range(9)]
    rows.append(dict(model=m,plant_alphabet=plantalpha,search_alphabet=searchalpha,case=i,legal=out['legal'],depths=out['depths'],correct_alphabet_legal=correct['legal'],correct_alphabet_depths=correct['depths'],null_min=mn,null_max=mx,nulls=nulls,within_null_range=inside,above_every_null=above));seals.append(dict(path=str((G/'outputs'/f'{name}.json').relative_to(ROOT)),sha256=sha(G/'outputs'/f'{name}.json')))
    write(R/f'{tag}_CHECKPOINT.json',dict(rows=rows));clock(tag.lower()+'_case_checkpoint',model=m,direction=d,case=i)
 total=9*len(rows);inside=sum(sum(r['within_null_range'])for r in rows);deaths=sum(sum(v and r['depths'][b]<L[b]for b,v in enumerate(r['within_null_range']))for r in rows);above=sum(sum(r['above_every_null'])for r in rows);verdict='ALPHABET_MISMATCH_MIMICS_DEATH'if(deaths if fresh else inside)>total/2 else'MISMATCH_TOLERANT'
 path=R/'MISMATCH.json'
 if fresh:write(R/'MISMATCH_ORIGINAL_UNCREDITED.json',read(path))
 write(path,dict(verdict=verdict,body_comparisons=total,within_null_depth_range=inside,early_death_within_null_depth_range=deaths,above_every_null=above,rows=rows,scope='Eight cumulative machines only; nested A26/A27 legality need not transfer to keyword/deck families.',stage2_limit=4 if verdict=='MISMATCH_TOLERANT'else None,fresh_corrected_power=fresh));write(R/f'{tag}_NULL_CERTIFICATES.json',dict(rows=certs));write(R/f'{tag}_OUTPUT_SEAL.json',dict(rows=seals));clock('stage1_mismatch_checkpoint',verdict=verdict,within=inside,early_deaths=deaths,total=total)
if __name__=='__main__':stage('mismatch',main)
