"""Rebuild final report independently from the serialized count rows."""
import json,time
from study713 import D,G,clock,save
from rebuild713 import rebuild,render,check_draws
clock('serialized_closure_before');t=time.monotonic()
rows=json.loads((G/'event_counts.json').read_text());expected=json.loads((D/'SUMMARY.json').read_text());draws=json.loads((G/'draws.json').read_text())
actual=rebuild(rows);assert actual==expected['cells'];assert check_draws(rows,draws)
assert render(actual,draws['primary'],draws['primary_interval'],draws['primary_undefined'])==(D/'TABLES.md').read_text()
save(D/'SERIALIZED_CLOSURE.json',{'status':'PASS','input':'generated/event_counts.json','summary_cells':'exact JSON equality','bootstrap_draws':2000,'float_tolerance_absolute':1e-10,'markdown':'byte exact from independently rebuilt cells','seconds':time.monotonic()-t});clock('serialized_closure_checkpoint')
