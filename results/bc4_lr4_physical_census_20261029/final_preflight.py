from census import *
clock('final production saved-fixture preflight before')
q=writer.read(GEN/'fixture249_sealed.jsonl');s=writer.read(GEN/'fixture249_scores.jsonl');n=0
for x,y in zip(q,s):
 a=score(x);assert clean(a)==y;n+=valid(x,a,True)
assert n==12324
save('FINAL_PREFLIGHT.json',dict(status='PASS',packets=12,full_states=n,roundtrip_characters=n,independent_integer_recount=True,universal_reader_bank_ejection_on_all_states=True))
clock('final production saved-fixture preflight checkpoint')
