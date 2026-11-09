"""Corrected S3roots on the exact1230cohort;100fresh controls before bytes."""
from m111_1233_late_models import *
from m111_1233_root import pattern_certificate
import ast
nodes=[n for n in ast.parse((G/'pins/s3c1230_base_root.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='matching'];exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned1230matching','exec'),globals())
@lru_cache(None)
def images(law):
    aa=bridge_actions(law);sets=[set(range(27))]
    for t in range(1,max(L)):
        prev=sets[-1];sets.append({p[x]for _,p,_ in aa for x in prev})
        if len(sets[-1])==83:sets.extend([sets[-1]]*(max(L)-len(sets)));break
    return [sum(1<<x for x in s)for s in sets]
def rootR(d,ct):
    _,forks=geometry()
    for(a,b),f in forks.items():
        for t in range(f):
            if ct[a][t]!=ct[b][t]:return dict(status='REJECTS',certificate=dict(reason='COMMON_PREFIX',cells=[[a,t],[b,t]],values=[ct[a][t],ct[b][t]]))
        if ct[a][f]==ct[b][f]:return dict(status='REJECTS',certificate=dict(reason='FIRST_FORK_INJECTIVITY',cells=[[a,f],[b,f]],glyph=ct[a][f]))
    im=images(d['law']);dom={g:(1<<83)-1 for row in ct for g in row}
    for b,row in enumerate(ct):
        for t,g in enumerate(row):
            dom[g]&=im[t]
            if not dom[g]:return dict(status='REJECTS',certificate=dict(reason='EMPTY_REACHABLE_IMAGE',cell=[b,t],glyph=g))
    match,bad=matching(dom)
    if match is None:return dict(status='REJECTS',certificate=dict(reason='HALL',unmatched=bad,domains={str(g):hex(v)for g,v in dom.items()}))
    return dict(status='SURVIVES',necessary_only=True,full_SAT=False,mask_ties_in_full_CSP=True)
def rootOwn(d,ct):
    r=rootR(d,ct)
    if r['status']=='REJECTS':return r
    for w in windows():
        c=pattern_certificate(ct[w['i']][w['start']:w['end']],ct[w['j']][w['other_start']:w['other_end']],[[w['i'],w['start']],[w['j'],w['other_start']],w['length']])
        if c:return dict(status='REJECTS',certificate=dict(clause=w['clause'],**c))
    if ct[5][54]!=ct[7][58]:return dict(status='REJECTS',certificate=dict(reason='STATE_BRIDGE_TIED_ENTRY',cells=[[5,54],[7,58]],values=[ct[5][54],ct[7][58]]))
    return dict(status='SURVIVES',necessary_only=True,full_SAT=False,intrinsic_latent_copies=True)
def verdict(rows):
    e=rows[0]['status'];ps=[r['status']for r in rows[1:]]
    if e=='SURVIVES':return'EYE_SURVIVES'
    if all(p=='REJECTS'for p in ps):return'DIES_WITH_PARENTS'
    if all(p=='SURVIVES'for p in ps):return'EYE_ONLY_DEATH'
    return'UNKNOWN'
def freeze():
    setup();clock('late_root_freeze');pushed('LATE_ADMISSION1233');eligible=read(R/'LATE_ADMISSION1233.json')['admitted'];pins=read(R/'CORRECTED_PINS1233.json')
    dump('LATE_ROOT_FREEZE1233',dict(utc=utc(),eligible=eligible,code=pin(Path(__file__)),pins=pins,R='109opening+17maskties;exactunrestrictedreachableimagesandcommoninverse-namingHallmatching,plusprefixinjectivity. Necessaryrelaxation;maskstatecouplingnotfullypropagated.',own='Rplusactual18S3inneractionwordbijectionsandonebridgeentryequality. No legacy34copy, no literal surface copy, no specific canonical neutral-word placement.',controls='100fresh positives/model;100initial-prefixsingle-cell faults;100singlecopiedtargetcellpatternfaults withnoadjacentdoublesintroduced.Allmustpassbeforeactualaccess.',seeds=1233005220000,Eye_scope='Once read onlyctfromexactpinned1230Eyecontainerand8parents;do not execute its PFX model. Compare priorEye ct for framing qualification, not for another cipher trial.',legacy_Eye_pin=[json.loads(s)['local']for s in(R/'ACTUAL_ACCESS1233.jsonl').read_text().splitlines()if json.loads(s)['call']=='ROOT_FREEZE1233_R3'and json.loads(s)['label']=='Eye'][0]));checkpoint('stage3 freeze corrected admitted roots and exact1230cohort')
def controls():
    setup();pushed('LATE_ROOT_FREEZE1233');clock('late_root_controls');eligible=set(read(R/'LATE_ROOT_FREEZE1233.json')['eligible']);rows=[]
    for d in late_designs():
        if d['name']not in eligible:continue
        rr=[]
        for j in range(100):
            if j%20==0:clock('late_root_positive:'+d['name']);disk('late_root_positive',False)
            p=late_source(d,1233005220000+d['index']*1000+j);ct=bridge_encode(d,p['sigma'],p['latent']);a=rootR(d,ct);b=rootOwn(d,ct);assert a['status']==b['status']=='SURVIVES'
            f=[row.copy()for row in ct];f[1][0]=(f[1][0]+1)%83;fr=rootR(d,f);assert fr['status']=='REJECTS'
            w=windows()[0];x=ct[w['i']][w['start']:w['end']];y=ct[w['j']][w['other_start']:w['other_end']];pair=next(((u,v)for u in range(len(x))for v in range(u+1,len(x))if x[u]==x[v]),None);bad=[row.copy()for row in ct]
            if pair:
                u,v=pair;t=w['other_start']+v;neighbors={bad[w['j']][t-1],bad[w['j']][t+1],bad[w['j']][t]};bad[w['j']][t]=next(g for g in range(83)if g not in neighbors)
            else:bad[w['j']][w['other_start']+3]=y[0]
            assert all(a!=b for row in bad for a,b in zip(row,row[1:]));br=rootOwn(d,bad);assert br['status']=='REJECTS';rr.append(dict(case=j,R=a['status'],own=b['status'],prefix_fault=fr,copy_fault=br))
        q=G/'outputs'/('late_root_controls_'+d['name']+'.json');write(q,rr);rows.append(dict(name=d['name'],positives=100,prefix_deaths=100,copy_deaths=100,receipt=pin(q)));print('LATE_ROOT_CONTROLS',d['name'],100,flush=True)
    dump('LATE_ROOT_CONTROLS1233',dict(utc=utc(),rows=rows));checkpoint('stage3 corrected root positives and nonadjacent faults pass')
def actual():
    setup();pushed('LATE_ROOT_FREEZE1233');pushed('LATE_ROOT_CONTROLS1233');clock('late_root_actual');disk('late_root_actual');spec=read(R/'LATE_ROOT_FREEZE1233.json');pins=spec['pins'];sources=[dict(label='Eye',**pins['Eye'])]+pins['parents'];packets=[];layout=[]
    for m in sources:
        p=ROOT/m['path'];assert pin(p)=={k:m[k]for k in('path','bytes','sha256')};data=read(p);ct=data['ct'];assert list(map(len,ct))==L;local=G/'inputs'/('corrected_'+m['label']+'.json');write(local,dict(ct=ct));packets.append((m['label'],ct));s3=[pattern(ct[w['i']][w['start']:w['end']])==pattern(ct[w['j']][w['other_start']:w['other_end']])for w in windows()];pairs=list(itertools.combinations(range(3),2))+list(itertools.combinations(range(3,9),2));lit=[(a,b)for a,b in pairs if ct[a][ENTRY[a]]==ct[b][ENTRY[b]]];layout.append(dict(packet=m['label'],S3=sum(s3),anchor_nonliteral=18-len(lit),literal_pairs=lit,local=pin(local)));event('ACTUAL_ACCESS1233',dict(utc=utc(),call='LATE_ROOT_FREEZE1233',label=m['label'],source=m['path'],local=pin(local)))
    old=read(ROOT/spec['legacy_Eye_pin']['path'])['ct'];dump('CORRECTED_LAYOUT1233',dict(utc=utc(),rows=layout,prior_Eye_ct_identical=old==packets[0][1],old_cohort_preserved=True));eligible=set(spec['eligible']);rows=[]
    for d in late_designs():
        if d['name']not in eligible:continue
        a=[dict(packet=n,**rootR(d,ct))for n,ct in packets];b=[dict(packet=n,**rootOwn(d,ct))for n,ct in packets];row=dict(name=d['name'],index=d['index'],R_label=verdict(a),own_label=verdict(b),R=a,own=b);rows.append(row);print('LATE_ROOT',d['name'],row['R_label'],row['own_label'],flush=True)
    retained=[r['name']for r in rows if r['R'][0]['status']==r['own'][0]['status']=='SURVIVES'];dump('LATE_ROOTS1233',dict(utc=utc(),rows=rows,retained=retained,R_counts=dict(collections.Counter(r['R_label']for r in rows)),own_counts=dict(collections.Counter(r['own_label']for r in rows)),Eye_contrast=any((r['R'][0]['status']=='SURVIVES'and sum(x['status']=='REJECTS'for x in r['R'][1:])>=6)or(r['own'][0]['status']=='SURVIVES'and sum(x['status']=='REJECTS'for x in r['own'][1:])>=6)or r['own_label']=='EYE_ONLY_DEATH'for r in rows),necessary_roots_not_SAT=True));checkpoint('stage3 corrected Eye and exact1230parent root labels')
if __name__=='__main__':globals()[sys.argv[1]]()
