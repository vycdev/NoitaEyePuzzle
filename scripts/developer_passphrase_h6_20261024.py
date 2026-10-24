"""Manual-diagnostic supplied-key H6 check, preserving failed dictionary calibration.
All legal inverse branches are enumerated under the inherited128-path cap.
No scorer threshold, fitted key or original-key gate credit is claimed.
"""
import collections,json,random,time
import developer_passphrases_20261024 as t
np,base=t.setup()
import tier1_h6_literal_syllables as old
TABLE=t.ROOT/'results/tier1_h6_syllable_preflight_20261010/generated/finnish_syllables.json'
t.END=time.monotonic()+600;t.guard();raw=TABLE.read_bytes();assert t.sha(raw)=='c94c935e43cb89e168616211db9216c3986158ed1bf3e979527f21e74820c571';units=json.loads(raw)['top83'];keys=t.load('KEYS.json')['keys'];rng=random.Random(2026102452);seen={};aliases=[]
for k in keys:
 residue=tuple(old.key4(k['key']))
 if residue not in seen:seen[residue]=[]
 seen[residue].append(k['id'])
 for _ in range(2):
  t.guard();p=[rng.randrange(83) for _ in range(40)];wire=old.encode(p,list(residue));inv=old.inverses(wire,list(residue),cap=None);assert any(x['plain']==p for x in inv['paths'])
t.save('H6_PROTOCOL.json',dict(utc=t.utc(),keys=len(keys),distinct_key_residues=len(seen),exact_aliases=len(keys)-len(seen),key4='Sum codepoints at positions modulo4, reduce modulo83; exact requested spelling, no hidden case normalization.',full_frame='c0..end text; phase0, previous plaintext0, absent previous ciphertext. Every bump inverse retained; body display is carried suffix16, not cold reset.',branch_cap=128,unit_table_sha256=t.sha(raw),public_numeric_roundtrips=2*len(keys),inherited_failed_dictionary_controls='Ranks148347 and487 remain failures. This small supplied-key/manual diagnostic does not regrade them or claim scorer calibration.',ranking='Use retained conditional character likelihood only to choose diagnostic displays. Every legal inverse is generated and re-encrypted. No word boundaries or repairs.',gate_credit=0))
models=np.load(base.GEN/'ngrams.npy');messages=t.eye();results=[];counts=collections.Counter()
for residue,ids in seen.items():
 t.guard();rows=[];joint=0
 for name in t.NAMES:
  got=old.inverses(messages[name],list(residue),cap=128)
  if got['capped']:counts['capped_messages']+=1;rows.append(dict(message=name,status='UNKNOWN_CAP',total_paths=got['total_paths']));continue
  outputs=[]
  for path in got['paths']:
   assert old.encode(path['plain'],list(residue))==messages[name];text=''.join(units[x] for x in path['plain']).upper();assert all(c in base.CHARS for c in text);scores=[0.,0.];a=b=30
   for c in text:
    z=base.CHARS.index(c)
    for lang in range(2):scores[lang]+=models[lang,a,b,z]
    a,b=b,z
   outputs.append(dict(path_id=path['path_id'],text=text,score=max(scores)/len(text),exact_reencryption=True));counts['numeric_paths']+=1
  outputs.sort(key=lambda x:-x['score']);joint+=outputs[0]['score'];rows.append(dict(message=name,status='COMPLETE_ENUMERATION',total_paths=got['total_paths'],outputs=outputs))
 results.append(dict(key_ids=ids,residues=residue,joint_diagnostic_score=joint/9,messages=rows));counts['key_residue_configs']+=1
results.sort(key=lambda r:-r['joint_diagnostic_score']);t.save('generated/H6_OUTPUTS.json',results)
t.save('H6.json',dict(status='COMPLETE_WITH_DECLARED_CAPS' if counts['capped_messages'] else 'COMPLETE',utc=t.utc(),keys=len(keys),distinct_residue_configurations=len(seen),counts=dict(counts),all_enumerated_paths_reencrypt=True,top_selected_keys=min(12,len(results)),reading_pending=True,verdict='Pending manual review; inherited failed scorer calibration is unchanged.',gate_credit=0));print('H6',dict(counts),flush=True)
