"""Hash only exact owned generated data and named public source/code pins."""
import hashlib,json,pathlib,subprocess
from redteam_detector_20261029 import ROOT,OUT,save,checkpoint

def pin(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=h.hexdigest())
def main():
 checkpoint('inventory_start');files=[pin(p) for p in sorted((OUT/'generated').rglob('*')) if p.is_file()]
 save('GENERATED_MANIFEST.json',dict(files=len(files),total_bytes=sum(x['bytes'] for x in files),inventory=files,scope='Only this task generated directory; no enclosing checkout/results/private traversal',regeneration='REPRODUCE.md; old seed/protocol pins unchanged'))
 originals=['AGENTS.md','scripts/isomorph_selection_matched_20261028.cjs','scripts/idea_marathon_5_20261028.cjs','scripts/fingerprint_catalogue_20261029.cjs','scripts/family_discrimination_20261027.cjs','scripts/related_text_models_20261025.cjs','scripts/selection_matched_families_null_20261028.cjs','scripts/selection_matched_families_diagnostics_20261028.py','results/fingerprint_catalogue_20261029/PROTOCOL.json','results/isomorph_selection_matched_20261028/PROTOCOL.json','results/idea_marathon_5_20261028/PROTOCOL.json','results/selection_matched_families_20261028/PROTOCOL.json','results/passage_map_group_structure_20261029/MAPS.json','results/affine_certificates_and_bombe_20261029/PROTOCOL.json']
 unchanged=[]
 for name in originals:
  b=subprocess.check_output(['git','show','915923a6:'+name],cwd=ROOT);path=ROOT/name;assert b==path.read_bytes();unchanged.append(pin(path))
 own=[pin(p) for p in sorted((ROOT/'scripts').glob('redteam_*_20261029.*')) if p.is_file()]
 save('SOURCE_AUDIT.json',dict(baseline='915923a6',historical_unchanged=True,original_named_pins=unchanged,new_code=own,independence=dict(detector='Initial full result before original source',counter='Initial Eye counts before original source; lexical/cycle-length fixes after inspection',affine='Both composition orders before original source; left-to-right correction after protocol',translation='Enumerator written before, executed after protocol/source snippet',null='Certified implementation inspected only after complete result; related older sampler displayed early, qualifies isolation',dose='Published encoders reused intentionally; new detector/counter'),private_fixture_or_scratch_access=False,AGENTS_completed_sections_added=0))
 stage2=json.load(open(OUT/'STAGE2_PILOT.json'));stage5=json.load(open(OUT/'STAGE5.json'))
 save('STAGE_SUMMARY.json',dict(detector=dict(count=18,mismatches=0,performance_replay=json.load(open(OUT/'STAGE1_PERFORMANCE_REPLAY.json'))),counter=dict(observed=[69,119,17,59],packets=485,mismatches=0,peak_rss_bytes=max(x['result']['peak_rss_bytes'] for x in json.load(open(OUT/'DENSE.json')))),certificates=dict(confirmed=True,performance_replay=json.load(open(OUT/'STAGE3_PERFORMANCE_REPLAY.json'))),null=dict(samples=8192,status='empirical diagnostics pass',peak_rss_bytes=None,memory_status='instrumented replay trailing time -l metadata request denied; see STAGE4_PERFORMANCE_REPLAY.json',source_independence_qualified=True),dose=dict(fast=96,full_exact=stage5['full_exact'],status=stage5['status'],peak_native_rss_bytes=max(c['peak_native_rss_bytes'] for c in stage5['cells']))))
 checkpoint('inventory_done')
if __name__=='__main__':main()
