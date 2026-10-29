import json
import pipeline as P,freeze,finalize
P.clock('pipeline rehearsal before');(P.G/'rehearsal_jobs.json').write_text((P.G/'saved_jobs.json').read_text());p=freeze.protocol(True);freeze.write(p)
q,s=P.draw('rehearsal');assert q==P.rows(P.G/'saved_replay_v4.jsonl');checks=P.validate(q,s)
# Exercise replay and exact equality with the same first eight paired trial IDs.
trials=list(dict.fromkeys(x['trial'] for x in q))[:8];chosen=[x for x in q if x['trial'] in trials]
(P.G/'rehearsal_replay_jobs.json').write_text(json.dumps([{k:x[k] for k in ('id','trial','control','stage')} for x in chosen]))
P.run(P.G/'rehearsal_replay_jobs.json',P.G/'rehearsal_replay_packets.jsonl',P.G/'rehearsal_replay_io.json');assert P.rows(P.G/'rehearsal_replay_packets.jsonl')==chosen
z={'card':{'structure':{'x':{'pass':True}},'doubles':0},'S2':{'inside':True},'guards':0};assert P.pilot_pass(z,1);z['guards']=1;assert not P.pilot_pass(z,1)
P.save('REHEARSAL_BRANCHES.json',{'status':'PASS','generated_packets':len(q),'checks':len(checks),'replayed_pairs':8,'summary_bootstrap_and_receipts':True,'decision_pass_and_fail':True,'finalizer':finalize.manifest([P.G/'saved_jobs.json',P.G/'saved_replay_v4.jsonl'])})
(P.G/'rehearsal_protocol.json').write_text((P.P/'PROTOCOL.json').read_text());P.clock('pipeline rehearsal checkpoint')
