#!/Users/vycdev/eyeloop/venv/bin/python
import pathlib,json,hashlib,datetime
D=pathlib.Path('results/repeat_passage_start_placement_20261030'); R=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
def pin(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return p.stat().st_size,h.hexdigest()
a=json.load(open('results/repeat_map_delay_tension_20261030/AUTHENTICATION.json'));b=json.load(open('results/r63_held_out_card_20261030/AUTHENTICATION.json'))
check=[]; missing=[]; wrong=[]
for source,ls,root in [('661-code',a['files'],pathlib.Path('.')),('661-644-main',a['saved644'],R),('644-code',b['code'],pathlib.Path('.')),('644-632-generated',b['generated'],R)]:
 for x in ls:
  p=root/x['path']
  if not p.is_file():missing.append(str(p));continue
  n,h=pin(p)
  if (n,h)!=(x['bytes'],x['sha256']):wrong.append(str(p));continue
  check.append(dict(group=source,path=str(p),bytes=n,sha256=h))
(D/'DEPENDENCIES.json').write_text(json.dumps(dict(status='PASS' if not missing and not wrong else 'INCOMPLETE',finished=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=check,missing=missing,wrong=wrong),indent=2)+'\n')
print('checked',len(check),'missing',len(missing),'mismatch',len(wrong),flush=True)
