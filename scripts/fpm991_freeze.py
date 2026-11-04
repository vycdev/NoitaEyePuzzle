"""Time wrong-menu calls, price complete grids and write pre-generation freeze."""
from fpm991_common import *
from fpm991_search import batch
from fpm991_models import CATALOG
from fpm991_menu import menus,crib
from fpm991_ladder import SHAPES,ORDER

def main():
    clock('stage3_price_before');ladder=read(R/'LADDER991.json')['rows'];rows=[]
    for j,model in enumerate(ORDER):
        r=next(x for x in ladder if x['model']==model)
        if not r['label'].startswith('P_') or r['label']=='P_NONE':continue
        rung=r['shortest']['rung'];real,decoy=menus(rung)
        p=read(G/'inputs'/f'ladder_{model}.json')[0];indices=sorted(random.Random(991300000+j).sample(range(len(real)),16));ss=[]
        write(R/f'PRICE_INPUT_SEAL_{model}.json',dict(model=model,rung=rung,indices=indices,parent_packet_sha256=sha(G/'inputs'/f'ladder_{model}.json'),before_calls=True))
        for off in range(0,len(indices),2):
            ss+=batch([dict(name=f'price_{model}_{i}',model=model,ct=p['ct'],crib=crib(real[i],rung))for i in indices[off:off+2]])
        write(R/f'PRICE_OUTPUT_SEAL_{model}.json',dict(outputs={s['name']:s['output_sha256']for s in ss},before_grade=True))
        ts=sorted(s['wall_seconds']for s in ss);median=(ts[7]+ts[8])/2;p95=ts[15];estimate=1.25*p95
        gatecalls=4*500+8*251;eyecalls=4*500+len(real)+len(decoy)
        rows.append(dict(model=model,action_keywords=next(x['keys']for x in CATALOG if x['id']==model),action_domains=next(x['domains']for x in CATALOG if x['id']==model),rung=rung,shape=SHAPES[rung],menu_real=len(real),menu_decoy=len(decoy),menu_digest=digest(real),decoy_digest=digest(decoy),median_wrong_seconds=median,p95_wrong_seconds=p95,p95_rule='conservative nearest-rank empirical95percentile of16menu calls',estimate_seconds=estimate,gate_calls=gatecalls,eye_calls=eyecalls,gate_forecast_machine_seconds=gatecalls*estimate+4*60,positive_call_cap_reserve_seconds=240,eye_forecast_machine_seconds=eyecalls*estimate,price_caps=sum(not s['exhaustive']for s in ss),price_keys=sum(s['hits']for s in ss)))
        clock('stage3_price_prior_checkpoint',model=model,median=median,p95=p95)
    write(R/'PRICE991.json',dict(rows=rows,forecast_only=True,per_call_cap_seconds=60))
    f=dict(step=991,build=read(R/'BUILD991.json'),priors=rows,order=ORDER,cap_seconds=60,witness_limit=1000,search='byte-identical988 fallback adapter over unchanged981 engine; free83card naming; full action keyword domains; A27; nine933reset bodies',shapes=SHAPES,menu_rule='P_SW/P_1_25X use existing984 frozen980real2000+decoy200, cropped to passing rung. P_1X deduplicate980opening cribs then944natural cribs in source order, retain first2000(maximum; minimum500); preserve absent prefixes as absent, never infer missing letters; existing200980decoys. This is a consumer of existing menus.',gate_menu_rule='500uniform sampled real entries per plant, hidden uniformly among complete frozen real menu; two nulls per plant each250nonhidden+hidden; all calls use passing rung, sparse944entries retain literal supplied length',source_books=read(R/'FRESHNESS991.json')['gate_books'],seeds=dict(hidden='991400000+1000j+i',source_key='991410000+1000j+i; key seed+1000',gate_menu='991420000+1000j+i',null='991500000+1000j+4i+k',null_menu='991510000+1000j+4i+k',eye_null='991900000+4j+i',eye_null_menu='991910000+1000j+i'),null_law='unchanged981/904/759kernel and detector, protectedhistograms/openings/forks/no-doubles/isomorphspans/borders; synthetic masks additionally protect18plantedcopy pairs and borders; Eye parents detector-only; no replacementseeds',success='>=3of4exhaustive selected plaintexts with>=1007of1027correctcharacters; every residual legalciphertext equivalence certified by independentphysicalencrypter; all9messages re-encrypt exactly; uniqueplaintext requires exacttext. Every wrongentry and nullcall exhaustivezero. Each capped plant fails that planted case; any capped wrong/null control invalidates gate credit. Caps remainUNKNOWN,neverrejections.',selection='lexicographic(keyword,naming)across realmenu candidates; no LM/scoring',seals='all fourplants/eightnullgrids outputsealed before evaluatoranswerread; sameexecutor procedural separation,not OSblindness',stage_limits='gate calls stop by10200awake seconds; Eye calls stop by12900seconds;4h awake/300machine minutes; nextcall requires61sremaining;2numericalworkers; partialgrid uncredited; exactremaining entries in unsubmittedREQUEST_DRAFT_991',eye='best passing rung first then declaredpriororder;4certifiedEye-parentnulls each500seededrealentries BEFORE exactlyONEfrozen realmenu+atleast10percentexistingdecoys; no tuning/restarts; EYE_LOOSE if controlkey, EYE_PARTIAL forcap/uncovered, EYE_CANDIDATE forrealkey, otherwise EYE_EMPTY',packet=read(R/'PINS991.json')['packet_hash_only'],physical984_compatibility='Pinned lfnm984_physical.py hardcodes CL action generator and cannot literally replay these different priors. Task-owned fpm991_984_replay.py preserves its card-position replay and substitutes only the frozen action generator; original file is immutable. Stage1original-chart encrypter and supplied-key unchanged search provide additional independentchecks.',scripts={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('fpm991_*'))if p.is_file()},pins_sha256=sha(R/'PINS991.json'))
    write(R/'FREEZE991.json',f)
    for name,title in [('GATE991.md','Frozen step991 owner gate'),('EYE_RUN991.md','Frozen step991 single Eye menu run per gated prior')]:
        (R/name).write_text('# '+title+'\n\n'+json.dumps(f,indent=2)+'\n')
    clock('stage3_freeze_checkpoint',priors=len(rows))

if __name__=='__main__':main()
