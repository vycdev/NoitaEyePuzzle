"""Add an UNKNOWN-only awake guard around the unchanged exact metric loops."""
from sd1151_common import *
def main():
 p=G/'pinned/scripts/cy1135_metrics.cpp';s=p.read_text();s=s.replace('#include "rt1065_native.cpp"','#include "../generated/sd1151/pinned/scripts/rt1065_native.cpp"\n#include <chrono>')
 anchor='using Geo=array<int,7>;'
 s=s.replace(anchor,'static chrono::steady_clock::time_point sd_deadline;\nstatic unsigned long long sd_ticks;\nstatic void sd_check(){if((++sd_ticks&1023)==0 && chrono::steady_clock::now()>sd_deadline)throw 1151;}\n'+anchor)
 s=s.replace('for(auto e:adj[v]){','for(auto e:adj[v]){sd_check();')
 s=s.replace('extern "C" int cy_metrics(const int*ct,const int*lens,const int*copies,int nc,int*out){','extern "C" int cy_metrics(const int*ct,const int*lens,const int*copies,int nc,int*out){\n sd_deadline=chrono::steady_clock::now()+chrono::milliseconds(1000);sd_ticks=0;try{')
 s=s.replace('int gx=tables[83*b+x],fx=tables[83*a+x];','sd_check();int gx=tables[83*b+x],fx=tables[83*a+x];')
 assert s.endswith('return 0;\n}\n')
 s=s[:-2]+'}catch(int){return -2;}\n}\n'
 (ROOT/'scripts/sd1151_metrics.cpp').write_text(s)
 write(R/'METRIC_GUARD1151.json',dict(original=pin(p),guarded=pin(ROOT/'scripts/sd1151_metrics.cpp'),cap_seconds=1,semantics='Every completed count is the identical exact original algorithm and threshold. Overflow or time exhaustion returnsUNKNOWN, never a zero metric or rejection. Cheap exact length/fork/mask/no-double/support/flatness failures bypass expensive unnecessary detector counts.',interrupted_owned_sessions=[2564,13990],qualification='The unguarded source query on N_WORD failed to return within its call budget; its incomplete row was not published or counted. It was interrupted through its owned session. The price helper was separately interrupted during repeated book tokenization and resumes completed design rows with a token cache. An exact-command pgrep attempt was denied by the sandbox and returned no process list; no other process was inspected or signalled.'))
if __name__=='__main__':main()
