"""Stage0 pins, explicitly allowed A30 historical roundtrips, lane1 folds."""
from a30_legal4_939_common import *
from a30_legal4_939_reference import expand
from a30_legal4_939_physical import rebuild_key,physical_encrypt

def fold(stage):
 rows=[];ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text()
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  content=p.read_text();rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
  text+='\n\n## Folded lane handoff — '+p.stem+'\n\n'+content.replace('](../','](')
  p.unlink()
 if rows:ledger.write_text(text)
 record=R/'LEDGER_FOLD.json';old=read(record)if record.exists()else[];old.append(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),rows=rows));write(record,old)
 return rows

def main():
 clock('stage0_before');t=time.monotonic();commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 write(R/'START.json',dict(commit=commit,start_utc=START.isoformat(),lane=1,step=939,awake_cap_seconds=12600,numerical_cap_seconds=6000,numerical_workers=1,eye_input_access=False,owned_paths=['scripts/a30_legal4_939*','results/a30_legal_rules4_20261102/','notes/A30_LEGAL_RULES4_20261102.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/pending/*_IDEAS_ROWS.md']))
 paths=[ROOT/f'scripts/{name}' for name in ['short_rule_crib923.cpp','short_rule_crib_build.py','short_rule_crib_common.py','short_rule_map932_engine.cpp','short_rule_map932_common.py','short_rule_map932_reference.py','short_rule_map932_physical.py','a30_legal_gate936_engine.cpp','a30_legal_gate936_run.py','a30_legal_gate936_common.py']]
 paths += [ROOT/f'results/short_rule_crib_20261102/CRIB_MODE923_{rule}.md'for rule in RULES]
 paths += [ROOT/f'results/a30_legal_gate_20261102/{n}'for n in ['LEGAL.md','FORECAST.json','GATE_BOOKS.json']]
 rows=[];encoders=[]
 for rule in RULES:
  p=ROOT/f'results/short_rule_crib_20261102/generated/gate_answers/{rule}_30_0_PLANT.json'
  try:
   commitment=read(ROOT/'results/short_rule_crib_20261102/GATE_INPUT_COMMITMENT.json');mr=next(x for cohort in commitment for x in cohort['rows']if x['case']==f'{rule}_30_0_PLANT');assert sha(p)==mr['answer_sha256']
   q=read(p)['packet'];pt=q['plaintext'];key=q['key'];ct=q['ciphertext'];a=expand(params(key,rule));b=rebuild_key(params(key,rule))
   assert encode(pt,a)==ct==physical_encrypt(pt,b)and decode(ct,b)==pt
   op=G/f'replay/{rule}.json';write(op,dict(input=dict(A=30,ciphertext=ct),hits=[dict(key=key,plaintext=pt)]))
   rows.append(dict(rule=rule,label='PASS',stored_path=str(p.relative_to(ROOT)),stored_sha256=sha(p),ciphertext_sha256=digest(ct),plaintext_sha256=digest(pt),key_sha256=digest(key),characters=1027,output=str(op.relative_to(G)),output_sha256=sha(op),byte_exact_encryption=True,known_key_decoding=True))
   encoders.append(dict(rule=rule,A=30,expanded_encoder_sha256=digest(b),shapes=['OPEN_6','OPEN_SHARED_6'],shape_coverage='No crib search is a complete superset of both filters; one encoder, no omitted shape'))
  except Exception as ex:rows.append(dict(rule=rule,label='FAILED_CONTROL',reason=repr(ex)))
 write(R/'PINS.json',dict(commit=commit,files={str(p.relative_to(ROOT)):sha(p)for p in paths},encoders=encoders,forecast_rule='(4 max plant+4 max null)/(slowest rate/1.5)/7200+0.5h'))
 write(R/'REPLAY.json',dict(rows=rows));folds=fold('stage0');charge('stage0_pins_replays',time.monotonic()-t);clock('stage0_checkpoint',replays=len(rows),folds=len(folds),machine_seconds=used())
if __name__=='__main__':main()
