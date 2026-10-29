"""Final handoff snapshot, without re-running any lane's research."""
from pathlib import Path
import re,json,hashlib,datetime
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
REPORTS={135:'O3_RETURN_REDTEAM',136:'FOUR_SITE_CORE_SCREEN',138:'TC_LANGUAGE_S2_AUDIT',139:'TC_KEY_REGIME_AUDIT',140:'TC_LAG_PROFILE'}
files=sorted((R/'notes/pending').glob('*_IDEAS_ROWS.md'),key=lambda p:int(re.search(r'step(\d+)',p.name)[1]));assert len(files)==5,'Review newly arrived handoffs before adding them'
blocks=[];pins=[];total=0
for f in files:
 step=int(re.search(r'step(\d+)',f.name)[1]);rp=R/f'notes/{REPORTS[step]}_20261029.md';assert rp.is_file()
 orig=f.read_text();s=re.sub(r'\]\((\.\./[^)]+)\)',lambda m:']('+m[1][3:]+')',orig);s=re.sub(r'^# .*\n','',s,count=1).strip()
 if step==139:
  lines=s.splitlines();lines[0]='| '+lines[0]+' |';s='| Tier | Test | Evidence and scope |\n| --- | --- | --- |\n'+'\n'.join(lines)
 ls=s.splitlines();nr=0
 for i,line in enumerate(ls):
  if not line.startswith('|'):continue
  if all(c.strip().strip(':').replace('-','')=='' for c in line.strip().strip('|').split('|')):continue
  if i+1<len(ls) and re.match(r'^\|\s*[-:]+',ls[i+1]):continue
  nr+=1
 total+=nr;blocks.append(f'### Step {step} handoff\n\n{s}\n\nSource report: [{rp.stem.replace("_"," ").title()}]({rp.name}).');pins.append({'step':step,'path':str(f.relative_to(R)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'tier1_rows':nr})
p=R/'notes/IDEAS.md';s=p.read_text();pos=s.index('### Step 134 handoff');s=s[:pos]+'\n\n'.join(reversed(blocks))+'\n\n'+s[pos:];s=s.replace('combined twenty-five lane handoffs','combined thirty lane handoffs').replace('## Lane handoffs 104 and 109–134','## Lane handoffs 104 and 109–140');p.write_text(s)
p=R/'data/research-map.json';d=json.loads(p.read_text());n=next(x for x in d['nodes'] if x['id']=='fingerprint-catalogue')
summary=' Step122 final fold135/136/138–140:135 O3 qualified219/87/41of256,late independent key scaffold means binding precheck incomplete;136 four-sitecore exploratory/precheckINCOMPLETE;138 1024S2recounts agree,0/8languageflagchanges;139 saved132/124common-shuffleregimes both retain earlyE8,crossingactions remain;140 finite six-source-knob pilot SHAPE OBSTRUCTION,screen/confirmNOT_RUN,nofamilyexclusion.'
n['observed']+=summary
for step in REPORTS:n['evidence'].append({'path':f'notes/{REPORTS[step]}_20261029.md','label':f'Step{step} final snapshot handoff folded in122'})
d['history'].insert(0,{'date':'2026-10-29','summary':summary.strip()});p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
for f in files:f.unlink()
(O/'LEDGER_FOLD_FINAL.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'handoffs':pins,'snapshot_rows':total,'total_handoffs_folded':30,'total_tier1_rows_folded':62+total,'scope':'Finite final snapshot; no new experiments or regrading'},indent=2)+'\n')
print(json.dumps({'handoffs':len(files),'rows':total,'total_handoffs':30,'total_rows':62+total}))
