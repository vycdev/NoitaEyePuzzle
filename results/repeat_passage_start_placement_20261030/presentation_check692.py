#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,math,re,datetime
from fractions import Fraction
D=pathlib.Path(__file__).resolve().parent;N=D.parents[1]/'notes/REPEAT_PASSAGE_START_PLACEMENT_20261030.md';s=json.load(open(D/'SUMMARY.json'));seen=0
for line in N.read_text().splitlines():
 if not line.startswith('| '):continue
 v=[x.strip() for x in line.strip('|').split('|')]
 if len(v)!=9 or v[0] not in ('all','en','fi'):continue
 lang,arm=v[:2];g=s['groups'][f'{lang}/{arm}/corner'];a,b,c,d=g['statistics'];assert int(v[2])==g['rows']
 for cell,z in ((v[3],a),(v[5],b)):
  mat=re.fullmatch(r'\((\d+) \+ (\d+)/2\) / (\d+) = ([0-9.]+)',cell);assert mat and tuple(map(int,mat.group(1,2,3)))==(z['strict_below'],z['equal'],z['n']) and abs(float(mat[4])-z['midrank'])<=.000051
 for cell,z,sd in ((v[4],a,False),(v[6],b,True)):
  q=[float(x) for x in re.findall(r'[0-9.]+',cell)];truth=[float(Fraction(x)) for x in z['band']];truth=[math.sqrt(x) for x in truth] if sd else truth;assert len(q)==2 and all(abs(i-j)<=.000051 for i,j in zip(q,truth))
 assert abs(float(v[7])-c['midrank'])<=.000051 and abs(float(v[8])-d['midrank'])<=.000051;seen+=1
assert seen==15
(D/'PRESENTATION_CHECK.json').write_text(json.dumps(dict(status='PASS',corner_rows=seen,independent_sqrt_and_rank_check=True,fix='first draft printed variance in SD column; corrected square-root formatting and regenerated report',completed=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n')
