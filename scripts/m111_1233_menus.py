"""Frozen ending menus, fixed literal namings, and full A27v3 diagnostics."""
from m111_1233_late_models import *
from m111_1233_late_native import source_legal
from m111_1233_readability import features
def menus():
    words=collections.Counter(w for _,s in corpus('EN')for w in s.split());chars=collections.Counter(c for _,s in corpus('EN')for c in s if c!=' ');out={}
    for n in(1,2):
        ends=collections.Counter()
        for w,f in words.items():
            if len(w)>=n:ends[w[-n:]]+=f
        if n==1:
            real=[w for w,_ in ends.most_common(6)];used=set(real);decoy=[]
            for w in real:
                c=min((c for c in ABC[:26]if c not in used),key=lambda c:(abs(chars[c]-chars[w]),c));decoy.append(c);used.add(c)
            match=[dict(real=a,decoy=b,background_counts=[chars[a],chars[b]])for a,b in zip(real,decoy)]
        else:
            real=[]
            for w,_ in ends.most_common():
                if w!=w[::-1]and w[::-1]not in real:real.append(w)
                if len(real)==6:break
            decoy=[w[::-1]for w in real];match=[dict(real=a,decoy=b,same_length=True,same_letter_multiset=True)for a,b in zip(real,decoy)]
        out[str(n)]=dict(real=real,decoy=decoy,matching=match)
    return out
def literal_sigma(term):return sorted(range(83),key=lambda x:(hashlib.sha256(('M111-ending:'+term+':'+str(x)).encode()).digest(),x))
def literal_read(d,ct,sig):
    aa=bridge_actions(d['law']);z=[];bad=[]
    for b,row in enumerate(ct):
        h=list(sig);zz=[]
        for t,g in enumerate(row):
            slot=h.index(g)
            if slot>=27:bad.append([b,t,g,slot])
            # Outside slots are a tagged diagnostic quotient, never repaired
            # plaintext or a physical decode. Their scores cannot count.
            a=slot%27;zz.append(a)
            for x,y in aa[a][2]:h[x],h[y]=h[y],h[x]
        z.append(zz)
    p=render(d,z);valid=not bad
    if valid:assert late_replay(d,0,sig,p)==ct
    return p,z,bad,valid
def predicted_ending(d,z,p):
    n=int(d['kind'][-1]);row=z[1];t=49
    while t<len(row):
        if row[t]==26:t+=1;continue
        end=t
        while end<len(row)and row[end]!=26:end+=1
        if end-t>=n:return dict(cells=[[1,j]for j in range(end-n,end)],text=''.join(ABC[p[1][j]]for j in range(end-n,end)))
        t=end
    return dict(cells=[],text=None)
def freeze():
    setup();clock('crib_menu_freeze');pushed('LATE_ROOTS1233');retained=set(read(R/'LATE_ROOTS1233.json')['retained']);ds=[d for d in late_designs()if d['name']in retained and d['kind'].startswith('ENDING')];ms=menus();layout=read(R/'CORRECTED_LAYOUT1233.json')
    dump('CRIB_MENU_FREEZE1233',dict(utc=utc(),models=ds,menus=ms,code=pin(Path(__file__)),inputs=[dict(label=r['packet'],**r['local'])for r in layout['rows']],method='For eachof6realand6matcheddecoyendings,fixoneglobal83symbolnamingbysortingSHA256(M111-ending:term:site);orientation0. No naming fit, no crib repair, no per-position naming. Decode all1027cells;recordeveryoutsidereadslot. FullquotientprojectionA27v3scoreisdiagnosticunlessALLpositionsvalidandindependentreencryptionexact.',cell_rule='Firstpost49wordinbody1withatleast1/2letters:thefinal1/2surfacelettersarethepredictedvariablecells. Comparethetermthere;neverforceit. Modelspacewordboundariesareinferredunderthefixedkey,notfittedtoEye.',matching='Equalmenusizeandlength. Width2reverseanagramsmatchlettermultisets;width1nearestbackgroundfrequencywithoutreplacement,countsreported.',readable='Onlycompletephysicaldecode+unchangedA27v3acceptance;source-lawandcribmatchreportedseparately. Anyphysicallyvalidreadabletextisreported evenifitdisagreeswiththesourcehypothesis.',gold='Two knownliteralkeys/model(real0,decoy0),freshlegalplantsafterthisfreeze. All1027charactersandindependentreencryptionmustpassbeforeactualbytes.',gold_seeds=1233005390000,authority='StandingownerTier1deterministicliteral-keyexemptionandtaskfixed-keycribmenuoption;no fitted Eye key or recovery-gate bypass.'));checkpoint('main freeze real and decoy ending menus fixed literal keys')
