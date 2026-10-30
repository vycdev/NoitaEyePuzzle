from common import *
import subprocess
s=ROOT/'enumerate_n9_531.cpp';raw=s.read_text()
# Sample disjoint domains/filter and decode work every256 reader/shuffle blocks.
raw=raw.replace('uint64_t all_combinations=0','double setup_time=0, decode_time=0; uint64_t sampled=0; chrono::steady_clock::time_point t0,t1; bool sample=false;\n uint64_t all_combinations=0')
raw=raw.replace('++blocks;','++blocks; sample=(blocks%256==0);if(sample){t0=chrono::steady_clock::now();++sampled;}')
raw=raw.replace('for(const auto &u0:filtered[0]){','if(sample){t1=chrono::steady_clock::now();setup_time+=chrono::duration<double>(t1-t0).count();}\n   for(const auto &u0:filtered[0]){')
raw=raw.replace('}while(next_permutation', 'if(sample)decode_time+=chrono::duration<double>(chrono::steady_clock::now()-t1).count();\n  }while(next_permutation')
raw=raw.replace('cerr<<"{\\"N\\":"<<n', 'cerr<<"{\\"sampled_blocks\\":"<<sampled<<",\\"sampled_setup_seconds\\":"<<setup_time<<",\\"sampled_decode_seconds\\":"<<decode_time<<",\\"N\\":"<<n')
(ROOT/'generated/profile613.cpp').write_text(raw)
save('ENUMERATOR_STAGE_START.json',clock('enumerator_stage_before_profile'))
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'generated/profile613.cpp'),'-o',str(ROOT/'generated/profile613')],check=True)
old=REPO/'results/language_prior_n9_calibration_20261030/generated/solver/547100000_L13.native'
p=subprocess.run([str(ROOT/'generated/profile613'),str(old),str(ROOT/'generated/profile613.tsv')],capture_output=True,text=True,check=True)
save('PROFILE.json',dict(status='COMPLETE',packet='547100000_L13',profile=json.loads(p.stderr),instrumentation='Every256thblock samples exact domain+filter and tupledecode work; others unchanged.',checkpoint=clock('profile_checkpoint')))
print(p.stderr,flush=True)
