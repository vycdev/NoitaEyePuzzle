"""Authenticate 632 physical fixtures and prepare fixed control jobs and expected rows."""
import hashlib,json,pathlib,shutil
D=pathlib.Path(__file__).resolve().parent;R=D.parents[1];G=D/'generated';S=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle');L=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10');checks=[]
def copycheck(base,manifest,ending,dest):
 x=next(z for z in manifest['files'] if z['path'].endswith(ending));p=base/x['path'];b=p.read_bytes();h=hashlib.sha256(b).hexdigest();assert len(b)==x['bytes'] and h==x['sha256'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);checks.append({'path':x['path'],'bytes':len(b),'sha256':h})
m=json.loads((R/'results/action_strength_dose_v2_20261030/GENERATED_MANIFEST.json').read_text())
for n in ('packets.jsonl','scores.jsonl'):copycheck(S,m,'/physical/'+n,G/'physical632'/n)
m=json.loads((R/'results/r63_fine_strength_sweep_20261030/GENERATED_MANIFEST.json').read_text());copycheck(L,m,'/generated/control/rows.jsonl',G/'control/rows651.jsonl')
arms=['K0']+[f'R_{k}_3' for k in range(3,9)];(G/'control/jobs.json').write_text(json.dumps([{'id':a,'trial':t,'stage':'control'} for t in (651900006,651900000) for a in arms]));(D/'PREPARE_AUTH.json').write_text(json.dumps(checks,indent=2)+'\n')
