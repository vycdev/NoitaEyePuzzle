#!/usr/bin/env python3
"""Rebuild from authenticated packet files into a new empty path, without a time gate."""
import json, pathlib, sys
import study
root=pathlib.Path(sys.argv[1]).resolve()
root.mkdir(parents=True,exist_ok=False)
study.export(root,root/'INPUT_PINS.json')
pins=json.loads((root/'INPUT_PINS.json').read_text())
for kind in ('pilot','main'):
 rows=json.loads((root/(kind+'_input.json')).read_text());out=study.run(rows)
 study.dump(root/(kind+'_output.json'),out)
 subset=rows if kind=='pilot' else [r for r in rows if r['trial'] in pins['oracle_main_ids']]
 results=[r for r in out if r['trial'] in {q['trial'] for q in subset}]
 study.verify_ref(subset,results)
 tab=study.aggregate(out);study.independent_recount(out,tab);study.dump(root/(kind+'_tables.json'),tab)
 (root/(kind+'_report.md')).write_text(study.report(tab))
 if kind=='main':study.dump(root/'witnesses.json',study.make_witnesses(rows,tab))
