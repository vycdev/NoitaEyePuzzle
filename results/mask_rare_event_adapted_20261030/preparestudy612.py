"""Complete gated runner before controls. Does not run any family cells."""
from pathlib import Path
import re
P=Path(__file__).resolve().parent
for f in ['engine612.py','controls612.py','study612.py','finalizer612.py']:
    p=P/f;s=p.read_text();s=re.sub(r'\b600(\d{6})\b',r'612\1',s);p.write_text(s)
p=P/'study612.py';s=p.read_text();s=s.replace("from engine612 import *", "from engine612 import *\nfrom bridge612 import fast_smc\nsmc=fast_smc")
s=s.replace("('FINITE','ANALYTIC','ENCODERS','FINALIZER','DIRECT','INDEPENDENT_KEYS')", "('FINITE','ANALYTIC','ENCODERS','FINALIZER','REACHABLE','PHYSICAL','MID')")
s=s.replace("if failed:raise RuntimeError", "census=json.loads((P/'CENSUS_RESULT.json').read_text())\n    if census['classification']=='UNPOWERED_CENSUS':raise RuntimeError('binding UNPOWERED census')\n    if failed:raise RuntimeError")
s=s.replace("for particles in (4096,16384,65536):", "for particles in (4096,16384,65536):")
# Retain protocol pilot menu and gates, add runtime choice96/48 before main, with selected-count precision.
s=s.replace("forecast_seconds=2*elapsed*(96*2*3*4*2/len(rows))", "forecast_seconds=2*elapsed*(96*2*3*4*2/len(rows))\n    selected_main=96")
s=s.replace("runtime_pass=forecast_seconds+1500<=remaining", "if forecast_seconds+1500>remaining:\n        selected_main=48;forecast_seconds/=2\n        for lang in ('en','fi'):\n            d=checks[lang];rel=[r for r in rows if r['language']==lang]\n            def vec(fam):\n                return [sum(x['estimate'] for x in rel if x['family']==fam and x['unit']==u)/2 for u in range(16)]\n            forecast=bootstrap_forecast(vec('LF4-TC6'),vec('K0'),n=48,seed=612170010+(lang=='fi'))\n            d['main_selected_log_ratio_forecast']=forecast\n            all_pass &= forecast['finite'] and forecast['width_decades']<=2\n    runtime_pass=forecast_seconds+1500<=remaining")
s=s.replace("available_seconds=remaining,elapsed_seconds=elapsed", "selected_main_outer=selected_main,available_seconds=remaining,elapsed_seconds=elapsed")
s=s.replace("selected_particles=particles,attempts=all_receipts", "selected_particles=particles,selected_main_outer=receipt['selected_main_outer'],attempts=all_receipts")
s=s.replace("for u in range(96):", "for u in range(gate['selected_main_outer']):")
p.write_text(s)
