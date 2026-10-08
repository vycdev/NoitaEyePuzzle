"""Fresh prospective calibration of the unchanged unknown-side optimizer."""
import hashlib, json, random, subprocess
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
SEARCH=ROOT/'results/insertion_support_search_v3/search.exe'
SEARCH_CPP=ROOT/'results/insertion_support_search_v3/search.cpp'
SOLVER=ROOT/'results/fixed_insertion_exact_v2/solver.py'
SEEDS_POS=list(range(2026100810,2026100816))
SEEDS_NULL=list(range(2026100820,2026100826))
SIZES=[20,20,26,26,30,30]
LENS=[98,102,117,101,136,123,118,119]
SEARCH_SEEDS=list(range(2026100830,2026100842))

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f: json.dump(obj,f,indent=2); f.write('\n')

def main():
    from importlib.util import spec_from_file_location, module_from_spec
    spec=spec_from_file_location('pinned_solver',SOLVER); mod=module_from_spec(spec); spec.loader.exec_module(mod)
    pins={p.name:sha(p) for p in [Path(__file__),SEARCH_CPP,SOLVER,SEARCH]}
    save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,'menu':{'N':83,'k':41,'positive_seeds':SEEDS_POS,'null_seeds':SEEDS_NULL,'sizes':SIZES,'reset_body_lengths':LENS,'search_seeds':SEARCH_SEEDS,'restarts':8,'swaps_per_restart':100000,'optimizer':'unchanged v3 binary; only unique coefficient rows passed','scope':'fresh prospective synthetic calibration; no actual data'}})
    pool='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123'
    controls=[]
    for kind,seeds in [('positive',SEEDS_POS),('null',SEEDS_NULL)]:
      for ix,seed in enumerate(seeds):
        rng=random.Random(seed)
        m=SIZES[ix]
        if kind=='positive':
          deck=list(range(83)); rng.shuffle(deck)
          key=dict(zip(pool[:m],rng.sample(range(83),m)))
          bodies=['A'+''.join(rng.choice(pool[:m]) for _ in range(n-1)) for n in LENS]
          ciphers=[]
          for body in bodies:
            d=deck[:]; out=[]
            for ch in body:
              c=d[key[ch]]; out.append(c); d.pop(key[ch]); d.insert(41,c)
            ciphers.append(out)
          controls.append({'kind':kind,'seed':seed,'m':m,'deck':deck,'key':key,'bodies':bodies,'ciphers':ciphers})
        else:
          bodies=['A'+''.join(rng.choice(pool) for _ in range(n-1)) for n in LENS]
          ciphers=[[rng.randrange(83) for _ in b] for b in bodies]
          for c in ciphers: c[0]=0
          controls.append({'kind':kind,'seed':seed,'m':m,'bodies':bodies,'ciphers':ciphers})
    assert len(controls)==12
    assert [len(c['bodies']) for c in controls]==[8]*12
    assert all([len(b) for b in c['bodies']]==LENS for c in controls)
    # Independent menu assertions are complete before launching the optimizer.
    for c in controls:
      assert all(b[0]=='A' for b in c['bodies']) and all(x[0]==0 if c['kind']=='null' else True for x in c['ciphers'])
      assert all(len(x)==len(b) for x,b in zip(c['ciphers'],c['bodies']))
      if c['kind']=='positive': assert len(c['key'])==c['m'] and len(set(c['key'].values()))==c['m']
    save('MENU.json',[{k:v for k,v in c.items() if k not in ('deck','key')} | ({'deck':c['deck'],'key':c['key']} if c['kind']=='positive' else {}) for c in controls])
    selections=[]; prepared=[]
    for i,c in enumerate(controls):
      rows=[]
      for cipher,body in zip(c['ciphers'],c['bodies']):
        labels,forms=mod.exprs(cipher,83)
        for ch,f in zip(body,forms):
          if f is None: continue
          a,co=f; row=[0]*82
          for j,label in enumerate(labels): row[j]=co.get(label,0)
          rows.append(row)
      unique=list(dict.fromkeys(tuple(r) for r in rows))
      assert unique
      infile=OUT/f'case_{i:02d}.txt'; outfile=OUT/f'case_{i:02d}_search.json'
      with infile.open('x',encoding='ascii',newline='\n') as f:
        f.write(f'83 41 {len(unique)}\n'); f.writelines(' '.join(map(str,r))+'\n' for r in unique)
      prepared.append((c,rows,unique,infile,outfile))
    # All controls/menu and every optimizer input exist before computation.
    save('PRECOMPUTE.json',{'control_count':len(controls),'optimizer_input_sha256':[sha(x[3]) for x in prepared],'unique_row_counts':[len(x[2]) for x in prepared]})
    for i,(c,rows,unique,inp,out) in enumerate(prepared):
      if out.exists(): raise RuntimeError('output exists; preserving attempt')
      subprocess.run([str(SEARCH),str(inp),str(SEARCH_SEEDS[i]),str(out),str(c['m'])],check=True)
      selection=json.loads(out.read_text())
      bits=selection['side_bits']; assert len(bits)==82 and sum(bits)==41 and set(bits)<=set((0,1))
      selections.append({'index':i,'kind':c['kind'],'seed':c['seed'],'inventory':c['m'],'bits':bits,'support_reported':selection['best_support'],'input_sha256':sha(inp),'output_sha256':sha(out)})
    # This durable record precedes any access/comparison to planted labels.
    save('SELECTIONS.json',{'selections':selections,'sha256_of_bits':[hashlib.sha256(bytes(s['bits'])).hexdigest() for s in selections]})
    verdicts=[]
    for (c,rows,unique,inp,out),s in zip(prepared,selections):
      bits=s['bits']; ranks=[]
      for row in rows:
        dot=sum(x*(2*b-1) for x,b in zip(row,bits)); assert dot%2==0 and -82<=dot<=82
        ranks.append((82+dot)//2)
      counts=Counter(ranks); palette=sorted(counts,key=lambda r:(-counts[r],r))[:c['m']]
      uncovered=sum(counts[r] for r in counts if r not in palette)
      v={'index':s['index'],'kind':c['kind'],'seed':c['seed'],'inventory':c['m'],'distinct_rank_support':len(counts),'events_outside_top_m':uncovered,'feasible_rank_palette':len(counts)<=c['m'],'deduplicated_rows':len(unique),'all_event_rank_count':len(rows)}
      if c['kind']=='positive':
        # Compare each event's inferred rank with the planted rank map, using
        # one common side orientation for every event.
        labels=sorted(set(range(83))-{c['ciphers'][0][0]})
        # Rebuild aligned truth for exactly the coefficient-bearing events.
        aligned_truth=[]; aligned_inferred=[]
        for cb,b in zip(c['ciphers'],c['bodies']):
          _,forms=mod.exprs(cb,83)
          for ch,f in zip(b,forms):
            if f is None: continue
            a,co=f; true_rank=c['key'][ch]
            aligned_truth.append(true_rank)
            aligned_inferred.append(a+sum(co.get(label,0)*int(c['deck'][label]<41) for label in labels))
        rank_correct=sum(a==b for a,b in zip(aligned_truth,aligned_inferred))
        rank_mirror=sum(a==b for a,b in zip(aligned_truth,[82-x for x in aligned_inferred]))
        first=c['deck'].pop(c['key']['A']); c['deck'].insert(41,first)
        truth=[int(c['deck'].index(label)<41) for label in range(83) if label!=first]
        correct=sum(a==b for a,b in zip(bits,truth))
        v.update({'side_bits_correct_up_to_mirror':max(correct,82-correct),'exact_side_recovery_up_to_mirror':correct in (0,82),
                  'event_rank_correct_global_orientation':rank_correct,'event_rank_correct_global_mirror':rank_mirror,
                  'event_rank_exact_up_to_global_mirror':max(rank_correct,rank_mirror)==len(aligned_truth),'rank_events':len(aligned_truth)})
      verdicts.append(v)
    save('RESULT.json',{'status':'COMPLETED','verdicts':verdicts,'positive_exact_side_count':sum(v.get('exact_side_recovery_up_to_mirror',False) for v in verdicts if v['kind']=='positive'),'feasible_palette_count':sum(v['feasible_rank_palette'] for v in verdicts),'limitations':'Side bits and rank palette relaxation only; no exact 80/82 solver or full key recovery.'})
    save('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,'selection_sha256':sha(OUT/'SELECTIONS.json'),'result_sha256':sha(OUT/'RESULT.json')})
if __name__=='__main__': main()
