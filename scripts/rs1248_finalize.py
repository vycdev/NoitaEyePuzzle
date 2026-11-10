"""Closeout: independent table reconstruction, provenance and artifact pins."""
from rs1248_common import *
import ast
def run():
    clock('closeout_before')
    obs=read(R/'EYE_MEASUREMENTS.json')['metrics'];comparison=read(R/'EYE_COMPARISON.json');main=read(R/'MAIN.json')
    assert main['controls']==110592 and main['correction_placements']==24
    def check_rank(numerator,published):
        # Compare exact tail numerators, independent of whether24 is multiplied
        # before or after floating division by4097 in the display value.
        if published<1:assert numerator==round(published*4097/24)
        else:assert 24*numerator>=4097
    fields=0
    for cell in comparison['results']:
        z=np.load(G/f"{cell['lang']}_{cell['kind']}.npz");names=z['metrics'].tolist();train=z['train'];test=z['test']
        assert train.shape==(512,53) and test.shape==(4096,53) and set(names)==set(main['kept'])
        refs=[];actual={}
        for j,k in enumerate(names):
            mean=float(np.mean(train[:,j]));sd=max(1e-9,float(np.std(train[:,j],ddof=1)))
            if cell['kind']!='C0nd' or k!='G1':refs.append(abs((test[:,j]-mean)/sd))
            actual[k]=abs((obs[k]-mean)/sd)
        maximum=np.maximum.reduce(refs)
        score=max(v for k,v in actual.items() if cell['kind']!='C0nd' or k!='G1')
        check_rank(1+sum(float(x)>=score for x in maximum),cell['p_adjusted'])
        for metric in cell['per_metric']:
            check_rank(1+sum(float(x)>=actual[metric['metric']] for x in maximum),metric['p_adjusted']);fields+=1
    for p in sorted((ROOT/'scripts').glob('rs1248_*.py')):ast.parse(p.read_text())
    docpaths=[ROOT/'notes/RETSPEC_20261110.md',ROOT/'notes/pending/step1248_IDEAS_ROWS.md',*R.glob('*.md')]
    checked=0
    for p in docpaths:
        for link in re.findall(r'\[[^\]]*\]\(([^)]+)\)',p.read_text()):
            if '://' in link or link.startswith('#'):continue
            assert (p.parent/link.split('#')[0]).exists(),(str(p),link)
            checked+=1
    # Final artifacts include the original diagnostic snapshots, all named-axis
    # arrays, and both separate triangle panels. No cache or public book copied.
    files=sorted(G.glob('*.npz'))+sorted(G.glob('*.json'))
    for folder in ('initial_fork_diagnostic','before_destination_supplement','metric_order_check'):
        files+=sorted((G/folder).glob('*.json'))
    dump('GENERATED_MANIFEST',dict(files=[pin(p) for p in files],total_bytes=sum(p.stat().st_size for p in files),
        regeneration='See REPRODUCE.md; do not overwrite original cohorts. Scientific metric arrays compare after alignment by their stored names. ZIP timestamps and clocks are not scientific data.',
        sources=[pin(ROOT/p) for p in SOURCES.values()],scripts=[pin(p) for p in sorted((ROOT/'scripts').glob('rs1248_*.py'))]))
    dump('FINAL_CHECKS',dict(independent_corrected_p_values=fields,omnibus_placements=24,passed=True,local_links_checked=checked,
        law_indicators=334800,stored_full_size_seed_replays=48,matched_main_packets=110592,pilot_packets=240,triangle_encodings=700,
        resource='At most2 single-thread numerical workers; original and fixed-destination main panels overlap. All other numerical helpers serialized to stay within2. No detached workers.',
        provenance='Historical-note/ledger review preceded measurements; the shared research-map reference review was completed during closeout, not before the pilot. No shared ledger/map was edited or built. The novel scope is fresh C0/C0nd full-move priors, exact opening dedup and independent single-packet control placement, not a rerun of873 failed tests.',
        preservation='No private fixture, protected1245/1246 data, historical Eye answer, puzzle decoder/key fit/gate, game/save/login, download/install/contact/post, other-process inspection/intervention, settings/power/event logs. Public committed Eye ciphertext measured only; synthetic keys are supplied encoder controls.'))
    clock('closeout_scientific_artifacts_sealed',independent_p_values=fields)
if __name__=='__main__':run()
