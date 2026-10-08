"""Prospective full-label-coverage calibration; unchanged unknown-side optimizer."""
import hashlib,json,random,subprocess,importlib.util
from datetime import datetime,timezone
from pathlib import Path
from collections import Counter

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
SEARCH=ROOT/'results/insertion_support_search_v3/search.exe'
SEARCH_CPP=ROOT/'results/insertion_support_search_v3/search.cpp'
SOLVER=ROOT/'results/fixed_insertion_exact_v2/solver.py'
SEEDS=list(range(2026100840,2026100846)); OPT_SEEDS=list(range(2026100850,2026100856))
MS=[20,20,26,26,30,30]; LENS=[98,102,117,101,136,123,118,119]
ALPH='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123'; N=83; K=41

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f: json.dump(obj,f,indent=2); f.write('\n')

def encrypt(deck,k,key,plain):
    d=deck[:]; out=[]
    for ch in plain:
        label=d[key[ch]]; out.append(label); d.pop(key[ch]); d.insert(k,label)
    return out

def main():
    spec=importlib.util.spec_from_file_location('pinned_solver',SOLVER)
    solver=importlib.util.module_from_spec(spec); spec.loader.exec_module(solver)
    # Tiny deterministic synthetic self-check: affine event ranks match planted
    # plaintext ranks when supplied the planted side bits, including one mirror.
    tinydeck=list(range(83)); random.Random(17).shuffle(tinydeck)
    tinykey={'A':19,'B':2,'C':71,'D':44}
    tinybodies=['ABCDABCD','ACBDACBD']; tinyc=[encrypt(tinydeck,K,tinykey,b) for b in tinybodies]
    pivot=tinyc[0][0]; labels=sorted(set(range(83))-{pivot})
    after=tinydeck[:]; p=after.pop(tinykey['A']); after.insert(K,p)
    tb=[int(after.index(label)<K) for label in labels]
    check=[]
    for cb,b in zip(tinyc,tinybodies):
      _,forms=solver.exprs(cb,83)
      for ch,f in zip(b,forms):
        if f is None: continue
        a,co=f; predicted=a+sum(co.get(label,0)*tb[j] for j,label in enumerate(labels))
        assert predicted==tinykey[ch],(ch,predicted,tinykey[ch])
        check.append((predicted,tinykey[ch]))
    assert check
    pins={p.name:sha(p) for p in [Path(__file__),SEARCH_CPP,SOLVER,SEARCH]}
    save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,
      'menu':{'N':N,'k':K,'positive_seeds':SEEDS,'optimizer_seeds':OPT_SEEDS,'inventories':MS,'body_lengths':LENS,'alphabet':ALPH,'deck':'shuffle 0..82 with seeded RNG','ranklist':'[0,82]+sample(1..81,m-2), then shuffle; zip to alphabet prefix','bodies':'eight independently drawn A+uniform alphabet-prefix strings','optimizer':'unchanged v3 binary; unique coefficient rows only','scope':'synthetic prospective full-label-coverage calibration'},
      'tiny_evaluation_selfcheck':{'eligible_events_checked':len(check),'known_rank_matches':len(check),'result':'PASS'}})
    save('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,'search_executable_sha256':sha(SEARCH),'status':'hashes_verified_before_official_control_generation'})
    controls=[]
    for i,seed in enumerate(SEEDS):
      rng=random.Random(seed); deck=list(range(83)); rng.shuffle(deck); m=MS[i]
      ranks=[0,82]+rng.sample(range(1,82),m-2); rng.shuffle(ranks); key=dict(zip(ALPH[:m],ranks))
      bodies=['A'+''.join(rng.choice(ALPH[:m]) for _ in range(n-1)) for n in LENS]
      ciphers=[encrypt(deck,K,key,b) for b in bodies]
      for b,cb in zip(bodies,ciphers): assert cb==encrypt(deck,K,key,b) and len(cb)==len(b)
      coverage=len({x for cb in ciphers for x in cb})
      controls.append({'index':i,'kind':'positive','seed':seed,'m':m,'deck':deck,'key':key,'bodies':bodies,'ciphers':ciphers,'observed_label_coverage':coverage,'full_83_label_coverage':coverage==83})
    assert len(controls)==6 and all(len(c['bodies'])==8 and [len(b) for b in c['bodies']]==LENS for c in controls)
    save('CONTROLS.json',controls)
    prepared=[]
    for c in controls:
      rows=[]
      for cb,b in zip(c['ciphers'],c['bodies']):
        labels,forms=solver.exprs(cb,83)
        for ch,f in zip(b,forms):
          if f is None: continue
          a,co=f; row=[0]*82
          for j,label in enumerate(labels): row[j]=co.get(label,0)
          rows.append((row,ch,a,co,labels))
      unique=list(dict.fromkeys(tuple(x[0]) for x in rows)); idx=controls.index(c)
      inp=OUT/f'case_{idx:02d}.txt'; out=OUT/f'case_{idx:02d}_search.json'
      with inp.open('x',encoding='ascii',newline='\n') as f:
        f.write(f'83 41 {len(unique)}\n'); f.writelines(' '.join(map(str,r))+'\n' for r in unique)
      prepared.append((c,rows,unique,inp,out))
    # All controls, replays, coverages, and compact optimizer inputs predate execution.
    save('PRECOMPUTE.json',{'coverage':[c['observed_label_coverage'] for c in controls],'full_coverage':[c['full_83_label_coverage'] for c in controls],'unique_row_counts':[len(x[2]) for x in prepared],'input_sha256':[sha(x[3]) for x in prepared]})
    selections=[]
    for i,(c,rows,unique,inp,out) in enumerate(prepared):
      if out.exists(): raise RuntimeError('output exists; preserve attempt')
      subprocess.run([str(SEARCH),str(inp),str(OPT_SEEDS[i]),str(out),str(c['m'])],check=True)
      s=json.loads(out.read_text()); bits=s['side_bits']; assert len(bits)==82 and sum(bits)==41 and set(bits)<={0,1}
      selections.append({'index':i,'seed':c['seed'],'optimizer_seed':OPT_SEEDS[i],'bits':bits,'reported_support':s['best_support'],'input_sha256':sha(inp),'output_sha256':sha(out)})
    save('SELECTIONS.json',{'selections':selections,'bits_sha256':[hashlib.sha256(bytes(x['bits'])).hexdigest() for x in selections]})
    verdict=[]
    for (c,rows,unique,inp,out),s in zip(prepared,selections):
      bits=s['bits']; predicted=[]; truth=[]
      for row,ch,a,co,labels in rows:
        predicted.append(a+sum(co.get(label,0)*bits[j] for j,label in enumerate(labels)))
        truth.append(c['key'][ch])
      correct=sum(a==b for a,b in zip(predicted,truth)); mirrored=sum(82-a==b for a,b in zip(predicted,truth))
      deck=c['deck'][:]; p=deck.pop(c['key']['A']); deck.insert(K,p)
      truebits=[int(deck.index(label)<K) for label in range(83) if label!=p]
      sidecorrect=sum(a==b for a,b in zip(bits,truebits))
      counts=Counter(predicted); top=sorted(counts,key=lambda r:(-counts[r],r))[:c['m']]
      verdict.append({'index':c['index'],'seed':c['seed'],'inventory':c['m'],'observed_cipher_label_count':c['observed_label_coverage'],'full_83_label_coverage':c['full_83_label_coverage'],'eligible_rank_events':len(truth),'exact_event_rank_recovery_up_to_global_mirror':max(correct,mirrored)==len(truth),'event_rank_correct_orientation':correct,'event_rank_correct_global_mirror':mirrored,'side_bits_correct_up_to_mirror':max(sidecorrect,82-sidecorrect),'exact_side_recovery_up_to_mirror':sidecorrect in (0,82),'selected_rank_support':len(counts),'events_outside_top_m':len(predicted)-sum(counts[x] for x in top),'feasible_rank_palette':len(counts)<=c['m'],'planted_key_rank_min':min(c['key'].values()),'planted_key_rank_max':max(c['key'].values())})
    save('RESULT.json',{'status':'COMPLETED_SYNTHETIC_CALIBRATION','cases':verdict,'full_coverage_count':sum(v['full_83_label_coverage'] for v in verdict),'exact_event_rank_count':sum(v['exact_event_rank_recovery_up_to_global_mirror'] for v in verdict),'exact_side_count':sum(v['exact_side_recovery_up_to_mirror'] for v in verdict),'scope':'No null controls, actual data, exact 80/82 solver, or full-key recovery.'})
if __name__=='__main__': main()
