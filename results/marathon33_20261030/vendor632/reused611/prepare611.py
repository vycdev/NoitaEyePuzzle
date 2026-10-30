"""Exact-path copy/authentication before even control groups; no historical mutation."""
import pathlib,json,hashlib,shutil,datetime
ROOT=pathlib.Path(__file__).resolve().parents[2]; D=pathlib.Path(__file__).resolve().parent
O=ROOT/'results/marathon32_structural_no_double_20261030'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(D/n).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
old=json.loads((O/'INPUTS.json').read_text()); receipts=[]
for row in old['copies']:
 p=ROOT/row['copied'];assert sha(p)==row['sha256'],str(p)
 original=ROOT/row['original']['path'];assert original.stat().st_size==row['original']['bytes'] and sha(original)==row['original']['sha256']
 relative=p.relative_to(O); dst=D/relative;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
 receipts.append(dict(source=str(p.relative_to(ROOT)),copied=str(dst.relative_to(ROOT)),sha256=sha(dst),bytes=dst.stat().st_size,original=row['original']))
for name in ['common599.py','study599.py','second599.py','controls599.py','finalizer599.py','worker599.cjs','machines599.cjs','constructions599.cjs','control599.cjs','THEORY.md','MENU.json','PREDICTIONS.json']:
 p=O/name;shutil.copyfile(p,D/name);receipts.append(dict(source=str(p.relative_to(ROOT)),copied=str((D/name).relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
save('INPUT_AUTH_BEFORE_CONTROLS.json',dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=receipts,groups_drawn=0))
save('INPUTS.json',dict(copies=receipts,forbidden_steps=[547,595,600,601,602,603,604,605,'all later steps'],synthetic_only=True,source='599 frozen TB3/A+BE3; nine byte-identical books'))
p=json.loads((O/'PROTOCOL.json').read_text());p.update(step=611,namespace=611000000,start_utc='2026-10-30T08:53:09+00:00')
p['source']=p['source'].replace('599000000','611000000')
p['pilot']['base']=611100000;p['main'].update(base=611200000,n='128 if doubled forecast fits; otherwise64; freeze from runtime before floor inspection',EN='n/2',FI='n/2')
p['runtime']='One worker, one numerical thread, absolute Python; stages controls<=2700s, authentication<=600s,pilot<=2400s; cap14400s including final1500s delivery.'
p['pilot']['binding_gates'][2]='Doubled main forecast:128 if fits remaining research time, otherwise64;64 must fit. Use worst-case3 kept arms before floor inspection.'
p['control']['failure']='One documented logic/numerical fix-and-rerun; second logic/numerical fault -> FAILED_CONTROL stop. Formatting-only repairs<=3 with identical values and table-line multiset do not consume logic fix.'
p['row_order']=['K0','K0_NULL','LF4_TC6','LF4_TC6_NULL','QT_TC6_3','QT_TC6_3_NULL','QT_TC6_3_NG']+[x for c in p['cells'] for x in (c,c+'_NULL')]
p['authorized_changes']=['Deterministic frozen row list in every renderer','New repair-budget policy','Runtime-only64/128 sample-size rule','QT_TC6_3_NG paired report-only guard-off instrument; no null,selection,kill or weights']
p['guard_contrast']={'id':'QT_TC6_3_NG','pairing':'same source/deck/read/S/tapes/actions/delay asQT_TC6_3; only guard false (id metadata differs)','no_null':True,'report_only':True,'detectors':'accept doubles without patching or GUARD_CONTRAST_NOT_MEASURABLE; continue other arms','primary':'triangle floor binary hits; GAP=mean(K0-QT), EFFECT=mean(NG-QT)','secondary':'five-floor joints; raw triangle agreement count also descriptive','interval':'10000 fixed-seed paired whole-group percentile bootstrap95%','order':['GUARD_QUESTION_VOID ifGAP<=0','GUARD_MAIN_CAUSE iflo>0 andEFFECT>=GAP/2','GUARD_CONTRIBUTES iflo>0 andEFFECT<GAP/2','GUARD_NOT_MAIN_CAUSE ifhi<GAP/2','UNRESOLVED'],'weights':{}}
p['main']['verdict_order'][3]=p['main']['verdict_order'][3].replace('corners>=7/64','corners>=7n/64')
save('PROTOCOL.json',p)
# Namespace/time only; mechanics unchanged except explicitly added report-only guard switch.
f=D/'common599.py';s=f.read_text().replace('2026-10-30T08:23:17+00:00','2026-10-30T08:53:09+00:00').replace("EDIT_NAMESPACE='599000000'","EDIT_NAMESPACE='611000000'");f.write_text(s)
for name in ['control599.cjs','constructions599.cjs']:
 f=D/name;f.write_text(f.read_text().replace('599000000','611000000'))
f=D/'worker599.cjs';s=f.read_text().replace('outside599','outside611').replace('d,guard:true,','d,guard:id!==\'QT_TC6_3_NG\',').replace('if(withNull){','if(withNull && q.id!==\'QT_TC6_3_NG\'){');f.write_text(s)
f=D/'controls599.py';s=f.read_text().replace('599000000','611000000').replace('T.REFS+T.CELLS','T.REFS+T.CELLS+[T.NG]').replace("assert all(r['doubles']==0 for r in sc)","assert all(r['doubles']==0 for r in sc if r['id']!=T.NG)\n ng=next(r for r in sc if r['id']==T.NG);assert ng['doubles']>0\n save('GUARD_MEASURABLE.json',dict(status='PASS',both_detectors_accept_doubles=True,doubles=ng['doubles']))").replace('nulls=len(jobs)','nulls=len(jobs)-1');f.write_text(s)
print('copied/authenticated',len(receipts),'inputs; protocol written before groups')
