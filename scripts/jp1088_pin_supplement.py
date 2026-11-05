"""Read-only, exact-path historical binary availability and extra receipt pins."""
from jp1088_common import *
def main():
    rows=[]
    for folder in ['kp_redteam_965_20261103','struct_actions_970_20261103']:
        mf=ROOT/'results'/folder/'SHA_MANIFEST.json';data=read(mf)
        manifest_binary=next(x for x in data if x['path']==f'results/{folder}/generated/solver')
        expected=read(ROOT/'results/kp_redteam_965_20261103/RESUME_FREEZE.json')['binary'] if folder.startswith('kp_') else manifest_binary
        found=[]
        for lane in range(1,16):
            root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
            p=root/expected['path']
            if p.is_file():
                h=sha(p);found.append(dict(lane=lane,path=str(p),sha256=h,matches=h==expected['sha256']))
        rows.append(dict(task=folder,expected=expected,earlier_manifest_binary=manifest_binary,accessible_binaries=found,
                         exact_frozen_binary_available=any(x['matches'] for x in found)))
    paths=['results/crib_rung_20261102/FORM.json','results/crib_rung_20261102/pins/sampler867.py',
           'results/kp_redteam_965_20261103/RESUME_FREEZE.json',
           'results/kp_redteam_965_20261103/SOURCE_PROVENANCE.json',
           'scripts/jl964_independent.py','scripts/arc_tied_935_check.py','scripts/an1063_stage0.py',
           'results/copy_cores_1071_20261105/CORES1071.json',
           'results/copytransport_1085_20261105/TRANSPORT_THEORY1085.md',
           'results/m69c_989_20261103/FREEZE989.json','results/tail_pilot_1078_20261105/JOBQUEUE1078.json']
    files=[pin(ROOT/p) for p in paths]
    collected=read(ROOT/'results/longjob_handover_1045_20261105/COLLECTED964.json')
    p=ROOT/'results/longjob_handover_1045_20261105/generated/collected964/CALL_HASH_MANIFEST.json'
    assert sha(p)==collected['call_manifest_sha256']
    files.append(pin(p))
    write(R/'PIN_SUPPLEMENT1088.json',dict(files=files,historical_binaries=rows,
          method='Exact named files in each of15clones, read-only. No long-job copies, protected aliases or unrelated generated directories enumerated.',
          source_limit='965 final source was historically missing; the explicitly attributed preserved diagnostic_v2 snapshot is the new native fork base. Frozen binary availability is recorded, never silently replaced by another version.'))
if __name__=='__main__':main()
