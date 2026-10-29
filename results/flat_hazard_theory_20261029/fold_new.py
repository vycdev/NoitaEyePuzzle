"""Fold all newly landed lane handoffs at a finite closeout snapshot."""
from pathlib import Path
import re,json,hashlib,datetime
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
REPORTS={119:'STATIC_BIAS_REDTEAM_COMPLETION',121:'TC_LATE_ONSET',124:'MARATHON12',125:'LABEL_PREFERENCE_SHAPE',126:'TWO_CLASS_SEQUENCED_REDTEAM',127:'FAVOURED_SET_CALIBRATION',128:'RESET_CONTEXT_RESTORED_AUDIT',129:'LOCALISATION_FAITHFUL_PILOT',130:'TINY_TRACKER_SEQUENCED_RUNG',131:'RETURN_WINDOW_ALTSOURCE',132:'MARATHON9_PROVENANCE_RECONCILIATION',133:'TC_EXACT_CONSTANT_SENSITIVITY',134:'TC_LEAK_M_SCREEN'}
def sep(line):
 cells=line.strip().strip('|').split('|')
 return line.startswith('|') and all(c.strip().strip(':').replace('-','')=='' for c in cells)
files=sorted((R/'notes/pending').glob('*_IDEAS_ROWS.md'),key=lambda p:int(re.search(r'step(\d+)',p.name)[1]));blocks=[];pins=[];reports=[];count=0
for f in files:
 step=int(re.search(r'step(\d+)',f.name)[1]);orig=f.read_text();lines=orig.splitlines();nr=sum(line.startswith('|') and not sep(line) and not(i+1<len(lines) and sep(lines[i+1])) for i,line in enumerate(lines));count+=nr
 s=re.sub(r'\]\((\.\./[^)]+)\)',lambda m:']('+m[1][3:]+')',orig);s=re.sub(r'^# .*\n','',s,count=1).strip()
 rp=R/'notes'/f'{REPORTS[step]}_20261029.md'
 if not rp.is_file():
  candidates=re.findall(r'\]\(([^)]+\.md)\)',s);candidates=[R/'notes'/x for x in candidates if (R/'notes'/x).is_file()]
  assert len(set(candidates))==1,(step,rp,candidates)
  rp=candidates[0]
 reports.append((step,rp))
 # Add missing header rows without changing any supplied data row.
 ls=s.splitlines();fixed=[]
 for i,line in enumerate(ls):
  if line.startswith('|') and (i==0 or not ls[i-1].startswith('|')) and not(i+1<len(ls) and sep(ls[i+1])):
   n=len(line.strip().strip('|').split('|'))
   heads={3:['ID','Test','Result'],4:['Tier / ID','Test','Result','Evidence / scope'],5:['Date / tier / ID','Hypothesis','Test','Result','Limits'],6:['ID','Tier','Test','Evidence','Reading','Report']}[n]
   fixed+=['| '+' | '.join(heads)+' |','| '+' | '.join(['---']*n)+' |']
  fixed.append(line)
 s='\n'.join(fixed)
 blocks.append(f'### Step {step} handoff\n\n{s}\n\nSource report: [{rp.stem.replace("_"," ").title()}]({rp.name}).')
 pins.append({'step':step,'path':str(f.relative_to(R)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'tier1_rows':nr})
assert len(files)==13,(len(files),'Snapshot changed; review unlisted arrivals')
p=R/'notes/IDEAS.md';s=p.read_text();pos=s.index('### Step 120 handoff');s=s[:pos]+'\n\n'.join(reversed(blocks))+'\n\n'+s[pos:];s=s.replace('combined twelve lane handoffs','combined twenty-five lane handoffs').replace('## Lane handoffs 104 and 109–120','## Lane handoffs 104 and 109–134');p.write_text(s)
p=R/'data/research-map.json';d=json.loads(p.read_text());n=next(x for x in d['nodes'] if x['id']=='fingerprint-catalogue')
summary=' Step122 closeout folds13additional handoffs119/121/124–134:119 HbCORE175corner/143triple of256 but6structureitems0;121 TC+BE3/6 ONSET-CORNER LEAD,fullcurveunresolved;124 WEAK;125 powerSTOP2/49TC+9/107UR;126 sequencedTCv2 compatibility/cornerLEAD13/9of256,E8early;127 CALIBRATED AND ESTIMABLE5/256uniform150/256TC,notEyeauthorization;128 restores512BrecordsbutimportSTOP;129/130 implementationINCOMPLETE;131 precheckSTOP;132 provenanceRECONCILED,receiptABSENT;133 oneboundaryscreen9to8,confirmationsunchanged;134 SCREEN CANDIDATE m24L3 55/40of128,E8fails.'
n['observed']+=summary
for step,rp in reports:
 path=str(rp.relative_to(R))
 if not any(e['path']==path for e in n['evidence']):n['evidence'].append({'path':path,'label':f'Step{step} closeout lane handoff folded in122'})
d['history'].insert(0,{'date':'2026-10-29','summary':summary.strip()});p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
p=R/'README.md';s=p.read_text().replace('109120','109134').replace('twelve audits','twenty-five audits');p.write_text(s)
for f in files:f.unlink()
(O/'LEDGER_FOLD_CLOSEOUT.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'handoffs':pins,'snapshot_handoffs':len(files),'snapshot_rows':count,'total_handoffs_folded':25,'total_tier1_rows_folded':22+count},indent=2)+'\n')
