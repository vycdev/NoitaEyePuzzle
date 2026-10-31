print('SHORT_FACTS763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
z=load(P/'SHORT_TABLES.json');s={tag:dict(n=g['n'],median=g['T_short']['median'],central95=g['T_short']['central95'],median95=g['T_short']['median95'],true_windows=g['true_cross_windows'],recovered=g['recovered'],recall=g['recall'],recall95=g['recall_exact95'],false_short=g['false_short_total'])for tag,g in z['main'].items()};o=dict(status=z['status'],main=s,power={tag:m['power_bits']for tag,m in z['power'].items()},prose={tag:dict(median=g['T_short']['median'],true_windows=g['true_cross_windows'],recovered=g['recovered'],recall=g['recall'])for tag,g in z['prose_report_only'].items()if tag.endswith('/all')},Eye=load(P/'EYE_NOT_READ.json')if(P/'EYE_NOT_READ.json').exists()else load(P/'EYE_SHORT.json'));save('SHORT_FACTS.json',o);print(canon(o),flush=True)
