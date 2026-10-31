from common750 import *
p=P/'validate750.py';s=p.read_text().replace("slow_audit(stage);regeneration(stage);replay_tables(stage,name)","slow_audit(stage);regeneration(stage);replay_tables(stage,name)");p.write_text(s)
