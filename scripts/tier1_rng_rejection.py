"""A81: cyclic whole-period compatibility for three literal rejection samplers.

Source is the exact already-pinned A73 public implementation. It is not verified
as the October engine. Downloaded code is not executed/imported. No Eye access
before independent tiny-period reset-oracle and fresh real-period controls.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import random
import subprocess
import time

WORK=Path(__file__).resolve().parents[1]
ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT=WORK/'results/tier1_rng_rejection_20261010'
P=2147483647; A=16807; CAP=32; NULLS=199; SEED=202610100081
SCALE=4.656612875e-10
CLANG=Path(r'C:\Program Files\LLVM\bin\clang++.exe')
MODELS=['retry_previous_83','reject_high_101','reject_high_and_previous_101']
READINGS=['full_forward','full_reverse','body16_forward','body16_reverse']
PRIORS=['AGENTS.md','notes/IDEAS.md','data/research-map.json','scripts/tier1_engine_rng.py',
        'results/tier1_engine_rng_20261010/INPUTS.json','results/tier1_engine_rng_20261010/RESULT.json']
SOURCE_PATHS=['generated/source/README.md','generated/source/rng.rs','generated/scorer.cpp']

NATIVE=r"""#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <utility>
#include <vector>
using u64=uint64_t;using i64=long long;
struct Node{int depth;std::vector<std::pair<int,int>> edges;};
struct Trie{
 int b;std::vector<int> triples;std::vector<Node> nodes;std::vector<std::vector<int>> paths;
 Trie(int bins,const std::vector<std::vector<int>>& seqs):b(bins),triples(b*b*b,-1){
  for(const auto& s:seqs){std::vector<int> path;
   if(s.size()>=3){int key=(s[0]*b+s[1])*b+s[2];int n=triples[key];
    if(n<0){n=int(nodes.size());triples[key]=n;nodes.push_back({3,{}});}path.push_back(n);
    for(int d=3;d<int(s.size());d++){int child=-1;
     for(auto e:nodes[n].edges)if(e.first==s[d])child=e.second;
     if(child<0){child=int(nodes.size());nodes[n].edges.push_back({s[d],child});nodes.push_back({d+1,{}});}
     n=child;path.push_back(n);
    }
   }paths.push_back(path);
  }
 }
 int child(int n,int v)const{for(auto e:nodes[n].edges)if(e.first==v)return e.second;return -1;}
};
struct Active{int node;u64 weight;};
struct Stream{
 const Trie& t;std::vector<u64> singles,pairs,counts;std::vector<Active> active;
 int p1=-1,p2=-1;u64 w1=0,w2=0,emitted=0,weight_sum=0;std::vector<int> first;
 Stream(const Trie& trie):t(trie),singles(t.b,0),pairs(t.b*t.b,0),counts(t.nodes.size(),0){}
 void push(int v,u64 weight,bool ordinary=true){
  if(ordinary){emitted++;weight_sum+=weight;if(first.size()<31)first.push_back(v);}
  size_t kept=0;
  for(auto a:active){int child=t.child(a.node,v);if(child>=0){counts[child]+=a.weight;
    if(!t.nodes[child].edges.empty())active[kept++]={child,a.weight};}}
  active.resize(kept);singles[v]+=weight;
  if(p1>=0)pairs[p1*t.b+v]+=w1;
  if(p2>=0&&w2){int root=t.triples[(p2*t.b+p1)*t.b+v];
   if(root>=0){counts[root]+=w2;if(!t.nodes[root].edges.empty())active.push_back({root,w2});}}
  p2=p1;w2=w1;p1=v;w1=weight;
 }
 void wrap(){if(first.empty())throw std::runtime_error("empty stream");
  for(int j=0;j<31;j++)push(first[j%first.size()],0,false);}
};
i64 step(i64 s,i64 p,i64 a,bool real){
 if(real){u64 product=u64(s)*16807ULL;u64 f=(product&2147483647ULL)+(product>>31);
  return i64(f>=2147483647ULL?f-2147483647ULL:f);}return s*a%p;
}
int draw(i64 s,int bins,i64 p,bool real){
 if(real)return -int(double(bins)*(double(s)*-4.656612875e-10));return int(s*bins/p);
}
int main(){try{
 i64 p,a,start;int b,h,q;double seconds;
 if(!(std::cin>>p>>a>>b>>h>>start>>q>>seconds))return 2;
 bool real=p==2147483647LL&&a==16807&&b==83&&h==101;
 std::vector<std::vector<int>> seqs(q);
 for(auto& s:seqs){int n;std::cin>>n;if(n<1||n>32)return 3;s.resize(n);
  for(int& v:s){std::cin>>v;if(v<0||v>=b)return 4;}}
 if(!std::cin)return 5;
 Trie trie(b,seqs);Stream stream0(trie),stream1(trie),stream2(trie);
 i64 state=start;u64 done=0;int last0=-1,last2=-1;u64 run0=0,run2=0,pending=0;
 auto began=std::chrono::steady_clock::now();
 for(;done<u64(p-1);done++){
  if((done&1048575ULL)==0&&std::chrono::duration<double>(std::chrono::steady_clock::now()-began).count()>seconds)break;
  if(done&&((done&134217727ULL)==0))std::cerr<<"period states "<<done<<"/"<<(p-1)<<"\n";
  int low=draw(state,b,p,real),high=draw(state,h,p,real);
  if(last0<0){last0=low;run0=1;}else if(low==last0)run0++;else{stream0.push(last0,run0);last0=low;run0=1;}
  if(high>=b)pending++;else{
   u64 weight=pending+1;pending=0;stream1.push(high,weight);
   if(last2<0){last2=high;run2=weight;}else if(high==last2)run2+=weight;else{stream2.push(last2,run2);last2=high;run2=weight;}
  }
  state=step(state,p,a,real);
 }
 bool complete=done==u64(p-1)&&state==start;
 if(complete){if(pending)throw std::runtime_error("boundary preceded by rejected value");
  stream0.push(last0,run0);stream2.push(last2,run2);stream0.wrap();stream1.wrap();stream2.wrap();}
 double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-began).count();
 std::cout<<"META "<<done<<' '<<(p-1)<<' '<<complete<<' '<<elapsed<<' '<<trie.nodes.size()<<'\n';
 Stream* streams[]={&stream0,&stream1,&stream2};
 for(int m=0;m<3;m++){
  const auto& st=*streams[m];std::cout<<"MODEL "<<m<<' '<<st.weight_sum<<' '<<st.emitted<<'\n';
  if(complete&&st.weight_sum!=u64(p-1))throw std::runtime_error("reset state weights do not partition period");
  for(int j=0;j<q;j++){
   const auto& s=seqs[j];std::vector<u64> counts={u64(p-1),st.singles[s[0]]};
   if(s.size()>=2)counts.push_back(st.pairs[s[0]*b+s[1]]);
   for(int n:trie.paths[j])counts.push_back(st.counts[n]);
   int best=0;for(int d=1;d<int(counts.size());d++)if(counts[d])best=d;
   std::cout<<"ROW "<<m<<' '<<j<<' '<<best<<' '<<counts.size();for(u64 c:counts)std::cout<<' '<<c;std::cout<<'\n';
  }
 }
 return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 9;}}
