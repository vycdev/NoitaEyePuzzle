print('786_INTERIM_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v3context786 import *
s=read(D/'SOURCE_CENSUS_FINAL.json');p=read(D/'POWER.json');out={a:dict(A0=s['cells'][a]['all']['s0']['A']['k'],A3=s['cells'][a]['all']['s3']['A']['k'],n=2048,failures=s['counts'][a]['failures'],attempts=s['counts'][a]['attempts'],M0=s['cells'][a]['all']['s0']['scalar']['M']['median'],J0=s['cells'][a]['all']['s0']['scalar']['J']['median']) for a in s['cells']};print(canon(dict(sources=out,power={k:{e:v[e]['share'] for e in ['WORD_PARTIAL_or_better','WORD_NONE']} for k,v in p['points'].items()},forecast_minutes=p['forecast']['main_seconds']/60)),flush=True)
