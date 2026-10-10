"""A73: exact necessary consecutive Random(0,82) compatibility screen.

Independent native implementation, not imported/executed public Rust source.
Current public model is not a verified October engine implementation.
"""
from __future__ import annotations
import argparse
import base64
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import subprocess
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
REPOSITORY=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT=ROOT/'results/tier1_engine_rng_20261010'
COMMIT='5fc3513393dea45efabf33e57b1a61d03e6a02b8'
SOURCES=[('crates/noita-rng/README.md','7bf3382b937036b09066ab9f739c2923b8f9601276e6b00806e37c9e635f0973','bf4cb6af0d28e3a6aac6f1943df52441b679892c'),
         ('crates/noita-rng/src/rng.rs','e2893000357634a069b09d9f03489193e6910ff2d0fbdf739072189dc3fe03c5','c63365051a21e0c4c1e341466f198479c673fbd5')]
P=2147483647
A=16807
B=83
SCALE=4.656612875e-10
CAP=32
SEED=2026101073
NULLS=199
CLANG=Path(r'C:\Program Files\LLVM\bin\clang++.exe')

NATIVE=r"""#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <thread>
#include <vector>
using i64=long long;
struct Result { std::vector<i64> counts; i64 unique=0; int best=0; };
i64 ceildiv(i64 x,i64 d) { return x>=0?(x+d-1)/d:x/d; }
i64 floordiv(i64 x,i64 d) { return x>=0?x/d:-((-x+d-1)/d); }
i64 step(i64 state,i64 p,i64 a,bool game) {
 if(game) {
  uint64_t prod=uint64_t(state)*16807ULL;
  uint64_t folded=(prod&2147483647ULL)+(prod>>31);
  return i64(folded>=2147483647ULL?folded-2147483647ULL:folded);
 }
 return (state*a)%p;
}
Result calculate(const std::vector<int>& seq,const std::vector<i64>& lo,
 const std::vector<i64>& hi,i64 p,i64 a,bool game) {
 int length=int(seq.size()); Result result;result.counts.assign(length+1,0);result.counts[0]=p-1;
 if(!length)return result;
 i64 firstlo=lo[seq[0]],firsthi=hi[seq[0]];
 result.counts[1]=std::max<i64>(0,firsthi-firstlo+1);
 if(length==1){result.best=result.counts[1]>0;result.unique=result.counts[1]==1?firstlo:0;return result;}
 i64 secondlo=lo[seq[1]],secondhi=hi[seq[1]];
 if(firstlo>firsthi||secondlo>secondhi)return result;
 i64 lowerwrap=std::max<i64>(0,ceildiv(a*firstlo-secondhi,p));
 i64 upperwrap=floordiv(a*firsthi-secondlo,p); i64 lastfull=0;
 for(i64 wrap=lowerwrap;wrap<=upperwrap;wrap++) {
  i64 start=std::max(firstlo,ceildiv(secondlo+wrap*p,a));
  i64 stop=std::min(firsthi,floordiv(secondhi+wrap*p,a));
  for(i64 initial=start;initial<=stop;initial++) {
   result.counts[2]++;
   i64 state=a*initial-wrap*p; bool full=true;
   for(int k=2;k<length;k++) {
    state=step(state,p,a,game);
    if(state<lo[seq[k]]||state>hi[seq[k]]){full=false;break;}
    result.counts[k+1]++;
   }
   if(full)lastfull=initial;
  }
 }
 for(int k=1;k<=length;k++)if(result.counts[k])result.best=k;
 result.unique=result.counts[length]==1?lastfull:0;return result;
}
int main(){
 i64 p,a;int bins,cap,cases,threads;
 if(!(std::cin>>p>>a>>bins>>cap>>cases>>threads))return 2;
 std::vector<i64> lo(bins),hi(bins);
 for(int k=0;k<bins;k++)std::cin>>lo[k]>>hi[k];
 bool game=p==2147483647LL&&a==16807&&bins==83;
 if(game)for(int k=0;k<bins;k++) {
  for(i64 state:{lo[k],hi[k]}) {
   double scaled=double(state)*-4.656612875e-10;
   int output=-int(83.0*scaled);
   if(output!=k){std::cerr<<"literal floating bucket boundary mismatch\n";return 3;}
  }
 }
 std::vector<std::vector<int>> sequences(cases);
 for(int j=0;j<cases;j++) {
  int length;std::cin>>length;if(length<0||length>cap)return 4;
  sequences[j].resize(length);
  for(int& v:sequences[j]){std::cin>>v;if(v<0||v>=bins)return 5;}
 }
 if(!std::cin)return 6;
 std::vector<Result> results(cases);std::atomic<int> next(0),done(0);
 std::vector<std::thread> workers;
 for(int worker=0;worker<threads;worker++)workers.emplace_back([&](){
  for(;;){int j=next.fetch_add(1);if(j>=cases)break;
   results[j]=calculate(sequences[j],lo,hi,p,a,game);
   int n=done.fetch_add(1)+1;if(cases>1000&&n%1000==0)std::cerr<<"native cases "<<n<<"/"<<cases<<"\n";
  }
 });
 for(auto& worker:workers)worker.join();
 for(int j=0;j<cases;j++) {
  const auto& r=results[j];std::cout<<j<<' '<<r.best<<' '<<r.unique<<' '<<r.counts.size();
  for(i64 count:r.counts)std::cout<<' '<<count;std::cout<<'\n';
 }
 return 0;
}
"""


