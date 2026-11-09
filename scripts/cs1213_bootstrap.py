"""Copy pinned puzzle helpers into the owned CHARTSPLIT namespace."""
import sys
if "--recreate-development-scaffold"not in sys.argv:raise SystemExit("Historical development scaffold; use the committed sources for regeneration.")
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for suffix in ['models.py','serialize.py','stat.py','panel_source.py','sources.py','admission_lib.py','null.py','nullnative.cpp','engine.py','solver.cpp','selftest.cpp','stage3.py','readability.py','campaign.py']:
 s=(root/'scripts'/('m107_1211_'+suffix)).read_text().replace('m107_1211','cs1213').replace('1211','1213').replace('marathon107_1213_20261108','chartsplit_1213_20261109').replace('MARATHON107','CHARTSPLIT')
 (root/'scripts'/('cs1213_'+suffix)).write_text(s)
s=(root/'scripts/m107_1211_common.py').read_text().replace('m107_1211','cs1213').replace('1211','1213').replace('marathon107_1213_20261108','chartsplit_1213_20261109').replace('MARATHON107_20261108','CHARTSPLIT_20261109').replace('MARATHON107','CHARTSPLIT').replace('2026-11-08T22:41:17+00:00','2026-11-09T01:15:37+00:00')
s=s.replace("START=dt.datetime", "for p in (G,R,*[G/n for n in ('tmp','cache','books','inputs','answers','outputs','logs')]):p.mkdir(parents=True,exist_ok=True)\n(G/'.gitignore').write_text('*\\n')\nSTART=dt.datetime")
s=s.replace("if pending or active:time.sleep(.25)","if pending or active:time.sleep(1)")
(root/'scripts/cs1213_common.py').write_text(s)
