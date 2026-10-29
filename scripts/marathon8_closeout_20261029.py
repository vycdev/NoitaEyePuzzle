"""Compact receipts and publication metadata for a binding Stage A stop."""
import datetime as dt, hashlib, json, subprocess
from pathlib import Path
import marathon8_card_20261029 as C

def pin(p):
    b=p.read_bytes()
    return {'path':str(p.relative_to(C.ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def receipts():
    C.checkpoint('stage_A_checkpoint_STOP')
    gate=json.loads((C.OUT/'CONTROL_GATE.json').read_text());assert not gate['pass']
    s=json.loads((C.OUT/'CONTROLS.json').read_text())['summary']
    C.save('STAGES.json',{'A':'FAIL; binding stop','B':'NOT RUN: Stage A control gate failed','C':'NOT RUN: Stage A control gate failed','D':'NOT RUN: Stage A control gate failed','E':'NOT RUN: optional probes omitted after Stage A stop','new_encoders_built':0,'scoped_new':0,'new_encoders_killed':0,'new_encoders_partial':0,'new_encoders_candidate':0,'new_encoders_untestable':0,'candidate_key_bits':None,'source_laws_tested':0,'full_mixing_source_fix_success':None,'context_decks_tested':0,'eye_probes':0,'probe_p_values':None,'raw_eye_reads':0,'unknown_key_fits':0,'readable_eye_plaintext':False,'recovery_gate_credit':0,'Tier2_promotions':0})
    C.save('ENCODERS.json',{'rows':[],'status':'NOT RUN','reason':'Explicit task Stage A failure stop; no Stage B catalog, plants or encoders generated.'})
    C.save('SOURCE_LAWS.json',{'rows':[],'status':'NOT RUN','reason':'Stage A failure stop; no conclusion on source-law rescue of full mixing.'})
    C.save('CONTEXT_DECKS.json',{'rows':[],'status':'NOT RUN','reason':'Stage A failure stop; M8/M9/M01 received no new card verdict.'})
    C.save('PROBES.json',{'rows':[],'status':'NOT RUN','raw_eye_reads':0,'protocol_frozen':False,'p_values':None,'reason':'Optional Stage E not entered; neither power nor Eye probes run. NOT RUN is not UNDERPOWERED or NO SIGNAL.'})
    C.save('SUMMARY.json',{'verdict':'STAGE_A_STOP','controls':{k:{'n':v['n'],'failed':v['failed'],'joint':v['joint'],'doubles':v['doubles']} for k,v in s.items()},'card_sha256':json.loads((C.OUT/'CARD_SHA_CHECK.json').read_text())['actual'],'stop_reason':'full also fails flatness because the frozen three-decimal display exceeds the equal stored-exact upper endpoint by 0.00006718597859389774','new_encoders':{'built':0,'new':0,'killed':0,'partial':0,'candidate':0},'source_laws':'NOT RUN','context_decks':'NOT RUN','probes':'NOT RUN','readable_eye_plaintext':False,'control_codec_roundtrip_invocations':384,'distinct_supplied_key_packets':256,'raw_eye_reads':0})
    own=sorted((C.ROOT/'scripts').glob('marathon8_*_20261029.*'))
    copied=[('scripts/card_redteam_20261029.py','scripts/marathon8_card_20261029.py'),('scripts/card_redteam_20261029.cjs','scripts/marathon8_worker_20261029.cjs'),('scripts/mixing_dial_confirmation_20261029.cjs','scripts/marathon8_sampler_20261029.cjs'),('scripts/mixing_dial_flatness_20261029.cjs','scripts/marathon8_deckkeys_20261029.cjs'),('scripts/isomorph_selection_matched_20261028.cjs','scripts/marathon8_detector_20261029.cjs'),('scripts/repetition_counter_20261029.cpp','scripts/marathon8_counter_20261029.cpp')]
    books=json.loads((C.ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
    C.save('PROVENANCE.json',{'launch_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=C.ROOT,text=True).strip(),'copied_from':[{'original':pin(C.ROOT/a),'task_copy':pin(C.ROOT/b)} for a,b in copied],'task_code':[pin(p) for p in own],'card':pin(C.ROOT/'results/marathon7_20261029/FINGERPRINT_CARD.json'),'sampler_diff':pin(C.ROOT/'results/mixing_dial_confirmation_20261029/SAMPLER.diff'),'protocol':pin(C.OUT/'PROTOCOL.json'),'source_root_read_only':'/Users/vycdev/code/NoitaEyePuzzle','nine_pinned_public_books':books,'source_hash_verification':'Reused source loader verifies each original book SHA on loading.','source_scope':'Required notes, ledger/map and reusable detector/scorer source inspected. Built-in A-E coordinate constants are part of those reused implementations; no raw or cached Eye ciphertext file was read or hashed.','workers':'One synchronous controller plus at most one Node or native child; numerical pools one, Node single-threaded; all children joined.','reused_shared_files_modified':False})
    with (C.OUT/'CONTROL_TABLE.tsv').open('w') as f:
        f.write('law\tn\tfailed\tjoint_structure\tdoubles\n')
        for k,v in s.items():f.write(f"{k}\t{v['n']}\t{','.join(v['failed']) or 'none'}\t{v['joint'][0]}\t{v['doubles']}\n")

def manifest():
    files=[pin(p) for p in sorted(C.GEN.rglob('*')) if p.is_file()]
    C.save('GENERATED_MANIFEST.json',{'files':files,'files_count':len(files),'total_bytes':sum(p['bytes'] for p in files),'regenerate':'See REPRODUCE.md; outputs exclusively under ignored generated/.'})
    C.checkpoint('closeout_manifest_checkpoint')

if __name__=='__main__':
    import sys
    globals()[sys.argv[1]]()
