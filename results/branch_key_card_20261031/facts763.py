print('FACTS763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
z=load(P/'MAIN_TABLES.json');out={}
for a in ('K0_BRANCH','K0','R_6_3','K0_BRANCH_NULL'):
 g=z['groups'][a+'/all'];sc=g['scalar'];out[a]=dict(n=g['n'],S2=sc['S2']['median'],E8=sc['E8']['median'],raw_bins=[x['median']for x in g['bins']],event_bins=[x['median']for x in g['event_bins']],rank_bins=[x['median']for x in g['rank_bins']],joint=g['events']['joint'],CM=g['events']['CM'],CM_E=g['events']['CM_E']['count'],NOBIN=g['events']['NOBIN']['count'],R=sc['R']['median'],J=sc['J']['median'],M=sc['M']['median'],b=sc['b']['median'],share=sc['share']['median'],Xc=sc['Xc']['median'],Zc=sc['Zc']['median'])
res=dict(status='LATE_DESCRIPTIVE',groups=out,comparisons={a:v['CM']for a,v in z['comparisons'].items()if a.endswith('/all')},verdict=load(P/'MAP_VERDICT.json'));save('MAP_FACTS.json',res);print(canon(res),flush=True)
save('MAIN_OUTPUT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),streams={f:sha(G/'main'/f)for f in('sources.jsonl','packets.jsonl','rows.jsonl')},tables_sha256=sha(P/'MAIN_TABLES.json'),verdict_sha256=sha(P/'MAP_VERDICT.json'),complete=state()['complete'],raw_Eye_opens=0))
