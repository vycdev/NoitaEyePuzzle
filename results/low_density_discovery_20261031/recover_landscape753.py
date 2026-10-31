print('CONTROLLER_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
import statistics
from runtime749 import *
rows=read('M5_LANDSCAPE_ROWS.json');assert len(rows)==12 and all(r['draws']==1000 for r in rows)
means={d:statistics.mean(r['mean'] for r in rows if r['dose']==d) for d in [1,2,3,4,'reader','random']};label='GRADIENT' if means[1]>=2*means['random'] and means[1]>means[2]>means[3] else 'NO_GRADIENT'
measure=next(json.loads(s) for s in (ROOT/'CLOCK.jsonl').read_text().splitlines() if json.loads(s)['stage']=='M5_landscape_checkpoint')
save('M5_LANDSCAPE.json',dict(label=label,means={str(k):v for k,v in means.items()},rows=rows,off_law_action_perturbations=True,interpretation='Raw action transpositions are report-only; production annealer mutations enforce the exact law. All original measurements retained.',checkpoint=measure,formatting_recovery=clock('landscape_formatting_recovered')))
repairs=read('REPAIR_LOG.json');repairs.append(dict(phase='production',kind='formatting',counted=True,event='M5 completed all12000 draws and saved12 rows, but sorted JSON could not order mixed int/string summary keys. Converted only summary key names to strings and reconstructed the same means/label from the exact saved rows. No draw rerun or value changed. Original traceback preserved in generated/stage3_formatter_pre_fix.log; resume retains original Stage3 start/deadline and M1 receipts.'))
save('REPAIR_LOG.json',repairs);print(label,means,flush=True)
