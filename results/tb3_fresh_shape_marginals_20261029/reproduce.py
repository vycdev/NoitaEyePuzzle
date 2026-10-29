"""Read-only recheck of sealed results and 32 independently decoded packets."""
import study as S
S.verify_pins()
seal=S.read(S.D/'SEAL.json')
for key in ('packets','scores'):assert S.pin(seal[key]['path'])==seal[key]
qs=S.rows(S.G/'main_packets.jsonl');ss=[S.restore_score(x) for x in S.rows(S.G/'main_scores.jsonl')]
a=S.summary(ss);b=S.read(S.D/'RESULT.json');assert a=={k:v for k,v in b.items() if k not in ('language','book_omissions','book_counts')}
for q,s in zip(qs[:32],ss[:32]):
 assert S.V.decode(q)==q['pt'];h,o=S.counts(q['S']);assert h==s['lag_counts'] and o==s['opportunities']
 c,w=S.REF.pool(S.REF.count_packet(q['S'])); assert abs(S.d66(h,o)-S.REF.deviance(c,w))<1e-9
print('PASS: frozen pins, seals, table, 32 independent decodes and lag recounts')
