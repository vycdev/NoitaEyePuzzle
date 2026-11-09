"""Paired language-ordering replay of the known-prefix ladder; no gate credit."""
from m111_1233_late_models import *
import m111_1233_language_native as native
from m111_1233_bridge_admission import shuffle
from m111_1233_readability import features
PREFIX_INPUTS={};ORIGINAL_EXPORT=native.export
def export_prefix(d,ct,path,cap,supplied=None):
    assert supplied is None;schema=ORIGINAL_EXPORT(d,ct,path,cap);owner,ids=schema;tokens=path.read_text().split();assert int(tokens[13])==0 and all(x=='-1'for x in tokens[16:99]);initial=99;trace=PREFIX_INPUTS[path.parent.name]
    for b,row in enumerate(trace):
        for t,v in enumerate(row):
            j=initial+ids[owner[b,t]]
            if tokens[j]!='-1':assert int(tokens[j])==v
            tokens[j]=str(v)
    path.write_text(' '.join(tokens)+'\n');return schema
def freeze():
    setup();clock('language_prefix_oracle_freeze');pushed('LANGUAGE_MAIN_FREEZE1233');pushed('PREFIX_ORACLE1233');d=next(d for d in late_designs()if d['name']=='LATE_S3_KLEIN0_ENDING1')
    dump('LANGUAGE_PREFIX_ORACLE_FREEZE1233',dict(utc=utc(),model=d,code=pin(Path(__file__)),binary=pin(G/'language_solver'),rungs=[0,2,5,9,20,49],plants=4,nulls=2,plant_seeds=[1233005450000+j for j in range(4)],null_seeds=[1233005460000+j for j in range(2)],pairing='Exact seed replays of the four baseline plants and two protected-shuffle nulls, paired across both algorithms and all rungs. Baseline answers already evaluated; no blind-recovery claim, no fresh-case or independent-case count.',input='Onlydeclaredfirstm latentcharactersofeachbodyaresupplied. Before49theinnertransformisidentity,sotheseareknownplaintextprefixes. No sigmaorotherplaintextisserialized. Allremaininganswersevaluatedonlyafterall36outputsaresealed.',budget=30,workers=2,baseline=pin(R/'PREFIX_ORACLE1233.json'),table=pin(G/'lm27.npy'),authority='Syntheticcomponentdiagnosticonly;suppliedprefixesarenotavailableontheEye. ZEROownergateoractual-runpermission,regardlessofaccuracy.',wait='Runonlyafterallprimarynativechildrenarereaped;atmost2single-threadnumericalworkers.'))
    checkpoint('stage5 freeze paired known-prefix power ladder without gate credit')
def main():
    setup();pushed('LANGUAGE_PREFIX_ORACLE_FREEZE1233');clock('language_prefix_oracle_start');active={}
    for s in(R/'CHILDREN1233.jsonl').read_text().splitlines():
        r=json.loads(s)
        if r['action']=='launch':active[r['pid']]=r
        else:active.pop(r['pid'],None)
    assert not active,'PRIMARY_WORKERS_STILL_ACTIVE';spec=read(R/'LANGUAGE_PREFIX_ORACLE_FREEZE1233.json');d=spec['model'];base=[]
    for j,seed in enumerate(spec['plant_seeds']+spec['null_seeds']):
        p=late_source(d,seed);ct=bridge_encode(d,p['sigma'],p['latent']);kind='plant'if j<4 else'shuffle'
        if kind=='shuffle':ct,_=shuffle(ct,seed)
        ap=G/'evaluator'/('language_oracle_truth_'+str(j)+'.json');write(ap,p);base.append(dict(ct=ct,answer=pin(ap),trace=p['latent'],kind=kind))
    native.export=export_prefix;cases=[]
    for rung in spec['rungs']:
        for start in range(0,6,2):
            entries=[];meta=[]
            for j in range(start,start+2):
                label='language_prefix_oracle_'+str(rung)+'_'+str(j);trace=[row[:rung]for row in base[j]['trace']];PREFIX_INPUTS[label]=trace;ip=G/'inputs'/(label+'.json');write(ip,dict(ct=base[j]['ct'],supplied_prefix=trace,model=d));entries.append(dict(model=d,ct=base[j]['ct'],label=label));meta.append(dict(label=label,rung=rung,case=j,kind=base[j]['kind'],answer=base[j]['answer'],input=pin(ip)))
            rr=native.batch(entries,30)
            for c,r in zip(meta,rr):
                op=G/'outputs'/(c['label']+'.json');write(op,r);c['output']=pin(op);cases.append(c)
    dump('LANGUAGE_PREFIX_ORACLE_SEAL1233',dict(utc=utc(),cases=cases));checkpoint('stage5 all known-prefix outputs sealed before remaining answers');rows=[]
    for c in cases:
        r=read(ROOT/c['output']['path']);correct=0;valid=False;f=None
        if r['status']=='SAT':
            a=read(ROOT/c['answer']['path']);ct=read(ROOT/c['input']['path'])['ct'];assert native.source_legal(d,r['latent'])and late_replay(d,0,r['sigma'],r['plaintext'])==ct;valid=True;correct=sum(x==y for p,q in zip(a['plaintext'],r['plaintext'])for x,y in zip(p,q));f=features(r['plaintext'])
        rows.append({k:c[k]for k in('rung','case','kind')}|dict(status=r['status'],correct=correct,success=valid and correct>=1007,valid=valid,readable=bool(f and f['accepted_v3']),nodes=r.get('nodes',0),max_depth=r.get('max_depth'),native_seconds=r.get('native_seconds',0)))
    summary=[]
    for rung in spec['rungs']:
        subset=[r for r in rows if r['rung']==rung];summary.append(dict(rung=rung,plants_at98=sum(r['success']for r in subset if r['kind']=='plant'),plant_count=4,readable_nulls=sum(r['readable']for r in subset if r['kind']!='plant'),statuses=dict(collections.Counter(r['status']for r in subset))))
    dump('LANGUAGE_PREFIX_ORACLE1233',dict(utc=utc(),rows=rows,summary=summary,owner_gate_credit=0,actual_input_reads=0));checkpoint('stage5 known-prefix component grades complete');print('LANGUAGE_PREFIX_ORACLE',summary,flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
