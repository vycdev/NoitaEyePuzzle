from runner731 import *
from consumer731 import *
from independent731 import rebuild
stage=sys.argv[1];clock(stage+'_report_before');g=G/stage;alloc={int(k):v for k,v in load(g/'allocation.json').items()};rs=list(rows(g/'rows.jsonl'));z=summarize(rs,alloc,ARMS);assert z==rebuild(rs,alloc,ARMS)
(D/(stage.upper()+'_SUMMARY.json')).write_text(dump(z));(D/(stage.upper()+'_TABLE.md')).write_text(render(z));(D/(stage.upper()+'_BOOTSTRAP.json')).write_text(dump(bootstrap(rs,alloc,ARMS)));clock(stage+'_report_checkpoint')
