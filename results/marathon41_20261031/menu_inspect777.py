print('777_MENU_INSPECT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import pathlib,json
D=pathlib.Path(__file__).resolve().parent
s=json.loads((D/'MENU_SELECTION.json').read_text());print(json.dumps({k:v for k,v in s.items()if k!='all_objects'}),flush=True)
t=json.loads((D/'MENU_TABLES.json').read_text())
for a,x in t['groups'].items():
 if a.endswith('/all'):print(a,json.dumps(dict(S2=x['scalar']['S2'],bins=[v['median']for v in x['raw_bins']],J=x['scalar']['J']['median'],M=x['scalar']['M']['median'],events=x['events'],map=x['map_detected'])))
