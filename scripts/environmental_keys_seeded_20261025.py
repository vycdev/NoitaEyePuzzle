"""Artwork-derived numeric seeds in the already frozen2268-cell deck menu."""
import argparse, collections, csv, json, shutil, subprocess, sys, time
from pathlib import Path
import environmental_keys_20261025 as t
import rng_seeded_decks_20261024 as prior
OLD=t.ROOT/'results/rng_seeded_decks_20261024';OG=OLD/'generated';EXE=t.GEN/'seeded.exe'
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
def guard():assert time.time()<t.DEADLINE.timestamp()-900,'research cutoff leaves15min for delivery'
def key(j):return tuple(j.get(k,0) for k in ['k','v','fam','A','timing','partition','frame','x','y'])
def cells():
    rows=json.loads((OG/'FINAL_PLAN.json').read_bytes())['jobs'];groups=collections.defaultdict(list)
    for j in rows:groups[key(j)].append(j)
    assert len(groups)==2268
    return list(groups.values())
def controls():
    t.clock('seeded deck published/source controls before Eye access');guard()
    meta=json.loads((OLD/'COMPILE_e79bb8cc4653_review_seeded_classes.json').read_bytes());source=t.ROOT/meta['source']['path'];binary=t.ROOT/meta['executable']['path']
    assert t.sha(source.read_bytes())==meta['source']['sha256'] and t.sha(binary.read_bytes())==meta['executable']['sha256']
    assert t.sha((OG/'banks.bin').read_bytes())==json.loads((OLD/'BANKS.json').read_bytes())['binary']['sha256']
    assert t.sha((OG/'triple_index.bin').read_bytes())==json.loads((OLD/'INDEX.json').read_bytes())['file']['sha256']
    shutil.copyfile(binary,EXE)
    r=subprocess.run([str(EXE),'selftest'],cwd=t.ROOT,capture_output=True,text=True,timeout=30,check=True);print(r.stdout,flush=True)
    # Only RNG/vector routines of the old Python module are called; its controller,
    # power requests, network and target entry points are never called.
    streams=sorted({(g[0]['k'],g[0]['v'],g[0].get('x',0),g[0].get('y',0)) for g in cells()});seeds=[r['seed'] for r in t.load('generated/SEEDS.json')['entries']];probes=[seeds[0],seeds[len(seeds)//2],seeds[-1]];vectors=0
    for k,v,x,y in streams:
        guard()
        for seed in probes:
            expected=prior.Oracle(k,seed,x,y).shuffle(range(83),v);r=subprocess.run([str(EXE),'vectors',str(k),str(seed),str(v),str(x),str(y)],cwd=t.ROOT,capture_output=True,text=True,timeout=10,check=True);assert json.loads(r.stdout)==expected,(k,v,x,y,seed);vectors+=1
    calibrations=[]
    for k,x,y in [(k,0,0) for k in range(7)]+[(5,53296,16960)]:
        for frame in [0,1]:
            guard();prefix=t.GEN/f'SEED_CONTROL_k{k}_x{x}_f{frame}';cmd=[str(EXE),'calibrate','--kind',str(k),'--frame',str(frame),'--x',str(x),'--y',str(y),'--banks',str(OG/'banks.bin'),'--out',str(prefix),'--seconds','180']
            subprocess.run(cmd,cwd=t.ROOT,capture_output=True,text=True,timeout=185,check=True);rec=json.loads(prefix.with_suffix('.json').read_bytes());assert rec['fixtures']==rec['planted_seed_recovered'] and rec['capped_fixtures']==0;calibrations.append(dict(x=x,y=y,frame=frame,**rec));print('SEED CONTROL',k,x,frame,rec['fixtures'],'PASS',flush=True)
    for k in range(7):
        guard();prefix=t.GEN/f'SEED_CLASS_CONTROL_k{k}';subprocess.run([str(EXE),'calibrate','--kind',str(k),'--partition','4','--out',str(prefix),'--seconds','60'],cwd=t.ROOT,capture_output=True,text=True,timeout=65,check=True);rec=json.loads(prefix.with_suffix('.json').read_bytes());assert rec['fixtures']==rec['planted_seed_recovered'] and rec['capped_fixtures']==0;calibrations.append(dict(partition=4,**rec))
    t.save('SEEDED_CONTROLS.json',dict(status='PASS',created_utc=t.utc(),executable=t.pin(EXE),source=t.pin(source),published_selftest=r.stdout if False else 'Published MSVC/MT/LuaJIT and native states plus STL comparisons passed.',source_vector_comparisons=vectors,seeds=probes,calibration_rows=calibrations,planted_fixtures=sum(r['fixtures'] for r in calibrations),full_message_roundtrips=sum(r['full_message_roundtrips'] for r in calibrations),original_key_gate_credit=0,scope='Repeat existing public mechanism controls, then independent all83-label shuffle comparisons on three newly derived artwork seeds across every50 frozen stream. These are supplied-key controls, not fresh original-key-gate recovery. No Eye target read.'))
def prepare():
    t.clock('freeze numeric-seed environmental-key menu');guard();assert t.load('SEEDED_CONTROLS.json')['status']=='PASS'
    completion=json.loads((t.ROOT/'results/rng_seeded_decks_finish_20261025/completion/SUMMARY.json').read_bytes());assert completion['combined_complete_cells']==2268 and completion['remaining_caps']==0
    seeds=[r['seed'] for r in t.load('generated/SEEDS.json')['entries']];plans=[];seedlists={};historical=0
    for i,g in enumerate(cells()):
        j=g[0];ranges=[q['hi'] for q in g if not q.get('extra')];bound=max(ranges) if ranges else 0;extra=set()
        for q in g:
            if q.get('extra'):
                path=OG/(f"extra_{q['hi']}.txt" if q.get('seedset','common')=='common' else 'source_world_seed.txt');extra.update(map(int,path.read_text().split()))
        selected=tuple(s for s in seeds if s>=bound and s not in extra);historical+=len(seeds)-len(selected)
        if selected not in seedlists:
            p=t.GEN/f'seeds_new_{len(seedlists):02d}.txt';p.write_text(''.join(str(s)+'\n' for s in selected),encoding='ascii');seedlists[selected]=p
        plans.append(dict(id=i,k=j['k'],v=j['v'],fam=j['fam'],A=j['A'],timing=j['timing'],partition=j['partition'],frame=j['frame'],x=j.get('x',0),y=j.get('y',0),source_seed_count=len(seeds),historical_exact_skips=len(seeds)-len(selected),new_seed_count=len(selected),seed_file=seedlists[selected].relative_to(t.ROOT).as_posix(),old_complete_range=[0,bound],old_extra_count=len(extra)))
    t.save('generated/SEEDED_PLAN.json',plans)
    t.save('SEEDED_PROTOCOL.json',dict(created_utc=t.utc(),cells=len(plans),source_seeds=len(seeds),historical_exact_seed_executions_skipped=historical,new_seed_executions=sum(p['new_seed_count'] for p in plans),new_seed_bank_settings=sum(p['new_seed_count']*(2359 if p['fam']==3 else 1) for p in plans),by_family={str(f):dict(cells=sum(p['fam']==f for p in plans),new_seed_executions=sum(p['new_seed_count'] for p in plans if p['fam']==f)) for f in range(5)},families={'0':'constrained XGAK','1':'shared class, five frozen partitions','2':'in42 cut-conjugate','3':'2359 magician banks, seeded initial deck','4':'unconstrained XGAK'},frames=['body16 cold reset','carry1 c0 metadata'],RNGs=7,stream_variants=50,filter='Unchanged six-opening filter; c1 carry includes header15. Exact per-key state branching,4096-node opening cap, unchanged2s/100000-state/2000000-node merge fallback. Caps UNKNOWN. Full nine-message decode only for survivors.',historical_skip='Every numeric seed already in the fully completed frozen cell range or its literal extra seed sets is skipped, using the retained completion receipt. No old result is counted as new work.',source_plan=t.pin(OG/'FINAL_PLAN.json'),source_completion=t.pin(t.ROOT/'results/rng_seeded_decks_finish_20261025/completion/SUMMARY.json'),banks=t.pin(OG/'banks.bin'),index=t.pin(OG/'triple_index.bin'),gate_credit=0))
    print('SEED PLAN',len(plans),'new seeds',sum(p['new_seed_count'] for p in plans),'new bank trials',sum(p['new_seed_count']*(2359 if p['fam']==3 else 1) for p in plans),flush=True)
def packets():
    p=t.ROOT/'data/derived/messages.json';raw=p.read_bytes();assert t.sha(raw)=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';ms=json.loads(raw)['messages']
    for frame,start in [('body16',16),('carry1',1)]:
        lines=['9']
        for i,n in enumerate(NAMES):
            wire=ms[n]['values'][start:];count=(24 if i in (0,1,2) else 20 if i in (6,7,8) else 0)+(15 if start==1 and i in (0,1,2,6,7,8) else 0);lines.append(f'{len(wire)} {count} '+' '.join(map(str,wire)))
        (t.GEN/('seed_packet_'+frame+'.txt')).write_text('\n'.join(lines)+'\n',encoding='ascii')
def run():
    t.clock('seeded artwork keys target release');guard();assert t.load('SEEDED_CONTROLS.json')['status']=='PASS';packets();rows=[];plans=t.load('generated/SEEDED_PLAN.json');started=time.monotonic()
    for j in plans:
        guard();prefix=t.GEN/f"seed_{j['id']:04d}";cmd=[str(EXE),'run','--kind',str(j['k']),'--variant',str(j['v']),'--family',str(j['fam']),'--alphabet',str(j['A']),'--timing',str(j['timing']),'--partition',str(j['partition']),'--x',str(j['x']),'--y',str(j['y']),'--threads','4','--seconds','120','--packet',str(t.GEN/('seed_packet_'+j['frame']+'.txt')),'--seeds',str(t.ROOT/j['seed_file']),'--out',str(prefix)]
        if j['fam']==3:cmd+=['--banks',str(OG/'banks.bin'),'--index',str(OG/'triple_index.bin')]
        if j['new_seed_count']:
            subprocess.run(cmd,cwd=t.ROOT,capture_output=True,text=True,timeout=min(125,max(1,t.DEADLINE.timestamp()-time.time()-900)),check=True);rec=json.loads(prefix.with_suffix('.json').read_bytes());assert not rec['expired'] and rec['completed_seeds']==j['new_seed_count'];assert rec['seed_bank_trials']==j['new_seed_count']*(2359 if j['fam']==3 else 1)
        else:rec=dict(completed_seeds=0,seed_bank_trials=0,opening_survivors=0,opening_caps=0,all_message_decoders=0,longest_first_opening=0,seconds=0,expired=False)
        row=dict(job=j,receipt=rec);rows.append(row)
        with (t.GEN/'SEEDED_RECEIPTS.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
        if j['id']%50==0 or rec['opening_survivors'] or rec['opening_caps']:print('SEEDED',j['id'],len(plans),'elapsed',round(time.monotonic()-started,1),'hits',rec['opening_survivors'],'caps',rec['opening_caps'],flush=True)
    with (t.OUT/'SEEDED_TRIALS.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow(['cell','rng','shuffle','family','alphabet','timing','partition','frame','x','y','new_seeds','old_seed_skips','new_seed_bank_settings','opening_survivors','opening_caps','all_nine_decoders','max_first_prefix','seconds'])
        for row in rows:
            j=row['job'];r=row['receipt'];w.writerow([j['id'],j['k'],j['v'],j['fam'],j['A'],j['timing'],j['partition'],j['frame'],j['x'],j['y'],r['completed_seeds'],j['historical_exact_skips'],r['seed_bank_trials'],r['opening_survivors'],r['opening_caps'],r['all_message_decoders'],r['longest_first_opening'],r['seconds']])
    t.save('SEEDED_RESULT.json',dict(status='COMPLETE',utc=t.utc(),seconds=time.monotonic()-started,cells=len(rows),new_seed_executions=sum(r['receipt']['completed_seeds'] for r in rows),new_seed_bank_settings=sum(r['receipt']['seed_bank_trials'] for r in rows),opening_survivors=sum(r['receipt']['opening_survivors'] for r in rows),opening_caps=sum(r['receipt']['opening_caps'] for r in rows),all_nine_numeric_decoders=sum(r['receipt']['all_message_decoders'] for r in rows),max_first_prefix=max(r['receipt']['longest_first_opening'] for r in rows),gate_credit=0))
    print('SEED COMPLETE',t.load('SEEDED_RESULT.json'),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['controls','prepare','run']);a=p.parse_args();globals()[a.stage]()
