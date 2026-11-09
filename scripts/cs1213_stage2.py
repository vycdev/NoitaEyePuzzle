"""Eight one-switch detent proposals; fresh1211joint admission and legal contrasts."""
from cs1213_clock import *
from cs1213_separation import nonalias

def propose():
 clock('stage2_start');sub=read(R/'SUBLOCK1213.json');assert sub['selected']=='DETENT_CHANGES_1';ds=designs();checks=[]
 paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'notes/MARATHON107_20261108.md',ROOT/'notes/MARATHON106_20261108.md']
 for pat in [d['name']for d in ds]+['detent.*(copy.entry|opening.count|triangular|complement|one.switch)','(prefix|opening).*(detent.switch|detent.entry)']:
  p=subprocess.run(['rg','-n','-i',pat,*map(str,paths)],capture_output=True,text=True);assert p.returncode in(0,1);op=G/f'outputs/novelty_{len(checks)}.txt';op.write_text(p.stdout);checks.append(dict(pattern=pat,matched_lines=len(p.stdout.splitlines()),matches=pin(op)))
 assert all(x['matched_lines']==0 for x in checks[:8]),checks[:8]
 dump('DESIGNS1213',dict(utc=utc(),designs=ds,count=8,scoped_new=sum(d['exact_new']for d in ds),extensions=sum(not d['exact_new']for d in ds),checks=checks,novelty_scope='Six scoped new complete one-switch laws in this frozen-prefix host; two copied-entry/counter extensions. Existing public arithmetic primitives, no worldwide novelty claim.',comparison_pins=[pin(ROOT/'results/marathon107_1211_20261108/DESIGNS1211.json'),pin(ROOT/'results/marathon105_1200_20261108/DESIGNS1200.json'),pin(ROOT/'scripts/m106_1204_stage1.py')],nonalias=[nonalias(d)for d in ds],necessary_Eye_filter='All eight laws have at most one post49 detent change per body, so the survivingDETENT_CHANGES_1projection is a necessary filter for each. No exact new-law Eye search or fit has run.',EYE_CONTRAST=sub['EYE_CONTRAST'],selection_exposure='Stage1Eye exposure disclosed; family exclusions only if noEYE_CONTRAST.'))
 count=math.prod([len(ds[0][k])for k in ('periods','ranks','multipliers','powers','shifts')]);offsets=math.prod(map(len,ds[0]['body_offsets']));names=math.factorial(83)
 import decimal
 decimal.getcontext().prec=80;D=decimal.Decimal;two=D(2);log=lambda n:D(n).ln()/two.ln()
 dump('COUNTING1213',dict(utc=utc(),outer_AF_tuples=count,offset_tuples=offsets,naming_keys=str(names),mechanical_keys=count*offsets,mechanical_bits=str(log(count*offsets)),naming_bits=str(log(names)),added_bits_per_design=0,nominal_keys=str(count*offsets*names),total_bits=str(log(count*offsets*names)),expected_keys_1027=str(D(count*offsets*names)*(D(27)/83)**1027),scope='Nominal counts include aliases; publicone-switch law adds no unknown keybits. No original key identifiability claim.'))
 dump('ADMISSION_PROTOCOL1213',dict(utc=utc(),n_designs=8,n_each_language=200,power_each_class_language=40,rules='Exactly1211joint12feature empirical2.5–97.5%invertedCDF bands, alltargetvalues contained, >=10/200joint+mask perlanguage. Four fresh panelvolumes, segmented/continuous law,200perpopulatedcell, K50in>=half1–99%bands whileallT0miss; unary and jointphysical witness required.',retain_at_most=2,selection='Smallest addedbits then descendingminimumEN/FIjoint count thenproposalorder. Two retained admissions fund complete pilots/gates/Eyecomparisons; others eligible not admitted in this fourhourrun.',pilot_cap=1800,gate_rule='4freshplants2EN2FIplus4matchedstructuralnulls, >=3/4plants>=1007/1027withallresidualscertified; all4nullscompleteUNSAT. cap8*slowerpilotroundedup60s.',contrast='4tail-swap packets per admitted design from its own jointlegal syntheticbase; allfirst49/openings/detectedisomorphs/borders/histograms locked; same fullkey physically reencrypts. Required known-keySAT in fullengine.',sources=pin(R/'SOURCES1213.json'),stage1=pin(R/'SUBLOCK1213.json')))
 checkpoint('stage2 eight one-switch detent designs exact nonalias counting and admission freeze')

def admission():
 import cs1213_admission_lib as a
 from cs1213_null import parent_null
 clock('stage2_admission');ds=read(R/'DESIGNS1213.json')['designs'];a.clock('admission_worker');power=a.power(ds,0);joint=a.joint(ds,1);columns=a.column(ds,0);pop=[r for r in columns if r['status']=='COMPLETE'];t0=all(not r['T0']['contains50']for r in pop);rows=[]
 for d,j in zip(ds,joint):
  jp=power and all(j['languages'][l]['joint_pass']>=10 for l in('EN','FI'));hits=sum(r['designs'][d['name']]['contains50']for r in pop);cp=bool(pop)and 2*hits>=len(pop)and t0;unary=a.unary(d);physical=a.proper_contract(d,18 if jp and cp else 6);passed=jp and cp and physical['status']=='WITNESS'and unary['status']=='WITNESS'and d['new2020_bar_pass'];rows.append(j|dict(joint_pass=jp,column_pass=cp,column_cells=hits,physical=physical,unary=unary,eligible=passed));print('ADMISSION',d['name'],jp,cp,physical['status'],flush=True);dump('ADMISSION_PROGRESS1213',dict(rows=rows))
 ranked=sorted(rows,key=lambda r:(-min(r['languages'][l]['joint_pass']for l in('EN','FI')),[d['name']for d in ds].index(r['name'])));eligible=[r['name']for r in ranked if r['eligible']];retained=eligible[:2]
 for r in rows:r['admitted']=r['name']in retained
 dump('ADMISSION1213',dict(utc=utc(),status='JOINT_POWERED'if power else'UNPOWERED',rows=rows,column_rows=columns,all_T0_fail=t0,eligible=eligible,admitted=retained,retained=retained,no_recovery_credit=True))
 clock('stage2_complete');checkpoint('stage2 fresh joint column unary and physical admission')
if __name__=='__main__':propose()if sys.argv[1]=='propose'else admission()
