"""Static H6 source preflight. Never imports/executes fetched code or reads Eyes.
Requires the three hash-pinned cache snapshots in this generated directory.
"""
import ast
import argparse
import datetime
import urllib.request
from collections import Counter
import hashlib
import json
from pathlib import Path
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT
OUT=WORK/'results/tier1_h6_syllable_preflight_20261010'
GEN=OUT/'generated'
RESTORE=False
COMMIT='bedbd990b89ad8fa398dcf3bdf197b71fed5e8d5'
PINS={
 'h6_hybrid.py':(8860,'04ce60cf6a90a5733afb69e6d7d47f8bef0a11588f3ae03ca086301ce4d68d88'),
 'finnish.py':(6356,'3f33881855c9f2c5e655c47144623e0a5c2310789fd99c641f11faa1bb77d71f'),
 'finnish_syllables.json':(2555,'c94c935e43cb89e168616211db9216c3986158ed1bf3e979527f21e74820c571')}

def receipt(p):
 if not p.is_file():return dict(path=str(p),exists=False)
 data=p.read_bytes();return dict(path=str(p),bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),exists=True)
def write(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def definition(tree,name):
 n=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
 return dict(first_line=n.lineno,last_line=n.end_lineno)
def main():
 GEN.mkdir(parents=True,exist_ok=True)
 acquisition_path=GEN/'SOURCE_RECEIPTS.json'
 acquisitions=json.loads(acquisition_path.read_bytes()) if acquisition_path.is_file() else []
 for name,(size,pin) in PINS.items():
  target=GEN/name
  if not target.is_file():
   assert RESTORE,'Missing exact source snapshot; use --restore-source to retrieve ONLY the three pinned public files.'
   member='data/finnish_syllables.json' if name=='finnish_syllables.json' else 'tools/'+name
   url='https://raw.githubusercontent.com/GarethLowe/Noita-Eyes/'+COMMIT+'/'+member
   with urllib.request.urlopen(url,timeout=30) as response:raw=response.read();resolved=response.url
   assert len(raw)==size and hashlib.sha256(raw).hexdigest()==pin
   target.write_bytes(raw)
   acquisitions.append(dict(path=str(target),url=url,resolved_url=resolved,bytes=size,sha256=pin,acquired_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_commit=COMMIT,execution_or_import=False))
 if not acquisition_path.is_file():write(acquisition_path,acquisitions)
 sources={}
 for name,(size,pin) in PINS.items():
  p=GEN/name;rec=receipt(p);assert rec['bytes']==size and rec['sha256']==pin;sources[name]=rec
 hsource=(GEN/'h6_hybrid.py').read_text('utf-8');fsource=(GEN/'finnish.py').read_text('utf-8')
 ht=ast.parse(hsource);ft=ast.parse(fsource)
 t=json.loads((GEN/'finnish_syllables.json').read_bytes());top=t['top83'];counts=t['top83_counts']
 assert len(top)==len(set(top))==len(counts)==83 and set(top)==set(counts)
 assert all(counts[a]>=counts[b] for a,b in zip(top,top[1:]))
 tokens=sum(counts.values());assert abs(tokens/t['n_syllables']-t['coverage_top83'])<1e-15
 inventory=[dict(rank=i,unit=s,count=counts[s]) for i,s in enumerate(top)]
 ties=[dict(ranks=[i,i+1],units=[a,b],count=counts[a]) for i,(a,b) in enumerate(zip(top,top[1:])) if counts[a]==counts[b]]
 constants={}
 for node in ht.body:
  if isinstance(node,ast.Assign):
   for target in node.targets:
    if isinstance(target,ast.Name) and target.id in ['SEEDS','LENGTHS','OBSERVED']:constants[target.id]=ast.literal_eval(node.value)
 assert constants['SEEDS']==30 and sum(constants['LENGTHS'])==1036
 key_proposal=[]
 for literal in ['lumikki','Kolmisilm\u00e4','Noita','Sampo','Kalevala','V\u00e4in\u00e4m\u00f6inen','Ilmarinen','Louhi']:
  key=unicodedata.normalize('NFC',' '.join(unicodedata.normalize('NFC',literal).upper().split()))
  residues=[sum(ord(ch) for i,ch in enumerate(key) if i%4==j)%83 for j in range(4)]
  key_proposal.append(dict(literal=literal,normalized=key,period4_residues=residues,independent_keywords=1,executed=False))
 assert len({tuple(k['period4_residues']) for k in key_proposal})==8
 local_names=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json','notes/COLLISION_BUMP_AMBIGUITY.md','notes/COLLISION_PERIOD_INVENTORY.md','scripts/collision_bump_ambiguity.py','results/collision_bump_ambiguity_v1/SOURCE_MANIFEST.json']
 locals=[receipt(ROOT/name) for name in local_names]
 duplicates={}
 for name in ['notes/IDEAS.md','data/research-map.json']:
  duplicates[name]=[dict(line=i,text=line) for i,line in enumerate((ROOT/name).read_text('utf-8-sig').splitlines(),1) if any(s in line.lower() for s in ['h6','syllab','collision-bump','collision_bump','collision_period_inventory'])]
 ranges=dict(h6={name:definition(ht,name) for name in ['enc_p4','enc_ct_p4','enc_pt_p4','enc_tab_pt_p4','enc_tab_ptk','enc_pt_p4_fix','messages','battery','best_key_analysis']},finnish={name:definition(ft,name) for name in ['normalise','syllabify','syllable_stream','build','load_table','load_runs','top83_stream']})
 inputs=dict(date='2026-10-10',tier=1,scope='Source preflight only; no Eye input read/hash/transform and no downloaded code imported/executed.',
  owned_paths=['scripts/tier1_h6_syllable_preflight.py','notes/H6_SYLLABLE_PREFLIGHT.md','results/tier1_h6_syllable_preflight_20261010/**'],
  exact_root_read_allowlist=local_names,local_receipts=locals,
  additional_parent_authorizations=['Only tools/finnish.py at the same pinned commit, static source.','Only data/finnish_syllables.json at the same pinned commit, static JSON. No runs/corpus/eyes module.'],
  primary_blob_url='https://github.com/GarethLowe/Noita-Eyes/blob/'+COMMIT+'/tools/h6_hybrid.py',
  source_commit=COMMIT,source_receipts=json.loads((GEN/'SOURCE_RECEIPTS.json').read_bytes()),
  forbidden_upstream_payloads_not_read=['data/finnish_runs.json','fi_11940.txt','Kalevala raw corpus','tools/eyes.py'],
  source_range_receipts=ranges,duplicate_check=duplicates,
  prior_scope='Collision-bump all83 ambiguity and arbitrary small-inventory period-four bounds are historical. This audit resolves the literal community inventory/provenance; it is not a repeat numerical Eye test.',
  dependencies=['Python3.12 standard library; AST parsing and JSON reading only'],random_seeds=[],
  regeneration='python scripts/tier1_h6_syllable_preflight.py --repo . --workspace .',
  restoration='python scripts/tier1_h6_syllable_preflight.py --repo . --workspace . --restore-source; retrieves ONLY the three pinned raw URLs if missing, verifies bytes/SHA256 before saving, then static AST/JSON audit. No downloaded-source execution.')
 write(OUT/'INPUTS.json',inputs)
 result=dict(status='UNCLEAR',facts_status='Pinned community source inventory/rules identified; Noita identity and cached corpus provenance unverified.',
  tier=1,Eye_inputs_read=0,Eye_transforms=0,nulls=0,actual_key_trials=0,inventory_count=83,inventory=inventory,
  authored_Noita_inventory=False,community_demo=True,inventory_size_matches_Eye_alphabet=True,
  corpus=dict(documentation_claim='Kalevala, Project Gutenberg7000',cached_source_basename=t['source'],provenance_mismatch=True,
   actual_title_URL_corpus_hash_unverified=True,raw_corpus_not_read=True,n_letters=t['n_letters'],n_syllables=t['n_syllables'],distinct_syllables=t['distinct_syllables'],
   selected_tokens=tokens,coverage=t['coverage_top83'],excluded_token_fraction=1-t['coverage_top83']),
  order=dict(selection='Counter(syllable_stream(text)).most_common(N)',mapping='enumerate(table[top83]) gives numeric rank0..82',
   direction='Descending observed source frequency',ties=ties,tie_rule='Counter most_common encounter order for equal counts; first syllable occurrence in normalized stream. Cache preserves concrete order.',
   corpus_content_not_fit_to_Eye_labels='No Eye-label comparison appears in the table-builder; nevertheless N/cardinality is Eye-matched and cache corpus origin is not verified.'),
  units=dict(normalization='lowercase; replace ? by a; collapse all non a-z/?/? to spaces; no Gutenberg/header removal.',
   syllabification='Approximate CV/consonant/diphthong/long-vowel splitter; isolated consonant units are present.',
   word_boundaries_retained=False,word_spacing_or_punctuation_inventory=False,
   out_of_inventory='Cuts contiguous runs rather than emitting catch-all. Runs shorter than2 dropped; build keeps runs length>=5 until at least60000 symbols.',
   exact_build_requires_unread_corpus=True),
  enc_pt_p4_fix=dict(signature='enc_pt_p4_fix(p, key, pi)',p='Sequence of numeric syllable ranks0..82.',
   key='Sequence with at least4 numeric residues; only key[0..3] used. Battery draws four independent rng.randrange(N) values. No keyword derivation is authored.',
   pi='Unused in this function.',N='Imported from unread eyes module; comments, cache and historical audited rule identify intended modulus83.',
   reset='last=0; prev=None; i starts0; key phase i%4. Each message calls encoder anew with same key; first output is unbumped.',
   raw='v=(x+last+key[i%4]) mod83',repair='If v==prev, emit (v+1) mod83, otherwise emit v. Then last=x; prev=emitted.',
   framing='One output per numeric unit. H6 shuffles cached runs and concatenates/slices them to nine fixed lengths; no authored header/marker treatment.',
   ambiguity='At each i>=1 where c[i]=(c[i-1]+1) mod83, both epsilon0/1 inverses exist. Else epsilon0; first epsilon0. p[i]=(c[i]-epsilon-p[i-1]-k[i%4]) mod83. Full83 inventory leaves exactly2^J numeric preimages per fixed key/reset.',
   no_unique_ciphertext_only_decoder=True),
  battery=dict(source_constants=constants,total_message_slots=1036,source_metric_normalizer=1027,normalizer_mismatch_not_recomputed=True,
   simulations='30 seeded random keys/permutations, synthetic concatenated corpus controls; not a Noita source encoder or solved decryption.',
   six_candidates=['p4','ct+p4','pt+p4','tab(pt)+p4','tab(pt+p4)','pt+p4+fix'],key_seed_rule='random.Random(500+s), s0..29',
   best_key_analysis='Separate synthetic random/phase analysis; not performed here.'),
  unexecuted_literal_key_proposal=dict(status='PENDING_ROOT_MENU_AUTHORIZATION',eight_starters=key_proposal,
   derivation='NFC uppercase whitespace normalization; k[j]=sum(ord(K[i]) for i%4==j) mod83, j0..3. One supplied word, no optimizer/scale/permutation.',
   proposed_application='Exact enc_pt_p4_fix numeric rule, full canonical forward reset0/phase0, decode full stream and inspect suffix16 with previous-plaintext state carried. Root will authorize exact menu separately.',
   branch_rule='Keep every inverse edge/path and multiplicity in a counted DAG; no beam, language pruning or readable-branch-bit selection. Preserve all header branches into body. Reencrypt each represented path or certify every edge by the literal encoder equation.',
   readout='Literal source-ranked units only, without guessed word boundaries/punctuation; report ambiguity explicitly. No Eye execution in this preflight.'),
  limitations=['Community hypothesis only; no Noita-authoring provenance.','Documentation PG7000 conflicts with cache fi_11940.txt; actual corpus unverified.','Top83 is frequency truncated, not a full Finnish inventory.','Fixed-key bump inverse is nonunique; syllable concatenation also loses word boundaries.','Known historical small-inventory bounds do not exclude this83-unit choice.'],
  dependencies=inputs['dependencies'],regeneration=inputs['regeneration'])
 url=inputs['primary_blob_url'];furl='https://github.com/GarethLowe/Noita-Eyes/blob/'+COMMIT+'/tools/finnish.py';turl='https://github.com/GarethLowe/Noita-Eyes/blob/'+COMMIT+'/data/finnish_syllables.json'
 lines=['# H6 syllable source preflight ? October 10, 2026','',
 'UNCLEAR as a Noita mechanism; literal community inventory resolved. **0 Eye inputs, transforms, nulls or key trials.** No fetched code was executed/imported.','',
 f'[Pinned H6]({url}) calls a corpus table imported from [finnish.py]({furl}); the [cached table]({turl}) supplies the83 ordered units below. This is a community demonstration, not Noita source. Its size matches the Eye alphabet.','',
 'Provenance conflict: module documentation says Kalevala/PG7000; cache says `fi_11940.txt`. No title, raw source or corpus hash was verified. There are211,652 tokens/2,212 distinct units; top83 totals110,773 tokens (52.3373% coverage). Count ordering descends; ties27/28,50/51,62/63 follow encounter order. The approximation emits isolated consonants. Word boundaries/punctuation are absent; unsupported units cut control runs.','',
 '## Ordered cache inventory','',
 '| Rank | Unit | Count |','|---:|---|---:|']
 lines.extend(f"| {row['rank']} | {row['unit']} | {row['count']} |" for row in inventory)
 lines+=['','## Exact encoder and framing','',
 '`enc_pt_p4_fix(p, key, pi)` consumes numeric units. Key has four used residues; `pi` is ignored. It resets previous plaintext to0, previous ciphertext to absent, phase to0. Raw is `(p[i]+p[i-1]+key[i%4]) mod83`; equality with previous output adds1 modulo83. Then previous plaintext/output advance. Every message resets.','',
 'H6 uses random four-residue keys and shuffled cached runs sliced to lengths99,103,118,102,137,124,119,120,114 (total1036). It authors no keyword derivation or special16-symbol header. Its metric normalizer1027 differs from that length sum. This preflight did not rerun it.','',
 'The prior collision audit already proves exactly2^J inverse numeric paths per fixed key/reset, J counting successor-output opportunities. The historical73-unit necessary bound under its separate marker-removed framing does not reject83 units.','',
 '## Proposed literal-key follow-up ? not executed','',
 'One normalized starter keyword folds Unicode ordinals into four phase sums modulo83. Eight starters are listed with their residues in RESULT.json. Root will separately authorize the finite menu: full forward decoding, inspect suffix16 while retaining all header state/branches. A counted inverse DAG retains every collision edge/path; no readable branch-bit selection, beam or optimizer. Render exact units without guessing word boundaries, and verify numerical reencryption.','',
 '## Pins and regeneration','']
 for name,r in sources.items():lines.append(f"- `{name}`: {r['bytes']} bytes; SHA256 `{r['sha256']}`.")
 lines+=['','Cached source paths are `results/tier1_h6_syllable_preflight_20261010/generated/{h6_hybrid.py,finnish.py,finnish_syllables.json}`. The named source-manifest path in the older root audit is absent; no neighboring results files were searched.','',
 'With these exact cache snapshots present, run `python scripts/tier1_h6_syllable_preflight.py --repo . --workspace .`. This uses only stdlib AST/JSON and exact named local receipts; it never reads Eyes or executes the snapshots. INPUTS.json records authorized paths/acquisition, RESULT.json records the size/hash manifest.','']
 lines+=['Exact fresh-cache restoration: `python scripts/tier1_h6_syllable_preflight.py --repo . --workspace . --restore-source`. Only missing snapshots are fetched and pinned before static parsing.','']
 for name in PINS:
  member='data/finnish_syllables.json' if name=='finnish_syllables.json' else 'tools/'+name
  lines.append('- `https://raw.githubusercontent.com/GarethLowe/Noita-Eyes/'+COMMIT+'/'+member+'`')
 lines+=['','Tracked helper: `scripts/tier1_h6_syllable_preflight.py`; its exact hash/location is in RESULT.json. Historical acquisition receipts and original generated helper remain unchanged.','']
 note=WORK/'notes/H6_SYLLABLE_PREFLIGHT.md';note.parent.mkdir(parents=True,exist_ok=True);note.write_text('\n'.join(lines),encoding='utf-8',newline='\n')
 result['artifacts']=dict(tracked_static_helper=receipt(Path(__file__)),note=receipt(note),inputs=receipt(OUT/'INPUTS.json'),generated=[receipt(GEN/name) for name in list(PINS)+['SOURCE_RECEIPTS.json','REGENERATE_PREFLIGHT.py']])
 result['post_run_reproducibility_adjustment']=dict(original_note_sha256='07504ff13c086127e29cd050a87550b2f7c33d117f16d26d86cd363e36d7dfca',original_inputs_sha256='5d92491ca11587cb47bcdfdfe303fddd2d15ca843b148ba5e802b0173ee1688a',original_result_sha256='5ff1da052c34f65628b8585e799593658e89fa0f4ac8ee63a75e2be684b52465',original_ignored_helper=receipt(GEN/'REGENERATE_PREFLIGHT.py'),source_acquisition_receipts_preserved=True,no_new_fetch_performed=not RESTORE,source_ast_facts_unchanged=True)
 write(OUT/'RESULT.json',result)
 for name in ['INPUTS.json','RESULT.json']:assert (OUT/name).stat().st_size<1048576
 print(json.dumps(dict(status='UNCLEAR',inventory83=len(top),corpus=t['source'],coverage=t['coverage_top83'],Eye_transforms=0,key_trials=0,note=receipt(note),inputs=receipt(OUT/'INPUTS.json'),result=receipt(OUT/'RESULT.json')),ensure_ascii=True))

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repo',type=Path,default=ROOT);parser.add_argument('--workspace',type=Path);parser.add_argument('--restore-source',action='store_true')
 args=parser.parse_args();ROOT=args.repo.resolve();WORK=(args.workspace or ROOT).resolve();OUT=WORK/'results/tier1_h6_syllable_preflight_20261010';GEN=OUT/'generated';RESTORE=args.restore_source
 main()
