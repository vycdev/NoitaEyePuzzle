"""Report-only wider WF hole/offset timing. Never changes the frozen main menu."""
from common725 import *
from reference725 import inverse
import statistics
assert read(D/'SUMMARY.json')['verdict']=='GATE_PASS'
assert (D/'FROZEN_EYE_PROTOCOL.json').exists()
left=clock('stage5_wider_before',reserve=1800)
plan={'status':'REPORT_ONLY','wide_grid':{'holes':list(range(42)),'offsets':list(range(41)),'canonicalization':'hole counts>=41 all have no active sites; offsets modulo41','alphabets':'holes0..38 admit1..41; holes39..41 admit1..3 because later generator/inverse choices coincide','null':'main uniform_1, chosen before this sweep; not a fresh inferential sample','cap_seconds_per_batch':180},'arbitrary_deck':{'geometry':'WF11','alphabet_search_maximum':41,'source':'one fresh EN TB3/A+BE3 case','deck_shuffle_seed':725700001,'null_seed':725700002,'seconds_each':600},'primary_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'scoreboard_weight':0,'Eye_bits_removed':0}
trial=725700000
while trial%9>=3:trial+=1
plan['arbitrary_deck']['source_trial']=trial
save(D/'STAGE5_PLAN.json',plan)
W=G/'stage5';W.mkdir(exist_ok=True)
def wide_actions(h,g):
    result=[]
    for a in range(41):
        p=list(range(83));hole={(g+a//3+j)%41 for j in range(h)}
        active=[(g+h+j)%41 for j in range(41) if (g+h+j)%41 not in hole]
        for i,x in enumerate(active):
            p[2*x]=2*active[(i+1)%len(active)]
            p[2*x+1]=2*active[(i-1)%len(active)]+1
        if a==0:u=list(range(83));v=u
        elif a==1:u=p;v=p
        elif a==2:u=inverse(p);v=u
        else:u=p;v=inverse(p)
        result.append([[(x+1)%83 for x in u],[(x+1)%83 for x in v]])
    return result
t=time.monotonic();metadata=[];signatures=set();groups=[[],[]];frozen={q['id']:q['actions'] for q in read(G/'geometry.json')}
with (W/'wide_geometry.txt').open('w') as f:
    f.write(str(42*41)+'\n')
    for h in range(42):
        for g in range(41):
            q=wide_actions(h,g);name=f'WF_h{h:02d}_g{g:02d}';index=len(metadata);amax=41 if h<=38 else 3
            if h in (5,13) and g in (24,32):assert q==frozen['WF'+str(int(h==5))+str(int(g==32))]
            if h<=38:assert all(q[a][0]!=q[a][1] for a in range(3,41))
            else:assert all(q[a][0]==q[a][1] for a in range(3,41))
            signature=hashlib.sha256(bytes(x for a in q[:amax] for u in a for x in u)).hexdigest()
            signatures.add((amax,signature));groups[h>=39].append(index)
            metadata.append({'id':name,'holes':h,'offset':g,'max_alphabet':amax,'action_sha256':signature})
            f.write(name+'\n')
            for a in q:
                for u in a:f.write(' '.join(map(str,u))+'\n')
generation=time.monotonic()-t
save(D/'WIDER_GRID.json',{'status':'REPORT_ONLY','cells':len(metadata),'distinct_geometry_signatures':len(signatures),'rows':metadata})
S=next(q['S'] for q in read(G/'null_inputs.json') if q['id']=='uniform_1');results=[]
for j,(cells,amax) in enumerate(zip(groups,(41,3))):
    clock('stage5_wider_batch'+str(j)+'_before')
    inp=W/('wide_input_'+str(j)+'.txt');out=W/('wide_output_'+str(j)+'.json')
    inp.write_text(' '.join(map(str,[len(cells),*cells,1,amax,len(S)]))+'\n'+'\n'.join(' '.join(map(str,[len(s),*s])) for s in S)+'\n')
    t=time.monotonic();r=subprocess.run(['nice','-n','10',str(G/'solver725'),str(W/'wide_geometry.txt'),str(inp),str(out),'180','none'],env=env(),capture_output=True,text=True,check=True,timeout=190)
    (W/('wide_stderr_'+str(j)+'.log')).write_text(r.stderr)
    z=read(out);assert z['complete'] and not z['keys']
    results.append({'alphabets':[1,amax],'cells':len(cells),'seconds_process':time.monotonic()-t,'seconds_search':z['seconds'],'nodes':z['nodes'],'accepted_keys':0})
proxy={}
for kind in ('K0','protected','uniform'):
    rows=[]
    for q in read(D/'NULL_ROWS.json'):
        if q['kind']!=kind:continue
        z=read(G/'nulls'/q['id']/'result.json');times=[c['seconds'] for c in z['cells'] if c['geometry'].startswith('WF')]
        rows.append(statistics.mean(times)*1599)
    proxy[kind]={'mean_seconds':statistics.mean(rows),'median_seconds':statistics.median(rows),'minimum_seconds':min(rows),'maximum_seconds':max(rows),'assumption':'scale the four original WF dial-cell timings to1599wide full-alphabet cells; different hole widths can have very different cost; not an Eye timing guarantee'}
save(D/'WIDER_TIMING.json',{'status':'REPORT_ONLY','geometry_generation_seconds':generation,'cells':1722,'full_alphabet_cells':1599,'degenerate_small_alphabet_cells':123,'distinct_geometry_signatures':len(signatures),'batches':results,'total_process_seconds':sum(x['seconds_process'] for x in results),'total_nodes':sum(x['nodes'] for x in results),'accepted_keys':0,'conditional_Eye_cost_proxies':proxy,'scope':'one known uniform-null ciphertext, not Eye data and not family exclusion','grid_input_bytes':(W/'wide_geometry.txt').stat().st_size,'grid_input_sha256':sha(W/'wide_geometry.txt')})
clock('stage5_wider_checkpoint')