def gold():
    setup();pushed('CRIB_MENU_FREEZE1233');spec=read(R/'CRIB_MENU_FREEZE1233.json');rows=[]
    for d in spec['models']:
        mm=spec['menus'][d['kind'][-1]]
        for j,term in enumerate((mm['real'][0],mm['decoy'][0])):
            a=late_source(d,1233005390000+d['index']*1000+j);sig=literal_sigma(term);ct=bridge_encode(d,sig,a['latent']);p,z,bad,valid=literal_read(d,ct,sig);assert valid and p==a['plaintext']and late_replay(d,0,sig,p)==ct;f=features(p);rows.append(dict(name=d['name'],term=term,correct=1027,invalid=0,reencryption=True,score=f['score']))
    dump('CRIB_GOLD1233',dict(utc=utc(),rows=rows,characters=1027*len(rows),gate_credit=0));checkpoint('main literal ending-key controls pass')
def actual():
    setup();pushed('CRIB_MENU_FREEZE1233');pushed('CRIB_GOLD1233');clock('crib_literal_actual');disk('crib_literal_actual');spec=read(R/'CRIB_MENU_FREEZE1233.json');rows=[]
    for inp in spec['inputs']:
        q=ROOT/inp['path'];assert pin(q)=={k:inp[k]for k in('path','bytes','sha256')};ct=read(q)['ct'];event('ACTUAL_ACCESS1233',dict(utc=utc(),call='CRIB_MENU_FREEZE1233',label=inp['label'],source=inp['path']))
        for d in spec['models']:
            mm=spec['menus'][d['kind'][-1]]
            for bank in('real','decoy'):
                for j,term in enumerate(mm[bank]):
                    p,z,bad,valid=literal_read(d,ct,literal_sigma(term));f=features(p);pr=predicted_ending(d,z,p);tag='literal_'+d['name']+'_'+inp['label']+'_'+bank+'_'+str(j);op=G/'outputs'/(tag+'.json');write(op,dict(plaintext_projection=p,latent_projection=z,invalid_positions=bad,physical_decode=valid,predicted_ending=pr,features=f));row=dict(name=d['name'],packet=inp['label'],bank=bank,term=term,invalid=len(bad),physical_decode=valid,source_legal=bool(valid and source_legal(d,z)),crib_match=pr['text']==term,predicted_cells=pr['cells'],A27=f,readable=bool(valid and f['accepted_v3']),output=pin(op));rows.append(row)
                    if inp['label']=='Eye'and row['readable']:print('READABLE_LITERAL_EYE',row,flush=True)
    dump('CRIB_MENUS1233',dict(utc=utc(),rows=rows,total=len(rows),Eye_trials=sum(r['packet']=='Eye'for r in rows),physical_decodes=sum(r['physical_decode']for r in rows),accepted_projections=sum(r['A27']['accepted_v3']for r in rows),readable=sum(r['readable']for r in rows),fitted_keys=0,owner_gate_credit=0));checkpoint('main ending menus Eye and exact1230parents complete');print('CRIBS',len(rows),'physical',sum(r['physical_decode']for r in rows),'readable',sum(r['readable']for r in rows),flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