"""


def receipt(path):
    d=path.read_bytes();return dict(path=str(path),bytes=len(d),sha256=hashlib.sha256(d).hexdigest())


def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')


def draw(s,bins,p=P):
    return -int(float(bins)*(float(s)*-SCALE)) if p==P else bins*s//p


def factors(n):
    out=[];d=2
    while d*d<=n:
        if n%d==0:
            out.append(d)
            while n%d==0:n//=d
        d+=1
    if n>1:out.append(n)
    return out


def full_period(p,a):
    assert p>2 and all(p%d for d in range(2,int(p**.5)+1))
    prime_factors=factors(p-1)
    assert pow(a,p-1,p)==1 and all(pow(a,(p-1)//q,p)!=1 for q in prime_factors)
    return dict(prime=p,multiplier=a,order=p-1,order_factors=prime_factors,result='PASS')


def boundary(p,a,b,h):
    # A source-fixed cyclic boundary, independent of any query or Eye labels.
    inverse=pow(a,-1,p)
    for s in range(1,p):
        previous=s*inverse%p
        if (draw(s,h,p)<b and draw(previous,h,p)<b and
            draw(s,h,p)!=draw(previous,h,p) and draw(s,b,p)!=draw(previous,b,p)):
            return s
    raise AssertionError('no common emitted-run boundary')


def oracle(initial,model,length,p=P,a=A,b=83,h=101):
    state=initial;previous=None;out=[];draws=0
    while len(out)<length:
        value=draw(state,b if model==0 else h,p);state=a*state%p;draws+=1
        if value>=b or (model!=1 and value==previous):continue
        out.append(value);previous=value
        assert draws<=length*2*(p-1)
    return out


def protocol():
    return dict(id='A81',tier=1,models=MODELS,settings=READINGS,prefix_cap=CAP,
                state_universe='Each message starts at any raw post-draw state1..P-1, with last printed absent. Initially rejected high values are included as reset-state weight for the next allowed output.',
                literal_draw='min=0; output=-trunc(range*(state*(-4.656612875e-10))), exact source binary64 association; range83 or101. Next raw state=(16807*s)%2147483647.',
                traversal='Single exact cyclic Park-Miller period per batch evaluates all3 filters. Collapse repeated allowed-value runs when specified; reset starts in one collapsed run have equal printed futures. Weight each symbol by all raw reset states leading to that first printed value. Independently verify equivalence against tiny per-state reset oracle.',
                cyclic_rule='Choose first query-independent state at an accepted raw/run boundary. Process allP-1 states once, finalize runs, append first31 printed symbols with zero new-start weights; original starts crossing wrap retain weight.',
                matching='First3-label dispatch/shared prefix trie; exact weighted survivor counts for every query prefix1..32. No billion-element output array. Universal starting-state search; no candidate cap.',
                primary='Maximum over3 models x4 common readings of the sum of9 universally longest compatible prefixes, reported as mean/9. Integer sums retain ties.',
                nulls=NULLS,null_seed=SEED,null='199 common83-label bijections across all9 messages preserve lengths, shared prefixes/equality and no adjacent repeats. Every control gets all12 settings.',
                control_seed=SEED+1,control_gate='Small prime entire cycles versus independent per-initial-state reset oracle at every prefix;4 fresh real-modulus starting states x3 filters, full-period32-output compatibility checked before Eyes. No blind recovery claim.',
                signal='Complete coverage and whole-menu add-one p<=.01 only.',
                budget='45min overall screen; each real-period batch cap900s, native timeout930s. Incomplete scan/control coverage is UNCLEAR; no narrower rescue.',
                dependencies=['Python3.12 standard library','installed LLVM21.1.8 C++20 toolchain'],
                exclusions=['Other rejection/feedback/hidden-draw/bounds/reseed rules, shared cross-message seed, source identity with October engine, seed/world-coordinate recovery, fitted relabeling and source-family novelty.'],
                regenerate='python scripts/tier1_rng_rejection.py --run')


def native(sequences,p,a,b,h,tag,exe,seconds=900):
    start=boundary(p,a,b,h);inp=OUT/'generated'/f'{tag}_input.txt';out=OUT/'generated'/f'{tag}_output.txt'
    with inp.open('w',encoding='ascii',newline='\n') as f:
        f.write(f'{p} {a} {b} {h} {start} {len(sequences)} {seconds}\n')
        for seq in sequences:f.write(str(len(seq))+' '+' '.join(map(str,seq))+'\n')
    with inp.open('r',encoding='ascii') as f,out.open('w',encoding='ascii',newline='\n') as g:
        subprocess.run([str(exe)],stdin=f,stdout=g,check=True,timeout=seconds+30)
    meta={};models=[];rows=[[] for _ in MODELS]
    for line in out.read_text('ascii').splitlines():
        words=line.split()
        if words[0]=='META':
            meta=dict(processed_raw_states=int(words[1]),expected_raw_states=int(words[2]),complete=bool(int(words[3])),seconds=float(words[4]),trie_nodes=int(words[5]),boundary_state=start)
        elif words[0]=='MODEL':models.append(dict(model=MODELS[int(words[1])],represented_reset_states=int(words[2]),printed_run_or_symbol_classes=int(words[3])))
        elif words[0]=='ROW':
            m,j,best,n=map(int,words[1:5]);counts=list(map(int,words[5:]));assert j==len(rows[m]) and len(counts)==n==len(sequences[j])+1
            rows[m].append(dict(best_prefix=best,survivors=counts))
    assert meta and len(models)==3 and all(len(x)==len(sequences) for x in rows)
    meta['models']=models
    return meta,rows,[inp,out]


def small_checks(exe):
    summaries=[];files=[]
    for p,a,b,h in [(17,3,5,7),(31,3,7,9),(101,7,9,11)]:
        period=full_period(p,a)
        histories=[[oracle(s,m,8,p,a,b,h) for s in range(1,p)] for m in range(3)]
        queries=[]
        for menu in histories:queries.extend(menu)
        queries.extend([[x,y] for x in range(b) for y in range(b)])
        rng=random.Random(SEED+p)
        queries.extend([[rng.randrange(b) for j in range(8)] for k in range(20)])
        meta,rows,paths=native(queries,p,a,b,h,f'fixture_{p}',exe,10);files+=paths
        assert meta['complete'] and all(x['represented_reset_states']==p-1 for x in meta['models'])
        comparisons=0
        for m in range(3):
            for seq,row in zip(queries,rows[m]):
                expected=[sum(hist[:d]==seq[:d] for hist in histories[m]) for d in range(len(seq)+1)]
                assert row['survivors']==expected,(p,m,seq,row['survivors'],expected)
                comparisons+=len(expected)
        summaries.append(dict(**period,queries=len(queries),all_prefix_count_comparisons=comparisons,cyclic_boundary=meta['boundary_state'],reset_and_wrap_result='PASS'))
    return summaries,files


def manifest(paths):return {str(p.relative_to(OUT)).replace('\\','/'):receipt(p) for p in paths}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',action='store_true');args=ap.parse_args()
    if not args.run:print(json.dumps(protocol(),indent=2));return
    began=time.monotonic();prior={name:receipt(ROOT/name) for name in PRIORS}
    ledger=(ROOT/'notes/IDEAS.md').read_text('utf-8');assert 'A81' in ledger
    old=json.loads((ROOT/'results/tier1_engine_rng_20261010/INPUTS.json').read_text('utf-8'))
    source=[]
    for rel in SOURCE_PATHS:
        pinned=old['generated_manifest'][rel];p=ROOT/'results/tier1_engine_rng_20261010'/rel
        # Both the root-integrated exact copy and receipt-listed exact source path are allowed.
        actual=receipt(p);assert actual['sha256']==pinned['sha256'] and actual['bytes']==pinned['bytes']
        source.append(dict(**actual,source_receipt_path=pinned['path']))
    inputs=dict(id='A81',date='2026-10-10',protocol=protocol(),prior_receipts=prior,pinned_source_receipts=source,
                source_commit=old['protocol']['source_commit'],October_engine_identity_verified=False,
                duplicate_check='A73 tested direct no-rejection83 draws; A81 changes only fixed emission filters. No exact earlier rejection-stream screen found.',
                exact_read_allowlist=[str(ROOT/x) for x in PRIORS]+[s['path'] for s in source]+[str(ROOT/'data/derived/messages.json')],
                Eye_input_read=False,phase='Method and prior/source pins before control or Eye access.',
                script=receipt(Path(__file__)),owned_paths=['scripts/tier1_rng_rejection.py','results/tier1_rng_rejection_20261010/**'])
    write(OUT/'INPUTS.json',inputs)
    gen=OUT/'generated';gen.mkdir(parents=True,exist_ok=True);cpp=gen/'scorer.cpp';cpp.write_text(NATIVE,encoding='ascii',newline='\n');exe=gen/'scorer.exe'
    command=[str(CLANG),'-O3','-std=c++20','-fno-fast-math','-ffp-contract=off',str(cpp),'-o',str(exe)]
    version=subprocess.run([str(CLANG),'--version'],capture_output=True,text=True,check=True).stdout;assert '21.1.8' in version
    subprocess.run(command,check=True,timeout=120);files=[cpp,exe]
    small,paths=small_checks(exe);files+=paths;order=full_period(P,A)
    rng=random.Random(SEED+1);states=rng.sample(range(1,P),4)
    synthetic=[oracle(s,m,CAP) for m in range(3) for s in states]
    print('Tiny-period every-prefix/reset/wrap oracle PASS; starting fresh real-period controls.',flush=True)
    meta,rows,paths=native(synthetic,P,A,83,101,'real_controls',exe);files+=paths
    gate=meta['complete'] and all(rows[m][m*4+j]['survivors'][-1]>=1 for m in range(3) for j in range(4))
    checks=dict(small=small,real_period_order=order,real_coverage=meta,planted_raw_start_states=states,
                real_histories=12,passed_histories=sum(rows[m][m*4+j]['survivors'][-1]>=1 for m in range(3) for j in range(4)),
                real_final_survivors=[[rows[m][m*4+j]['survivors'][-1] for j in range(4)] for m in range(3)],
                result='PASS' if gate else 'UNCLEAR',blind_state_recovery_claim=False)
    write(gen/'controls.json',checks);files.append(gen/'controls.json')
    inputs.update(control_checks=checks,phase='Controls complete; Eye access still false.',compiler=dict(version=version,command=command))
    write(OUT/'INPUTS.json',inputs)
    if not gate:
        result=dict(id='A81',status='UNCLEAR',reason='Fresh real-period control scan incomplete or planted histories absent.',coverage=meta,Eye_transforms=0,nulls=0,control_checks=checks)
    else:
        print('Fresh full-period controls PASS:12/12 histories, complete universal-state coverage. First Eye access follows.',flush=True)
        msg=ROOT/'data/derived/messages.json';packet=json.loads(msg.read_text('utf-8'));names=list(packet['messages']);assert len(names)==9
        bodies=[packet['messages'][n]['values'] for n in names]
        reading=[]
        for trim,direction in [(0,False),(0,True),(16,False),(16,True)]:
            seqs=[s[trim:][::-1] if direction else s[trim:] for s in bodies];assert all(len(s)>=CAP for s in seqs)
            reading.append([s[:CAP] for s in seqs])
        rng=random.Random(SEED);perms=[list(range(83))]
        for j in range(NULLS):
            perm=list(range(83));rng.shuffle(perm);perms.append(perm)
        seqs=[[perm[v] for v in seq] for perm in perms for menu in reading for seq in menu]
        write(gen/'permutations.json',dict(seed=SEED,permutations=perms[1:]));files.append(gen/'permutations.json')
        meta,rows,paths=native(seqs,P,A,83,101,'actual_null',exe);files+=paths
        inputs.update(Eye_input_read=True,messages=receipt(msg),actual_coverage=meta)
        if not meta['complete']:
            result=dict(id='A81',status='UNCLEAR',reason='Actual/null period capped; no negative compatibility conclusion or valid null comparison.',coverage=meta,control_checks=checks,Eye_transforms=36,models=3,nulls_planned=199,nulls_completed=0)
        else:
            maxima=[];actual=[]
            for trial in range(NULLS+1):
                totals=[]
                for m in range(3):
                    for setting in range(4):
                        selected=rows[m][(trial*4+setting)*9:(trial*4+setting+1)*9];total=sum(x['best_prefix'] for x in selected);totals.append(total)
                        if trial==0:actual.append(dict(model=MODELS[m],reading=READINGS[setting],prefix_sum=total,mean_prefix=total/9,
                            messages=[dict(message=n,**r) for n,r in zip(names,selected)]))
                maxima.append(max(totals))
            observed=maxima[0];null=maxima[1:];exceed=sum(n>=observed for n in null);p=(exceed+1)/200;winner=max(actual,key=lambda r:r['prefix_sum'])
            write(gen/'actual_readings.json',actual);write(gen/'null_maxima.json',dict(prefix_sums=null));files +=[gen/'actual_readings.json',gen/'null_maxima.json']
            result=dict(id='A81',status='SIGNAL' if p<=.01 else 'NOTHING',primary_prefix_sum=observed,primary_mean_prefix=observed/9,
                        primary_max_null_p=p,exceedances=exceed,nulls=199,null_seed=SEED,models=3,readings=4,prefix_cap=32,
                        menu_cases=108,native_queries=len(seqs),coverage=meta,control_checks=checks,primary_winner=winner,
                        all_actual_means=[dict(model=x['model'],reading=x['reading'],mean=x['mean_prefix']) for x in actual],
                        full_prefix32_matches=sum(r['survivors'][-1]>0 for x in actual for r in x['messages']),
                        limits=['Current pinned community source is not verified as the October engine.',
                                'Only these3 literal filters/four readings are tested; no seed/world-coordinate/plaintext or general RNG-family claim.',
                                'Starting states independently maximized per message; no common seed/cross-message continuity imposed.',
                                'Synthetic histories are compatibility controls, not blind unique-state recovery; filtering can merge initial states.',
                                'All9 messages known; common-label null is a structural comparison, not evidence actual messages are random.',
                                'Only first32 printed labels after fixed framing/reversal; reaching32 would leave later outputs untested.'])
            result['numeric_line']=f'A81 {result["status"]}:3 models x4 readings x9 messages/cap32; best mean={observed/9:.6f}; p={p:.3f} ({exceed}/199); {result["full_prefix32_matches"]}/108 compatible32-label prefixes; real controls12/12; {meta["processed_raw_states"]}/{P-1} raw states.'
    inputs.update(phase='Screen complete' if result['status']!='UNCLEAR' else 'Screen capped/unresolved',generated_manifest=manifest(files),script=receipt(Path(__file__)))
    result.update(date='2026-10-10',tier=1,source_commit=inputs['source_commit'],October_engine_identity_verified=False,
                  regenerate=protocol()['regenerate'],generated_manifest=inputs['generated_manifest'],seconds=time.monotonic()-began)
    write(OUT/'INPUTS.json',inputs);write(OUT/'RESULT.json',result)
    print(json.dumps({k:result[k] for k in ['status','numeric_line','seconds'] if k in result},ensure_ascii=True),flush=True)


if __name__=='__main__':main()
