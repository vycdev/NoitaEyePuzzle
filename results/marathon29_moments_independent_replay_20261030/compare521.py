"""Post-seal historical-schema adapter; pre-pilot comparator checks canonical data."""
import datetime,json,hashlib,subprocess
from pathlib import Path
from fractions import Fraction as F
from consumer521 import compare,dumps
from run521 import ROOT,GEN,pin,clock
from precheck521 import witness
HIST=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon29_rising_onset_20261030')
COMMIT='a22f2f36f15fe36445ccab9efaa9875ddce7783a'
def main():
    clock('comparison_start');seal=json.loads((ROOT/'INDEPENDENT_SEAL.json').read_text());
    for p,v in seal['files'].items():assert pin(ROOT/p)==v
    names=['SOURCE_LAWS.json','PREDICTIONS.json','EXACT_PRIMARY_CERTIFICATE.json','GENERATED_MANIFEST.json','ARITHMETIC_AUDIT.json']
    for n in names:
        raw=(HIST/n).read_bytes(); git=subprocess.check_output(['git','show',f'{COMMIT}:results/marathon29_rising_onset_20261030/{n}'])
        assert raw==git,(n,'committed content mismatch')
    src=json.loads((HIST/names[0]).read_text()); pred=json.loads((HIST/names[1]).read_text()); cert=json.loads((HIST/names[2]).read_text());manifest=json.loads((HIST/names[3]).read_text());audit=json.loads((HIST/names[4]).read_text())
    bp=Path(cert['rational_bulk_pin']['path']); p=pin(bp)
    assert p=={k:cert['rational_bulk_pin'][k] for k in ('bytes','sha256')}
    assert any(x['path']==str(bp) and {k:x[k] for k in ('bytes','sha256')}==p for x in manifest['files'])
    own=json.loads((GEN/'snapshot.json').read_text());curves=json.loads((GEN/'curves.json').read_text());exact=json.loads((GEN/'exact.json').read_text());summary=json.loads((ROOT/'SUMMARY.json').read_text());exsum=json.loads((ROOT/'EXACT_SUMMARY.json').read_text())
    histbooks={b['book']:b for b in src['books']}
    for b in own['books']:
        h=histbooks[b['book']]
        compare({'book':b['book'],'language':b['language'],'alphabet':b['alphabet'],'counts':b['counts'],'histogram':b['histogram'],'raw':b['raw']},{'book':h['book'],'language':h['language'],'alphabet':h['alphabet'],'counts':h['counts'],'histogram':h['K_histogram'],'raw':{k:h['pin'][k] for k in ('bytes','sha256')}})
        assert sum(b['counts'])==h['total'] and sum(b['histogram'])==h['K_total']
    hcurves={f"{row['id']}:{b['book']}":b['lag'] for row in pred['rows'] for b in row['books']}
    compare(curves,hcurves); maxdiff=max(abs(x-y) for k,v in curves.items() for x,y in zip(v,hcurves[k]))
    he={f"{r['id']}:{r['book']}":r['lag'] for r in json.loads(bp.read_text())}
    compare(exact,he)
    for h in pred['rows']:
        o=summary[h['id']]; b=o['balanced']
        for k,hk in [('early','early'),('late','late'),('ratio','ratio')]:assert abs(b[k]-h[hk])<1e-11
        assert abs(o['S2']-h['expected_S2_isolated'])<1e-11 and abs(o['tail']-h['tail33_64'])<1e-11
        for lang in ('en','fi'):
            for k in ('early','late'): assert abs(o[lang][k]-h['languages'][lang][k])<1e-11
        assert (b['status']=='PASS')==h['qualifies'] and h['valid_no_doubles']
    for h in cert['rows']:
        e=exsum[h['id']]['balanced']; early=F(e['early']);late=F(e['late'])
        assert (early<=F(1,20))==h['early_pass_exact']
        assert (late*2>=early*3)==h['ratio_pass_exact']
        assert (e['status']=='PASS')==h['qualifies_exact']
    a=audit['mathematical_conveyor']; w=witness();assert a['lag']==w['occupancy'] and a['readers']==[0,4] and a['U0']==[1,2,3,4,5,6,7,0] and a['U1']==[2,3,4,1,5,6,7,0]
    result={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'producer_git_commit':COMMIT,'authenticated_files':{n:pin(HIST/n) for n in names},'rational_bulk':p,'book_identities_and_K_pi':9,'float_curves':len(hcurves),'float_lag_values':sum(map(len,hcurves.values())),'max_abs_float_difference':maxdiff,'exact_lag_fractions':sum(map(len,he.values())),'exact_fraction_mismatches':0,'summary_rows':len(pred['rows']),'exact_gate_rows':len(cert['rows']),'witness':'MATCH','mismatches':[]}
    (ROOT/'COMPARISON.json').write_text(dumps(result));clock('comparison_checkpoint',status='PASS')
if __name__=='__main__':main()