def sha(data):return hashlib.sha256(data).hexdigest()


def receipt(path):
 data=path.read_bytes();return dict(path=str(path),bytes=len(data),sha256=sha(data))


def write(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(value,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')


def source_receipts():
 records=[]
 for path,expected,blob in SOURCES:
  target=OUT/'generated/source'/Path(path).name
  url='https://api.github.com/repos/vitaminmoo/noita-tools/contents/'+path+'?ref='+COMMIT
  if not target.exists():
   request=urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle-source-preflight','Accept':'application/vnd.github+json'})
   with urllib.request.urlopen(request,timeout=25) as response:meta=json.load(response)
   data=base64.b64decode(meta['content']);assert meta['sha']==blob
   target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
  record=receipt(target);assert record['sha256']==expected
  record.update(source_path=path,git_blob_sha=blob,commit=COMMIT,api_url=url,
                primary_url='https://github.com/vitaminmoo/noita-tools/blob/'+COMMIT+'/'+path,
                acquired_utc=datetime.fromtimestamp(target.stat().st_mtime,timezone.utc).isoformat())
  records.append(record)
 return records


def game_draw(state):
 # Literal source association and truncation, deliberately not state*83/P.
 return -int(83.0*(float(state)*-SCALE))


def buckets(p,bins,draw):
 def first_at_least(target):
  low,high=1,p
  while low<high:
   middle=(low+high)//2
   if draw(middle)>=target:high=middle
   else:low=middle+1
  return low
 result=[(first_at_least(v),first_at_least(v+1)-1) for v in range(bins)]
 assert result[0][0]==1 and result[-1][1]==p-1
 assert all(result[k][1]+1==result[k+1][0] for k in range(bins-1))
 for value,(low,high) in enumerate(result):
  if low<=high:assert draw(low)==draw(high)==value
 return result


def protocol():
 return dict(id='A73',tier=1,source_commit=COMMIT,October_engine_identity_verified=False,
  hypothesis='Canonical labels are consecutive literal Random(0,82) outputs of one stream within each message, without hidden draws/resampling/feedback.',
  state_universe='Post-first-draw state s0 independently ranges1..2147483646 for each message. Every next state=(16807*s)%2147483647. This necessary-condition relaxation does not impose a shared world seed or cross-message continuity.',
  integer_draw='output = -trunc(83*(state*(-4.656612875e-10))) in IEEEbinary64, preserving source multiplication association. Not floor(83*state/P) or a re-associated approximation.',
  interval_method='Monotone binary-search exact inclusive state buckets; for first bucket[l1,h1] and second[l2,h2], enumerate wraps k with [ceil((l2+kP)/A),floor((h2+kP)/A)] intersect[l1,h1]. Every candidate first state is checked against each following literal bucket; no sampling, seed cap or fitted labels.',
  settings=['full_forward','full_reverse','body16_forward','body16_reverse'],prefix_cap=32,
  prefix_rule='Apply frame/reversal to each whole canonical message first, then take exactly its first32 labels. Track exact survivor counts at every prefix0..32. Longest compatible prefix is maximized universally over the initial state.',
  primary='Maximum over4 common readings of the sum of9 per-message longest compatible prefix lengths, reported as a mean divided by9. Null compares integer sums, preserving exact ties.',
  null='199 uniform common permutations of labels0..82 shared across all9 messages/readings. Preserves lengths, equality/shared headers and no adjacent repeats; no random-message claim.',
  nulls=NULLS,seed=SEED,signal='Whole-menu add-one p<=.01; no actual world seed/coordinate or plaintext claim.',
  control_gate='Before Eye read: small-prime interval-enumeration survivor counts equal exhaustive search at every prefix;4 fresh synthetic real-modulus32-draw histories uniquely recover initial post-draw states exactly. Ambiguous/capped/failed controls stop before Eye access.',
  native='Independent generated C++20, LLVM21.1.8 -O3 -fno-fast-math -ffp-contract=off;4 native threads; full pair-compatible state enumeration. Downloaded Rust is neither imported nor executed.',
  time_budget='45min screen cap; each native batch timeout1200s. Any timeout is UNKNOWN and stops.',
  excluded=['Feedback, reject-previous/resampling, hidden extra draws, changing bounds, reseeding/grid/position RNG, cell-simulation/MSVC RNG, 101buckets and fitted label renamings.'],
  limits=['Current public community implementation is not verified identical to October engine behavior.',
          'Finite4-reading direct literal output model, not an RNG-family novelty or general exclusion.',
          'A positive short prefix is expected by construction from a large state universe; whole-menu controls are required.',
          'Only first32 labels after fixed framing/reversal are tested; reaching32 leaves longer message compatibility unexamined.',
          'All9 messages previously known; synthetic recovery is not blind key recovery.',
          'Common-label null preserves copied structure but does not establish random actual ciphertext.'],
  regenerate='python scripts/tier1_engine_rng.py --run',dependencies='Python3.12 stdlib; installed LLVM21.1.8 native C++ toolchain')


def native_batch(sequences,bounds,p,a,tag,executable):
 inp=OUT/'generated'/(tag+'_input.txt');output=OUT/'generated'/(tag+'_output.txt')
 with inp.open('w',encoding='ascii',newline='\n') as f:
  f.write(f'{p} {a} {len(bounds)} {CAP} {len(sequences)} 4\n')
  for low,high in bounds:f.write(f'{low} {high}\n')
  for seq in sequences:f.write(str(len(seq))+' '+ ' '.join(map(str,seq))+'\n')
 with inp.open('r',encoding='ascii') as source,output.open('w',encoding='ascii',newline='\n') as sink:
  subprocess.run([str(executable)],stdin=source,stdout=sink,check=True,timeout=1200)
 rows=[]
 for line in output.read_text('ascii').splitlines():
  values=list(map(int,line.split()));index,best,unique,n=values[:4];counts=values[4:]
  assert index==len(rows) and len(counts)==n and n==len(sequences[index])+1
  rows.append(dict(best_prefix=best,unique_full_state=unique,survivors=counts))
 assert len(rows)==len(sequences)
 return rows,[inp,output]


def control_checks(executable,bounds):
 files=[];small_summary=[]
 for prime,mult,bins in [(17,3,5),(31,3,7),(101,7,9)]:
  draw=lambda s:bins*s//prime
  small_bounds=buckets(prime,bins,draw)
  histories=[]
  for seed in range(1,prime):
   state=seed;history=[]
   for j in range(8):history.append(draw(state));state=mult*state%prime
   histories.append(history)
  histories += [[x,y] for x in range(bins) for y in range(bins)]
  rows,paths=native_batch(histories,small_bounds,prime,mult,'fixture_p'+str(prime),executable);files.extend(paths)
  for history,row in zip(histories,rows):
   expected=[]
   for length in range(len(history)+1):
    count=0
    for seed in range(1,prime):
     state=seed;valid=True
     for value in history[:length]:
      if draw(state)!=value:valid=False;break
      state=mult*state%prime
     count+=valid
    expected.append(count)
   assert row['survivors']==expected
  small_summary.append(dict(prime=prime,multiplier=mult,bins=bins,histories=len(histories),exhaustive_prefix_count_checks=sum(len(x)+1 for x in histories),result='PASS'))
 rng=random.Random(SEED);states=rng.sample(range(1,P),4);histories=[]
 for seed in states:
  state=seed;history=[]
  for j in range(CAP):history.append(game_draw(state));state=A*state%P
  histories.append(history)
 rows,paths=native_batch(histories,bounds,P,A,'fixture_real',executable);files.extend(paths)
 for initial,row in zip(states,rows):
  assert row['best_prefix']==CAP and row['survivors'][-1]==1 and row['unique_full_state']==initial
 checks=dict(result='PASS',small_prime=small_summary,real_modulus_fresh_histories=4,
             exact_unique_initial_postdraw_recoveries=4,history_length=CAP,
             planted_postdraw_states=states,real_survivors=[r['survivors'] for r in rows],
             capped_or_ambiguous=0,blind_key_recovery_claim=False)
 return checks,files


def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',action='store_true');args=ap.parse_args()
 if not args.run:print(json.dumps(protocol(),indent=2));return
 start=time.monotonic();source_records=source_receipts()
 prior_paths=[REPOSITORY/p for p in ['notes/IDEAS.md','data/research-map.json','REPORT.md','notes/SOURCES.md']]
 ledger=prior_paths[0].read_text('utf-8');assert 'A73' in ledger
 inputs=dict(id='A73',phase='Source pinned and declared method before implementation controls/Eye input access.',
             protocol=protocol(),sources=source_records,source_acquisition_date='2026-10-10',
             priors={str(p):receipt(p) for p in prior_paths},Eye_input_read=False)
 write(OUT/'INPUTS.json',inputs)
 generated=OUT/'generated';generated.mkdir(parents=True,exist_ok=True)
 cpp=generated/'scorer.cpp';cpp.write_text(NATIVE,encoding='ascii',newline='\n');exe=generated/'scorer.exe'
 command=[str(CLANG),'-O3','-std=c++20','-fno-fast-math','-ffp-contract=off',str(cpp),'-o',str(exe)]
 version=subprocess.run([str(CLANG),'--version'],capture_output=True,text=True,check=True).stdout
 assert '21.1.8' in version
 subprocess.run(command,check=True,timeout=120)
 bounds=buckets(P,B,game_draw);write(generated/'buckets.json',[dict(output=v,first_state=x,last_state=y,count=y-x+1) for v,(x,y) in enumerate(bounds)])
 checks,fixture_files=control_checks(exe,bounds);write(generated/'controls.json',checks)
 inputs.update(phase='All pre-Eye controls PASS; exact4/4 unique synthetic postdraw states recovered.',synthetic_checks=checks,
               compiler=dict(version=version.strip(),compile_command=command,receipt=receipt(CLANG)))
 write(OUT/'INPUTS.json',inputs)
 print('pre-Eye controls PASS: exhaustive small primes;4/4 unique real-modulus states',flush=True)
 # First access to actual Eye packet occurs only after the complete control gate.
 message_path=REPOSITORY/'data/derived/messages.json'
 packet=json.loads(message_path.read_text('utf-8'));names=list(packet['messages'])
 assert len(names)==9
 bodies=[packet['messages'][n]['values'] for n in names]
 readings=[]
 for trim,reading in [(0,'forward'),(0,'reverse'),(16,'forward'),(16,'reverse')]:
  texts=[body[trim:] if reading=='forward' else body[trim:][::-1] for body in bodies]
  assert all(len(s)>=CAP for s in texts)
  readings.append([s[:CAP] for s in texts])
 rng=random.Random(SEED+1);permutations=[list(range(83))]
 for trial in range(NULLS):
  permutation=list(range(83));rng.shuffle(permutation);permutations.append(permutation)
 sequences=[[p[v] for v in sequence] for p in permutations for menu in readings for sequence in menu]
 write(generated/'permutations.json',dict(seed=SEED+1,permutations=permutations[1:]))
 rows,batch_files=native_batch(sequences,bounds,P,A,'actual_null',exe)
 records=[];maxima=[]
 for trial in range(NULLS+1):
  menus=[]
  for setting in range(4):
   selected=rows[(trial*4+setting)*9:(trial*4+setting+1)*9]
   total=sum(r['best_prefix'] for r in selected)
   menus.append(total)
   if trial==0:
    records.append(dict(setting=protocol()['settings'][setting],prefix_sum=total,mean_prefix=total/9,
       messages=[dict(message=name,**{k:r[k] for k in ['best_prefix','survivors']},
                      tested_prefix_labels=CAP,full_prefix32_match=r['survivors'][-1]>0,
                      original_message_labels=len(body),reading_labels=len(body)-(16 if setting>=2 else 0))
                 for name,body,r in zip(names,bodies,selected)]))
  maxima.append(max(menus))
 observed=maxima[0];null=maxima[1:];exceed=sum(value>=observed for value in null);p=(exceed+1)/(NULLS+1)
 write(generated/'actual_readings.json',records);write(generated/'null_maxima.json',dict(prefix_sums=null,means=[n/9 for n in null]))
 paths=[cpp,exe,generated/'buckets.json',generated/'controls.json',generated/'permutations.json',generated/'actual_readings.json',generated/'null_maxima.json']+fixture_files+batch_files+[Path(s['path']) for s in source_records]
 manifest={str(pth.relative_to(OUT)).replace('\\','/'):receipt(pth) for pth in paths}
 winner=max(records,key=lambda r:r['prefix_sum']);status='SIGNAL' if p<=.01 else 'NOTHING'
 result=dict(id='A73',date='2026-10-10',tier=1,status=status,primary_prefix_sum=observed,primary_mean_prefix=observed/9,
             primary_max_null_p=p,exceedances=exceed,nulls=NULLS,null_seed=SEED+1,control_seed=SEED,
             readings=4,prefix_cap=CAP,primary_winner=winner,
             all_reading_means={r['setting']:r['mean_prefix'] for r in records},
             full_prefix32_matches=sum(m['full_prefix32_match'] for r in records for m in r['messages']),
             source_commit=COMMIT,October_engine_identity_verified=False,synthetic_checks=checks,
             initial_state_universe=P-1,settings=protocol()['settings'],native_cases=len(sequences),
             null_summary=dict(minimum_mean=min(null)/9,maximum_mean=max(null)/9,mean_of_maxima=sum(null)/len(null)/9),
             seconds=time.monotonic()-start,limits=protocol()['limits'],regenerate=protocol()['regenerate'],generated_manifest=manifest)
 result['numeric_line']=f'A73 {status}:4 readings x9 messages/cap32; best prefix mean={observed/9:.6f} (sum{observed}); p={p:.3f} ({exceed}/199 exceed); {result["full_prefix32_matches"]}/36 compatible32-label prefixes; synthetic4/4 exact unique states.'
 inputs.update(phase='Actual and199 common-label null menu complete.',Eye_input_read=True,messages=receipt(message_path),
               script=receipt(Path(__file__)),generated_manifest=manifest,
               generated_policy='Ignored source text/native C++/exe and inputs/counts; all bytes/sizes hashed here. Downloaded Rust/source never imported or executed. No rootdocs/map edits or commit.')
 write(OUT/'INPUTS.json',inputs);write(OUT/'RESULT.json',result)
 print(json.dumps(dict(numeric_line=result['numeric_line'],winner=winner['setting'],seconds=result['seconds']),ensure_ascii=True),flush=True)


if __name__=='__main__':main()
