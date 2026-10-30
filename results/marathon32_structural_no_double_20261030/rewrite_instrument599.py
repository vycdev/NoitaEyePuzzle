from pathlib import Path
D=Path(__file__).resolve().parent
p=D/'study599.py';s=p.read_text();s=s.replace('FLOORS=S.FLOORS',"SIX_FLOORS=S.FLOORS\nFLOORS={f:v for f,v in SIX_FLOORS.items() if f!='max_offsets'}")
a=s.index('CELLS=');b=s.index('def rows(',a)
s=s[:a]+'''CELLS=['SND_0','WEAVE_2','BRIDGE_2','LIFT_2']
REFS=['K0','LF4_TC6','QT_TC6_3']
def shape(r):return sum((r['occupancy_'+s]-e)**2/e for s,e in zip(BINS,EYE))
def corner(r):return r['joint'] and 45<=r['S2']<=95 and r['occupancy_1_4']<=6/144 and r['occupancy_5_8']>=8/144
def validate(r):
    assert r['S2']==sum(r['lag_counts'][:32])
    assert r['E8']==(sum(r['lag_counts'][:8])/r['S2'] if r['S2'] else None)
    assert r['joint']==all(r['hits'].values()) and r['group_corner']==corner(r)
    for f,t in FLOORS.items():assert r['hits'][f]==(r[f]>=t and not(f=='closures' and r['closure_status']=='UNKNOWN') and not(f=='triangle_agreements' and r['triangle_failures']))
    assert r['six_joint']==(r['joint'] and r['max_offsets']>=4)
    for name,(a,b) in zip(BINS,S.C.EDGES):assert r['occupancy_'+name]==sum(r['lag_counts'][a:b])/sum(r['opportunities'][a:b])
def classes(q):
    F=set(q['output_class_F']);assert len(F)==41
    masks=[set(range(n)) for n in S.C.OPEN];bc=[v.copy() for v in masks]
    for h in q['H']:
        bc[h['i']].update(range(h['start'],h['end']));bc[h['j']].update(range(h['other_start'],h['other_end']))
    out={}
    for name,mask in [('all',[set() for _ in range(9)]),('b',masks),('bc',bc)]:
        vals=[x for i,seq in enumerate(q['S']) for t,x in enumerate(seq) if t not in mask[i]];n=len(vals);nf=sum(x in F for x in vals);p=41/83
        out['class_n_'+name]=n;out['class_F_fraction_'+name]=nf/n if n else None
        out['class_chisq_'+name]=(nf-n*p)**2/(n*p)+((n-nf)-n*(1-p))**2/(n*(1-p)) if n else None
    return out

def score(q):
    r=S.score(q);r['six_joint']=r['joint'];r['six_hits']=r['hits'].copy();r['hits']={f:r['six_hits'][f] for f in FLOORS};r['joint']=all(r['hits'].values());r['group_corner']=corner(r)
    r['shape_distance']=shape(r);r.update(classes(q))
    r['guards']=q['guards'];r['selected_guards']=q['selected_guards'];r['guard_rate']=q['guards']/1027 if not q['control'] else None
    r['selected_guard_rate']=q['selected_guards']/1027 if not q['control'] else None
    r['rise_ratio']=r['occupancy_5_8']/r['occupancy_1_4'] if r['occupancy_1_4'] else None
    r['late_9_64']=sum(r['lag_counts'][8:])/sum(r['opportunities'][8:]);validate(r)
    return r
''' +s[b:]
s=s.replace('S.validate(r);','validate(r);')
s=s.replace("for f in ('flatness'","z['six_joint_count']=sum(v['six_joint'] for v in vs);z['six_joint_rate']=z['six_joint_count']/n;z['offset_distribution']=dict(collections.Counter(str(v['max_offsets']) for v in vs))\n        for f in ('flatness'")
s=s.replace("*[f'occupancy_{s}' for s in BINS]):z[f]", "*[f'occupancy_{s}' for s in BINS],*[f'class_{stat}_{mask}' for stat in ('F_fraction','chisq') for mask in ('all','b','bc')]):z[f]")
a=s.index('def select(');b=s.index('def table(',a)
s=s[:a]+'''def select(z):
    kills={c:kill(z[c],z['K0']) for c in CELLS};ranking=sorted([c for c in CELLS if not kills[c]],key=lambda c:(rank_distance(z[c]),c));keep=ranking[:3]
    snd=[c for c in ranking if c.startswith('SND_')]
    if snd and snd[0] not in keep:keep=keep[:2]+[snd[0]]
    return dict(kills={c:k for c,k in kills.items() if k},ranking=[dict(cell=c,distance=rank_distance(z[c])) for c in ranking],kept=keep,status='SELECTED' if keep else 'ALL_KILLED')
def classify(o,n,k,paired):
    q=kill(o,k)
    if q:return q
    if n['corner_rate']>=o['corner_rate']:return 'NULL_REACHES'
    joint=o['joint_rate']>=k['joint_rate']-.05
    corner=o['corner_rate']>k['corner_rate'] and paired['corner_vs_K0']['one_sided_p']<=.05
    shape=o['shape_distance']<k['shape_distance'] and paired['shape_vs_K0']['one_sided_p']<=.01
    if o['corner_count']>=7 and corner and paired['corner_vs_null']['one_sided_p']<=.05 and joint:return 'CANDIDATE'
    if joint and (corner or shape):return 'PARTIAL'
    if shape and not joint:return 'FLOOR_TRADEOFF'
    return 'NONE'
def weights(verdict,c):
    host='Letter-dependent' if c and c.endswith('_0') else 'Context'
    other='Context' if host=='Letter-dependent' else 'Letter-dependent'
    return {'CANDIDATE':{host:3,'Heavy':-2,other:-1},'PARTIAL':{host:1,'Heavy':-1},'NONE':{'Heavy':1,'Unknown':-1}}.get(verdict,{})
def finish(rs,z,cells):
    by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');out={}
    for c in cells:
        vals=lambda name,f:[by[name,t][f] for t in ts]
        tests=dict(corner_vs_K0=exact_binary(vals(c,'group_corner'),vals('K0','group_corner')),corner_vs_null=exact_binary(vals(c,'group_corner'),vals(c+'_NULL','group_corner')),shape_vs_K0=exact_sign(vals(c,'shape_distance'),vals('K0','shape_distance')))
        out[c]=dict(verdict=classify(z[c],z[c+'_NULL'],z['K0'],tests),tests=tests,passage_loss_vs_K0=paired_estimate([by['K0',t]['passages']-by[c,t]['passages'] for t in ts],599700001+cells.index(c)))
    alive=[c for c in cells if not kill(z[c],z['K0'])]
    best=sorted(alive,key=lambda c:(-z[c]['corner_count'],-z[c]['joint_count'],z[c]['shape_distance'],c))[0] if alive else None
    overall=out[best]['verdict'] if best else ('DOUBLES_KILL' if cells and all(out[c]['verdict']=='DOUBLES_KILL' for c in cells) else 'FLOOR_KILL')
    return dict(verdict=overall,best_cell=best,cells=out,weights=weights(overall,best))
''' +s[b:]
s=s.replace('Floor hits P/X/O/C/NC/T','Five floor hits P/X/C/NC/T')
s=s.replace("'joint','group_corner'","'joint','six_joint','group_corner'")
s=s.replace("'E1W1_run13','E1W1_mask']", "'E1W1_run13','E1W1_mask','max_offsets',*[f'class_{stat}_{mask}' for stat in ('F_fraction','chisq') for mask in ('all','b','bc')]]")
a=s.index('def tape_effect(');b=s.index('def pilot(',a);s=s[:a]+s[b:]
s=s.replace("vals('RAIL_4','occupancy_1_4')","vals('QT_TC6_3','occupancy_1_4')").replace('(2+len(selection[\'kept\']))','(len(REFS)+len(selection[\'kept\']))').replace(";tape_effect(ss,'pilot')",'').replace("verdict=finish(ss,z,cells,not sel['real_survives'])","verdict=finish(ss,z,cells)").replace(";tape_effect(ss,'main')",';hypothesis(ss,z,cells)')
a=s.index("if __name__=='__main__'")
s=s[:a]+'''def hypothesis(rs,z,cells):
    by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');out={}
    for i,c in enumerate(cells):
        out[c]={}
        for j,f in enumerate(('triangle_agreements','joint','six_joint','S2','occupancy_1_4','occupancy_5_8')):
            out[c][f]=paired_estimate([int(by[c,t][f])-int(by['QT_TC6_3',t][f]) if isinstance(by[c,t][f],bool) else by[c,t][f]-by['QT_TC6_3',t][f] for t in ts],599800000+100*i+j)
        out[c]['triangle_hit']=paired_estimate([int(by[c,t]['hits']['triangle_agreements'])-int(by['QT_TC6_3',t]['hits']['triangle_agreements']) for t in ts],599800090+i)
    save('GUARD_HYPOTHESIS.json',dict(contrasts=out,interpretation='Paired guard-free mechanism minus QT_TC6_3; action, reader and delay also differ. Identifies mechanism effect under this source, not guard-only causality. A guard added to any structural arm is identically inactive.'))
if __name__=='__main__':{'pilot':pilot,'main':main}[sys.argv[1]]()
'''
p.write_text(s)
