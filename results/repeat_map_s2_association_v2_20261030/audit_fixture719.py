"""Post-rerun coherence audit; a repeated fixture bug stops dependent work."""
import pathlib,runpy,json,sys,datetime
D=pathlib.Path(__file__).parent;sys.path.insert(0,str(D))
x=runpy.run_path(str(D/'controls719.py'))
violations=[]
for name in ('rows','composition'):
 bad=[i for i,r in enumerate(x[name]) if r['C'] != (r['G'] and r['band'] and r['early'] and r['next'])]
 violations.append({'fixture':name,'rows':len(x[name]),'inconsistent':len(bad),'first_indices':bad[:10]})
out={'status':'FAILED_CONTROL' if any(v['inconsistent'] for v in violations) else 'PASS','same_bug_as':'CONTROL_FIX_1.json','violations':violations,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'dependent_stages':'STOPPED'}
(D/'FAILED_CONTROL.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
if out['status']!='PASS':sys.exit(1)
