"""Owner-requested existing-node map update, preserving historical statements."""
from ks1116_common import *
def main():
    clock('stage5_map_record_before');path=ROOT/'data/research-map.json';data=read(path);node=next(n for n in data['nodes']if n['id']=='deck-shuffles')
    observed=' Step1116 exact shared-map key search: 12 exhaustive key-set controls, four supplied-key plants, four proved faults and a16case new-lookahead map-unshared mutant pass. Eight spread members on four fresh prose plants and four strict nulls give16EMPTY/48CAPPED,749125nodes,zero returned keys; all four true-member plants cap. Null zero-key counts4/0/0/1/1/3/2/1of4. KSHARE_WALL, not powered or priced; completed-only200call projection3580.262seconds exceeds3000seconds and omits capped completion costs. Literal replay136keys/9694characters and four plant/null seed histories pass. Zero Eye packet reads/hashes, censuses, fresh owner gates or decodes; no readable text.'
    limits=' Step1116 uses a nonqualifying diagnostic source cohort: whole continuous prose windows preserve all36reset forks/no doubles but all four depart from the historical first49sharing mask. Source-only preplant pool/start amendments and the JSON key-type harness correction are preserved. Capped counts remain UNKNOWN, not EMPTY or exclusions; four-path Knuth estimates up to1.73e25nodes are noisy diagnostics, not bounds. No recovery-gate credit or justified under40hour queue request.'
    if 'Step1116 exact shared-map'not in node['observed']:node['observed']+=observed
    if 'Step1116 uses a nonqualifying'not in node['limits']:node['limits']+=limits
    node['next']='Build a trail-based shared-letter-map propagator with conflict learning, then measure complete synthetic key counts on continuous prose before another Eye census proposal.'
    evidence=[('Step1116 exact shared-map calibration and limits','notes/KSHARE_20261106.md'),('Step1116 shared-map soundness before controls','results/kshare_1116_20261106/SOUNDNESS1116.md'),('Step1116 sealed power and price results','results/kshare_1116_20261106/PILOT1116.json'),('Step1116 independent physical replay','results/kshare_1116_20261106/INDEPENDENT_REPLAY1116.json')]
    for label,p in evidence:
        if not any(e['path']==p for e in node['evidence']):node['evidence'].append(dict(label=label,path=p))
    if not any(h['summary'].startswith('Step1116:')for h in data['history']):data['history'].insert(0,dict(date='2026-11-06',summary='Step1116: exact common letter-map and naming search passes12exhaustive sets/four supplied keys/four faults/16unshared-mutant comparisons. Diagnostic prose pilot64calls:16EMPTY/48CAPPED,zero keys,749125nodes; all four true-member plants cap. Four parents miss the49sharing mask. Not powered/priced,zero Eye reads/gates/decodes and no readable text. Independent136key/9694character reencryption and four plant/null seed histories pass.'))
    data['updated']='2026-11-06';write(path,data)
    subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    manifest=read(R/'GENERATED_MANIFEST1116.json');manifest['scripts']=[pin(p)for p in sorted((ROOT/'scripts').glob('ks1116_*'))];write(R/'GENERATED_MANIFEST1116.json',manifest)
    validation=read(R/'FINAL_VALIDATION1116.json');validation['map_node_updated']='deck-shuffles';validation['map_scope']='Existing node calibration appendix, open status preserved; no new node or Tier2 promotion.';write(R/'FINAL_VALIDATION1116.json',validation)
    clock('stage5_map_record_complete',node='deck-shuffles',status=node['status']);checkpoint('link shared-map calibration in existing open deck map node',extra=['data/research-map.json','research-map.html'])
if __name__=='__main__':main()
