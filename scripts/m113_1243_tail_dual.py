"""Expanded-hypothesis companion admission for every fresh tail variant."""
from m113_1243_dtail_models import *
import m113_1243_dmodels as dm
import m113_1243_creadability as cr
import m113_1243_dreadability as dr
import m113_1243_dengine as de
from m113_1243_dadmission import faulty
from m113_1243_dbatch import batch
defs(ROOT/'scripts/m113_1243_ctail.py',{'serialize'},globals())
CANON=R.parent/'canonical';CG=G.parent/'canonical'
def main(j,freeze_only=False):
    setup();clock('expanded_tail'+str(j)+'_freeze');disk('expanded_tail'+str(j));cf=read(CANON/('TAIL'+str(j)+'_FREEZE1243.json'));d=cf['design'];code=d['recipe'];family=code%12;expanded=dict(d,name='X_'+d['name'],hypothesis='CLEANROOM25',checks=checks(code),source_capacity=len(data_cells(code))-checks(code));seed=1243171000000+j*100000
    receipt=dict(utc=utc(),design=expanded,canonical_freeze=pin(CANON/('TAIL'+str(j)+'_FREEZE1243.json')),source='Same reserved development books, independent new source/key/header substreams;200naturalpayloadpackets. No new Eye data.',seed=seed,rule='200/200own25window/expandedmask/fullphysical/labelcontrols and200prefix+200copyfaultdeaths; additionally all18originalS3facts must hold in200/200foradmission. Failure is source-construction-specific, no family exclusion or gate/actual eligibility.',framing='S3tail263characters;expandedtail197characters for the present uncheckedparent. Derive exact capacity from serializedcells and declaredchecks.',A27='Report20canonicaladmissionplaintexts and20independent random strings at the actualsource length, unchanged scorer. Retrospective framing diagnostic for alreadygeneratedcanonicaltail0; no threshold or grade changes. Futurevariantsuse same rule. Expandedfailures receive report-only framing if useful.',code=[pin(Path(__file__)),pin(ROOT/'scripts/m113_1243_dtail_models.py')],before_expanded_plants=True)
    frozen=R/('TAIL'+str(j)+'_DUAL_FREEZE1243.json')
    if frozen.exists():
        old=read(frozen);assert old['design']['recipe']==code and old['design']['count']==d['count'];pushed('TAIL'+str(j)+'_DUAL_FREEZE1243')
    else:dump('TAIL'+str(j)+'_DUAL_FREEZE1243',receipt);checkpoint('tail'+str(j)+' expanded companion freeze before fresh companion plants')
    if freeze_only:return
    # Generic native kernel has the same serialized hash-list interface.
    shutil.copyfile(G/'decoder',G/'tail_decoder_core');(G/'tail_decoder_core').chmod(0o755)
    rr=[];known=0;examples=[];dr.prepare()
    for i in range(200):
        if dt.datetime.now(dt.timezone.utc)>=STOP:break
        s=seed+i;ct,meta=header(s);p,prov=dr.natural(('EN','FI')[i%2],(i//2)%2,'development',len(data_cells(code))-checks(code),s);key=random.Random(str(s)+':key').randrange(d['count']);ct=encode(code,key,p,ct);q=decode(code,key,ct);assert q['status']=='LEGAL'and q['plaintext']==p and encode(code,key,q['plaintext'],ct)==ct;assert rootR(ct)['status']==rootS3(ct)['status']=='SURVIVES';a,b=faulty(ct);assert rootR(a)['status']==rootS3(b)['status']=='REJECTS';perm=random.Random(str(s)+':labels').sample(range(83),83);assert rootS3([[perm[g]for g in row]for row in ct])['status']=='SURVIVES';fact=dm.actual_S3(ct);known+=fact['status']=='SURVIVES'
        if fact['status']!='SURVIVES'and len(examples)<4:examples.append(dict(case=s,certificate=fact))
        rr.append(dict(seed=s,key=key,source=prov,header=meta,plaintext=p,ct=ct))
    panel=G/'answers'/('TAIL'+str(j)+'_dual_admission.json');write(panel,rr)
    oracles=[]
    if len(rr)==200:
        for z in range(4):
            s=seed+1000+z;ct,_=header(s);rng=random.Random(str(s)+':oracle');p=[rng.randrange(27)for _ in range(len(data_cells(code))-checks(code))];key=rng.randrange(64);ct=encode(code,key,p,ct);small=dict(expanded,count=64,first=0);rec=batch(small,[('oracle'+str(z),ct)],'DUAL_TAIL'+str(j),serialize)[0];expected=[dict(key=k,plaintext=q['plaintext'])for k in range(64)if(q:=decode(code,k,ct))['status']=='LEGAL'];assert rec['status']=='COMPLETE'and read(ROOT/rec['output']['path'])['legal']==expected;oracles.append(rec)
    dump('TAIL'+str(j)+'_DUAL_ADMISSION1243',dict(utc=utc(),design=expanded,positives=len(rr),own_roots=len(rr),full_reencryptions=len(rr),prefix_fault_deaths=len(rr),copy_fault_deaths=len(rr),label_conjugation_pass=len(rr),actual_S3_survive=known,admitted=len(rr)==200 and known==200,examples=examples,panel=pin(panel),independent_complete64key_oracles=oracles,no_actual_calls=True,blocker=None if len(rr)==200 else'HARD_RESEARCH_CUTOFF'));checkpoint('tail'+str(j)+' expanded positive fault controls and originalS3test')
    # Canonical plaintext framing is independent of its reader key and public field.
    cases=read(CG/'answers'/('TAIL'+str(j)+'_admission.json'));cr.prepare();fs=[]
    for i,c in enumerate(cases[:20]):
        p=c['plaintext'];rng=random.Random(str(c['seed'])+':A27framing');null=[rng.randrange(27)for _ in p];fs.append(dict(case=c['seed'],language=('EN','FI')[i%2],A27=cr.score(p),random_A27=cr.score(null)))
    out=dict(utc=utc(),n=len(fs),source_characters=len(cases[0]['plaintext']),generator_accepted=sum(x['A27']['accepted_v3']for x in fs),random_accepted=sum(x['random_A27']['accepted_v3']for x in fs),rows=fs,unchanged_thresholds=True,role='Development-only report; no gate selection, score pruning or change to manual null-review rule.');write(CANON/('TAIL'+str(j)+'_FRAMING1243.json'),out);checkpoint('tail'+str(j)+' unchanged A27framing diagnostic and dual admission receipts');print('DUAL_TAIL_DONE',j,'EXPANDED_S3',known,'CANON_A27',out['generator_accepted'],out['random_accepted'],flush=True)
if __name__=='__main__':main(int(sys.argv[2]),True)if sys.argv[1]=='freeze'else main(int(sys.argv[1]))
