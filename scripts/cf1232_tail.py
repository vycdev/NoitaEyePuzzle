"""Requested MARATHON110 copy-free roots; no recovery or admission promotion."""
from cf1232_root import *
def controls():
    setup();clock('stage5_prechecks');pushed('RESERVATIONS1232')
    layoutmeta=read(ROOT/'results/marathon110_1228_20261109/PHYSICAL_LAYOUT1228.json')['artifact'];p=ROOT/layoutmeta['path'];assert pin(p)==layoutmeta
    x=read(p);assert set(x)=={'names','physical_row_lengths','body_trigram_coordinates','drop'}
    write(G/'inputs/physical_layout.json',x)
    classes=classes_for();assert sum(len(c)-1 for c in classes)==126
    assert sum(len(c)-1 for c in classes_for(opening=True,mask=False))==109
    assert classes_for(range(18))==original_s3()['classes']
    dump('COPYFREE_SKELETON1232',dict(opening_ties=109,mask_ties=17,copy_ties=0,equality_rank=126,classes=classes,removed_copy_independent_ties=252,framing=original_s3()['framing'],full_S3_reconstruction_exact=True))
    comp=run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/cf1232_root_native.cpp','-o',str(G/'root1232.dylib')],'build_root',120);assert comp['code']==0,comp
    rows=[];replays=[]
    for j,d in enumerate(selected()):
        for i in range(50):
            if i%10==0:clock('root_positive:'+d['name']);disk('root_positive')
            seed=6123200000+j*1000+i;lang=('EN','FI')[i%2];pt,prov=source(lang,seed,classes);checksum(d,pt);k,sig=draw(6123300000+j*1000+i,d);ct=encode(d,k,sig,pt)
            assert replay(d,k,sig,pt)==ct
            assert all(len({pt[b][t] for b,t in cl})==1 for cl in classes)
            rr,dom=native_keyroot(d,k,ct,classes);assert rr['status']=='SURVIVES',(d['name'],i,rr)
            inv={g:z for z,g in enumerate(sig)};assert all(dom[g]>>inv[g]&1 for g in dom)
            packet=G/f'inputs/positive_{d["name"]}_{i}.json';write(packet,dict(design=d,seed=seed,language=lang,plaintext=pt,key=k,sigma=sig,ct=ct,provenance=prov))
            rows.append(dict(design=d['name'],i=i,seed=seed,language=lang,status='SURVIVES',true_inverse_retained=True,physical_cells=1027,packet=pin(packet)))
            if i<2:
                for kk,cls in [(k,classes),((k+1)%16,classes),(k,classes_for(range(18)))]:
                    ar,ad=native_keyroot(d,kk,ct,cls);br,bd=reference(d,kk,ct,cls);assert (ar['status']=='SURVIVES')==br and ad==bd
                    replays.append(dict(design=d['name'],i=i,key=kk,equalities=sum(len(c)-1 for c in cls),status=ar['status'],all_domains_exact=True))
        print('CONTROLS',d['name'],'50/50',flush=True)
    dump('ROOT_CONTROLS1232',dict(utc=utc(),status='PASS',plants=len(rows),per_core=50,characters=1027*len(rows),rows=rows,native_python_checks=replays,layout_only=pin(G/'inputs/physical_layout.json'),layout_has_ciphertext=False,native_library=pin(G/'root1232.dylib'),compile=comp,gate_credit=False))
    # Prospective window order and independent/cumulative tests are fixed here.
    # This is an explicitly authorized necessary root diagnostic for the seven
    # admission-failed designs, never an unknown-key recovery permission.
    freeze=dict(utc=utc(),scope='Stage5(b)seven MARATHON110 designs, followed by Stage5(a)only for copy-free survivors',designs=selected(),caps_seconds=600,call_packets=['Eye']+[f'parent{i}' for i in range(8)],classes=pin(R/'COPYFREE_SKELETON1232.json'),controls=pin(R/'ROOT_CONTROLS1232.json'),library=pin(G/'root1232.dylib'),sources=[pin(ROOT/p) for p in ['scripts/cf1232_root.py','scripts/cf1232_models.py','scripts/cf1232_root_native.cpp','scripts/cf1232_tail.py','scripts/m108_1216_models.py','scripts/m108_1216_root.py']],addbacks=dict(windows=list(range(18)),rule='For every copy-free Eye survivor: first each window individually with openings/mask; then cumulative windows0..j, stopping on the first rejecting prefix for each packet. All orientations tested; no target-driven choice.',positive_controls='50 fresh plants per design, true inverse domains retained;42 native/Python exact-domain comparisons'),historical_admission='All7failed post49_copied_isomorphs; no new admission, recovery pilot, gate or Eye R authorization',Eye_exposure='Previously exposed all-nine public data and S3 coordinates; exact pinned Eye+8direct parents, disclosed necessary roots only',one_cohort_read=True)
    dump('ROOTFREEZE1232',freeze);checkpoint('stage5 ROOTFREEZE1232 after350 positive controls before target roots');pushed('ROOTFREEZE1232')
def roots():
    clock('stage5_copyfree_roots');job_status('stage5_roots');packets=load_packets('ROOTFREEZE1232');classes=classes_for();rows=[]
    for d in selected():
        for name,ct in packets:
            clock('root:'+d['name']+':'+name);disk('root');rr=root(d,ct,classes)
            rows.append(dict(design=d['name'],packet=name,label='COPY_INDEPENDENT_DEATH' if rr['status']=='REJECTS' else 'COPY_DEPENDENT' if rr['status']=='SURVIVES' else 'UNKNOWN',root=rr))
            print('ROOT',d['name'],name,rr['status'],round(rr['seconds'],3),flush=True)
        dump('COPYFREE_ROOTS1232',dict(utc=utc(),rows=rows,complete=len(rows)==63,prior_admission_failed=True,gate_credit=False,Eye_R_calls=0))
    checkpoint('stage5 seven copy-free Eye and56 parent necessary roots')
    return packets,rows
def addbacks(packets,rows):
    clock('stage5_addbacks');job_status('stage5_addbacks');eligible={r['design'] for r in rows if r['packet']=='Eye' and r['root']['status']=='SURVIVES'};out=[]
    for d in selected():
        if d['name'] not in eligible:continue
        for mode in ['individual','cumulative']:
            for name,ct in packets:
                found=None;rrs=[]
                for j in range(18):
                    clock('addback:'+d['name']+':'+name+':'+mode+':'+str(j));disk('addback')
                    indices=[j] if mode=='individual' else list(range(j+1));rr=root(d,ct,classes_for(indices));rrs.append(dict(window=j,included=indices,root=rr))
                    if rr['status']=='REJECTS' and found is None:found=j
                    if mode=='cumulative' and rr['status']=='REJECTS':break
                out.append(dict(design=d['name'],packet=name,mode=mode,first_killing_window=found,rows=rrs))
                dump('ADDBACK1232',dict(utc=utc(),rows=out,copyfree_survivors=sorted(eligible),protocol='ROOTFREEZE1232',necessary_only=True))
                print('ADDBACK',d['name'],name,mode,'first',found,flush=True)
    if not eligible:dump('ADDBACK1232',dict(utc=utc(),rows=[],copyfree_survivors=[],reason='No copy-free Eye root survives; no copy-window call due'))
    checkpoint('stage5 frozen copy-window addbacks completed')
    return out
def main():
    controls();packets,rows=roots();addbacks(packets,rows)
if __name__=='__main__':main()
