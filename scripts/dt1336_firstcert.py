"""Replay early physical-certificate keys without changing frozen search calls.

Observation-only instrumentation writes each first-seen physical plaintext. Work affects output
checkpoints, never proposals or RNG before that first certificate. These replays
are diagnostics and are not counted as additional seeds or benchmark work.
"""
from dt1336_run import *
priority();clock('first_certificate_replay_before');assert not active()
source=(ROOT/'scripts/dt1336_exchange.cpp').read_text()
source=source.replace('#include "../generated/dt1336/base.cpp"','#include "'+str(G/'base.cpp')+'"')
source=source.replace('auto consider=[&]','map<string,int> certtexts;auto consider=[&]')
source=source.replace('Eval e=evaluate(k);if(e.score','Eval e=evaluate(k,true);if(e.score')
old='if(e.valid==total&&e.known==known){'
new=old+'string id;for(auto&row:e.text)for(int x:row)id.push_back(char(x+1));if(certtexts.emplace(id,1).second)save(string(argv[5])+".cert"+to_string(at)+"_"+to_string(certtexts.size()),k,e,at,0,0,at,at);'
assert source.count(old)==1;source=source.replace(old,new);(G/'first_exchange.cpp').write_text(source)
source=(G/'base.cpp').read_text().replace('#include <algorithm>','#include <algorithm>\n#include <map>')
source=source.replace('evaluate(current)','evaluate(current,true)').replace('evaluate(cand)','evaluate(cand,true)')
old='while(fixed?iterations<work:elapsed()<cap){'
new='map<string,int> certtexts;auto capture=[&](long long at){string id;for(auto&row:ce.text)for(int x:row)id.push_back(char(x+1));if(certtexts.emplace(id,1).second)save(string(argv[3])+".cert"+to_string(at)+"_"+to_string(certtexts.size()),current,ce,at,accepted,restarts,at,at);};if(ce.valid==total&&ce.known==known)capture(0);'+old
assert source.count(old)==1;source=source.replace(old,new)
old='if(ce.valid==total&&ce.known==known&&(!havecert||ce.lm>certbest.lm)){'
new='if(ce.valid==total&&ce.known==known)capture(iterations+1);'+old
assert source.count(old)==1;source=source.replace(old,new);(G/'first_base.cpp').write_text(source)
child(['clang++','-O3','-std=c++17',G/'first_exchange.cpp','-o',G/'first_exchange'],'compile_first_exchange',120)
child(['clang++','-O3','-std=c++17',G/'first_base.cpp','-o',G/'first_base'],'compile_first_base',120)
rows=[]
for arm in('A','B','C'):
    original=read(R/f'GRADE_en50_{arm}.json')['rows'];jobs=[]
    for r in original:
        tag=r['tag'];upper=min(c['proposals']for c in r['curve']if c['success'])
        if arm=='C':upper=min(upper,int(r['first_certificate_proposal'])+1)
        oldargs=runargs(tag,arm,upper);op=G/'outputs'/(tag+'_'+arm+'_audit2')
        if arm=='C':oldargs[0]=G/'first_base';oldargs[3]=op
        else:oldargs[0]=G/'first_exchange';oldargs[5]=op
        jobs.append((tag+'_'+arm+'_first_audit',oldargs))
    batch(jobs,240)
    # Audit outputs sealed before evaluating their first-certificate keys.
    candidates=[p for r in original for p in G.glob('outputs/'+r['tag']+'_'+arm+'_audit2.cert*')]
    dump('FIRST_SEAL_'+arm,dict(outputs=[pin(p)for p in candidates]))
    for r in original:
        tag=r['tag'];p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'));cc=[]
        for path in G.glob('outputs/'+tag+'_'+arm+'_audit2.cert*'):
            o=parse(path);cc.append(dict(proposals=o['proposals'],**metrics(p,o,a)))
        cc.sort(key=lambda x:x['proposals']);assert cc and any(c['success']for c in cc)
        if arm!='C':assert cc[0]['proposals']==r['exchange']['first_certificate_proposal']
        first=next(c for c in cc if c['success']);rows.append(dict(tag=tag,arm=arm,first_owner_certificate_proposals=first['proposals'],first_physical_correct=cc[0]['correct'],first_physical_proposals=cc[0]['proposals'],distinct_physical_plaintexts=len(cc),candidates=cc))
dump('FIRST_CERTIFICATES',dict(status='PASS',rows=rows,observation_only=True,not_extra_seeds=True,frozen_solver_unchanged=pin(ROOT/'scripts/dt1336_exchange.cpp')==read(R/'FREEZE.json')['code'],instrumented_sources=[pin(G/'first_exchange.cpp'),pin(G/'first_base.cpp')]))
clock('first_certificate_replay_checkpoint');print(json.dumps(rows),flush=True)
