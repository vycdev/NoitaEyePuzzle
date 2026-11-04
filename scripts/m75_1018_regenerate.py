"""Rebuild sealed synthetic puzzle packets without performing key searches."""
from m75_1018_common import *
from m75_1018_plants import make
def main():
    clock('stage5_regeneration_before');assert(R/'PILOT_OUTPUT_SEAL1018.json').exists()
    books=read(R/'POWER_BOOKS1018.json')['books'];rows=[]
    for group in ['BASE','ANCHOR8','ORDER12','AFFINE6']:
        for i,book in enumerate(books):
            p=ROOT/book['path'];assert sha(p)==book['normalized_sha256']
            old=read(G/'answers'/f'P_{group}_{i}.json');ans,ct=make(p.read_text(),book['A'],1018100000+100*book['A']+i,group);ans['book']=book['book']
            strip=lambda x:{k:v for k,v in x.items()if k!='mask_conditioning_seconds'}
            assert strip(ans)==strip(old),(group,i)
            jobs=read(G/'PILOT_JOBS1018.json');matches=[j for j in jobs if j['group']==group and j['plant']==i and j['tag']=='truth'];assert matches and all(j['ct']==ct for j in matches)
            path=G/'regenerated'/f'{group}_{i}.json';write(path,dict(answer=strip(ans),ciphertext=ct))
            rows.append(dict(group=group,plant=i,static_answer_sha256=digest(strip(ans)),ciphertext_sha256=digest(ct),artifact_sha256=sha(path),exact=True))
    write(R/'REGENERATION1018.json',dict(passed=True,packets=rows,bytefields_excluded=['mask_conditioning_seconds'],new_solver_calls=0,seed_replayed=True,source_and_key_laws_unchanged=True))
    clock('stage5_regeneration_done',packets=16,solver_calls=0)
if __name__=='__main__':main()
