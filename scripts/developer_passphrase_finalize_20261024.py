"""Hash only this task's generated tree and explicitly named public inputs.
Never scans historical result directories or reads save files. Metadata only.
"""
import collections,hashlib,importlib.metadata,json,platform,sys,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/developer_passphrases_20261024';GEN=OUT/'generated'
DEADLINE=datetime(2026,10,24,20,34,18,tzinfo=timezone.utc).timestamp();END=time.monotonic()+120

def guard():
 if time.time()>=DEADLINE or time.monotonic()>=END:raise TimeoutError('Metadata closeout cap')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while True:
   guard();b=f.read(1024*1024)
   if not b:break
   h.update(b)
 return h.hexdigest()
def pin(p):return dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=digest(p))
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf8')
inputs=['data/derived/messages.json','results/game_assets.json','results/dictionary_key_sweep_20261023/generated/CONFIGS.json','results/dictionary_key_sweep_20261023/generated/keys.txt','results/dictionary_key_sweep_20261023/generated/noita_keys.txt','results/dictionary_key_sweep_20261023/generated/ngrams.npy','results/dictionary_key_sweep_20261023/generated/purho_static.npz','results/dictionary_key_sweep_20261023/RUN_MENU.json','results/dictionary_key_sweep_20261023/EXTRA_PROTOCOL.json','results/dictionary_key_sweep_20261023/LEGACY_PROTOCOL.json','results/tier1_h6_syllable_preflight_20261010/generated/finnish_syllables.json','results/purho_card_magic_20261023/generated/public/MemoBinTester/workdir/mnemonica.txt']
sources=['dictionary_key_sweep.py','dictionary_cipher_core.py','dictionary_extra_families.py','dictionary_legacy_families.py','dictionary_purho_families.py','dictionary_spritz.py','dictionary_crc_recipes.py','card_trick_key_sweep.py','purho_card_magic.py','magician_procedures_20261024.py','elmsley_and_classic_20261024.py','tier1_h6_literal_syllables.py','tier1_spritz_feedback.py','tier1_keyword_lc4_rectangle.py','tier1_keyword_deck.py','tier1_keyword_xgak.py','tier1_keyword_chaocipher.py','tier1_solitaire83_cyclic.py','tier1_mirdek_gap.py','tier1_gromark_gap.py','class_xgak.py','tier1_faro_hold_deck.py']
for n in ['EXTRA_PROTOCOL.json','LEGACY_PROTOCOL.json']:
 for r in json.loads((ROOT/'results/dictionary_key_sweep_20261023'/n).read_bytes())['records']:sources.append(r['source'])
sourcepins=[pin(ROOT/'scripts'/n) for n in sorted(set(sources))]
inputpins=[pin(ROOT/n) for n in inputs]
# Directory enumeration is restricted to the new, agent-owned generated tree.
rows=[]
for p in sorted(GEN.rglob('*')):
 guard()
 if p.is_file() and p.name!='GENERATED_FILE_MANIFEST.json':rows.append(pin(p))
full=json.dumps(rows,indent=2)+'\n';(GEN/'GENERATED_FILE_MANIFEST.json').write_text(full,encoding='utf8')
groups=collections.defaultdict(list)
for r in rows:
 rel=Path(r['path']).relative_to('results/developer_passphrases_20261024/generated');group=rel.parts[0] if len(rel.parts)>1 else 'top_level';groups[group].append(r)
summary={g:dict(files=len(rs),bytes=sum(r['bytes'] for r in rs),entry_manifest_sha256=hashlib.sha256(json.dumps(rs,sort_keys=True,separators=(',',':')).encode()).hexdigest()) for g,rs in groups.items()}
newsrc=[pin(p) for p in sorted((ROOT/'scripts').glob('developer_passphrase*20261024.*')) if p.suffix in ('.py','.cpp')]
packages={n:importlib.metadata.version(n) for n in ['numpy','numba','llvmlite','pycryptodome','capstone','pefile']}
save('MANIFEST.json',dict(utc=datetime.now(timezone.utc).isoformat(),scope='Only this task generated tree, explicitly named prior public inputs and cipher source files. No save files read, hashed or retained by this step.',generated_manifest=pin(GEN/'GENERATED_FILE_MANIFEST.json'),generated_groups=summary,generated_total_files=len(rows),generated_total_bytes=sum(r['bytes'] for r in rows),new_sources=newsrc,preserved_historical_sources=sourcepins,public_inputs=inputpins,dependencies=dict(python=sys.version,platform=platform.platform(),packages=packages,compiler='LLVM clang++21.1.8 -O3 -std=c++17'),regeneration='See notes/DEVELOPER_PASSPHRASES_20261024.md. Declared UTC guards intentionally prevent unapproved later continuation. Manifests contain no save content or executable bytes.',gate_credit=0))
start=json.loads((OUT/'START.json').read_bytes());start['closeout_amendment_utc']=datetime.now(timezone.utc).isoformat();start['owned_paths']=[r['path'] for r in newsrc]+['results/developer_passphrases_20261024/','notes/DEVELOPER_PASSPHRASES_20261024.md','notes/IDEAS.md','AGENTS.md','README.md','data/research-map.json','research-map.html'];start['input_allowlist']=sorted(set(['AGENTS.md','README.md','notes/IDEAS.md','notes/DICTIONARY_KEY_SWEEP_20261023.md','data/research-map.json']+inputs+[r['path'] for r in sourcepins]+['C:/Program Files (x86)/Steam/steamapps/common/Noita/noita.exe','C:/Program Files (x86)/Steam/steamapps/common/Noita/noita_dev.exe','%USERPROFILE%/AppData/LocalLow/Nolla_Games_Noita/save00/session_numbers.salakieli','%USERPROFILE%/AppData/LocalLow/Nolla_Games_Noita/save00/stats/_stats.salakieli','%USERPROFILE%/AppData/LocalLow/Nolla_Games_Noita/save00/stats/_streaks.salakieli']));start['shell_initialization']='Initial default-sandbox helper failed; explicit escalated PowerShell and Node execFile with windowsHide worked. No automatic review rejection.';start['dependencies']='Initial public pip network attempt blocked (tool transcript); public PyPI installation into ignored venv subsequently completed. No login-dependent download.';save('START.json',start)
manual=json.loads((OUT/'MANUAL_REVIEW.json').read_bytes());assert manual['literal']['packets']==57 and manual['pairs']['packets']==18 and manual['procedures']['distinct_packets']==156
save('VERIFICATION.json',dict(utc=datetime.now(timezone.utc).isoformat(),metadata_cap_seconds=120,generated_manifest_complete=True,historical_sources_pinned=len(sourcepins),input_files_pinned=len(inputpins),manual_receipt_consistent=True,save_content_retention=False,unknown_key_fits=0,original_key_gate_credit=0,original_key_gate_changed=False,computations_finished=True,notes='Cipher controls, source domain audit, exact selected prefix re-encryption and native independent replays are separate receipts. Final staged artifact and research-map checks are recorded in CLOSEOUT.json.'))
print(json.dumps(dict(generated_files=len(rows),generated_bytes=sum(r['bytes'] for r in rows),historical_sources=len(sourcepins),public_inputs=len(inputpins),packages=packages)),flush=True)
