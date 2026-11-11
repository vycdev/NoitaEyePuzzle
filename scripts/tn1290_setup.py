"""Rebuild the two exact puzzle paths and regenerate recorded pilot seeds."""
from tn1290_common import *
import html,urllib.request
def body(b):
    # Exact input-only paths in this clone and the source-owning lane.
    for root in (ROOT,Path('/Users/vycdev/code/NoitaEyePuzzle')):
        p=root/b['body']['path']
        if p.exists():
            raw=p.read_bytes();assert sha(raw)==b['body']['sha256'];return raw
    raw=urllib.request.urlopen(urllib.request.Request(b['url'],headers={'User-Agent':'NoitaEyePuzzle synthetic prose replay'}),timeout=30).read()
    (G/'books'/Path(b['raw']['path']).name).write_bytes(raw);s=raw.decode('utf-8-sig')
    if b['language']=='EN':
        lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi
        ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()])if len(v)>200 and len(v.split())>35]
    else:
        ps=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25]
    raw=(json.dumps(ps,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode();assert sha(raw)==b['body']['sha256'],'PUBLIC_BODY_CHANGED';return raw
def main():
    clock('stage0_rebuild',True);files=[]
    specs=[('3eadf6ec0',n)for n in ('tc1245_model','tc1245_sat','tc1245_fold','kc1152_models','tc2_1165_models','rj1224_models')]
    specs += [('9845ec761','rd1256_solver'),('2652ff004','rx1254_soft'),('679f53478','cg1268_exact'),('679f53478','cg1268_fold')]
    for rev,name in specs:
        path='scripts/'+name+'.py';raw=blob(path,rev);dest=G/'frozen'/(name+'.py');dest.write_bytes(raw);files.append(dict(source=path,commit=rev,snapshot=pin(dest)))
    dump('PINS',dict(files=files,original_bytes=True))
    dump('GEOMETRY_PINS',dict(utc=utc(),files=[pin(ROOT/p)for p in ('results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json','results/coreskel3_1225_20261109/SKELETON1225.json')],unchanged_generator='Pinned tc1245_model.plant with the role-specific strictly hash-checked 1266 corpus adapter'))
    cat=read(ROOT/'results/tchorizon_1266_20261110/SOURCES1266.json')
    cat['books']=[b for b in cat['books']if b['role']=='pilot']
    for b in cat['books']:
        dest=G/'books'/Path(b['body']['path']).name;dest.write_bytes(body(b));b['body']=pin(dest)
    dump('SOURCES',cat);model=base();cases=[]
    old=read(ROOT/'results/tclong_1276_20261110/INPUTS.json')['cases']
    for i,lang in enumerate(('EN','FI')):
        seed=1266000030000+i;p,a=plant(model,lang,seed);ip=G/'inputs'/('pilot_'+lang+'.json');write(ip,p)
        c=next(c for c in old if c['group']=='pilot'and c['language']==lang)
        assert pin(ip)['sha256']==c['original_input']['sha256'],'PILOT_SEED_REGENERATION_MISMATCH'
        ap=G/'evaluation'/('pilot_'+lang+'.json');write(ap,a)
        oracle=dict(p,fixed_q=a['q']);write(G/'inputs'/(lang+'83.json'),oracle)
        cases.append(dict(language=lang,seed=seed,input=pin(ip),answer_regenerated=pin(ap),original_input=c['original_input'],exact_match=True))
    dump('INPUTS',dict(cases=cases,retained_answers_read=False))
    dump('PROTOCOL',dict(start_utc=START,hard_seconds=12600,workers=2,min_free_bytes=6*1024**3,synthetic_only=True,eye_access=False,owned=['scripts/tn1290*','generated/tn1290','results/tcnamecore_1290_20261111','notes/TCNAMECORE_20261111.md','notes/pending/step1290_IDEAS_ROWS.md'],input_allowlist=['AGENTS.md','notes/TCROUND_20261110.md','notes/TCCORE_20261110.md','notes/TCPOOL_20261110.md','notes/TCSTALL_20261110.md','notes/TCLONG_20261110.md','notes/TCHYBRID_20261110.md','results/tchorizon_1266_20261110/SOURCES1266.json','results/tclong_1276_20261110/INPUTS.json','results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json','results/coreskel3_1225_20261109/SKELETON1225.json','exact pinned source paths and public body paths in PINS/SOURCES'],stage1=dict(cap=600,backends=['1256','core_narrow'],names=83,text='whole',wrong_names='swap earliest two glyph names',shuffled='shuffle each supplied text row; remove copy assertions',retry='if both FI cap, canonical identity on six witness-never-read actions, independently verify ciphertext first'),stop='No FI certificate after required canonical retry: stop after Stage1'))
    checkpoint('REBUILD',pilot_inputs=2)
    print('REBUILT',flush=True)
if __name__=='__main__':main()
