"""Regenerate under a NEW ignored output path; never overwrite sealed results."""
from common import *
import common,kernel,measure,run
def main():
    target=Path(sys.argv[1]).resolve()
    assert target.is_relative_to(GEN.resolve()) and not target.exists()
    target.mkdir();(target/'generated').mkdir()
    for mod in [common,kernel,measure,run]:mod.OUT=target;mod.GEN=target/'generated'
    for name in ['PROTOCOL.json','PROTOCOL.sha256']:(target/name).write_bytes((OUT/name).read_bytes())
    run.fit_stage();run.seal_external();run.evaluate();run.drift()
    equal=[]
    for name in ['GROUP_SPLIT.json','generated/s0_packet_predictions.json','generated/external_predictions.json','EXTERNAL_VALIDATION.json','HELDOUT_VALIDATION.json','MECHANISM.json','DRIFT.json','DECISION.json']:
        assert (target/name).read_bytes()==(OUT/name).read_bytes(),name;equal.append(name)
    assert json.loads((target/'MODEL_FREEZE.json').read_text())['coefficients']==json.loads((OUT/'MODEL_FREEZE.json').read_text())['coefficients']
    for name in ['generated/s0_opportunities.jsonl','generated/external_opportunities.jsonl']:
        assert pin(target/name)['sha256']==pin(OUT/name)['sha256'];equal.append(name)
    (target/'REPRODUCTION.json').write_text(json.dumps(dict(status='PASS',byte_exact_files=equal,coefficients_exact=True),indent=2)+'\n')
    print('PASS: exact regenerated model coefficients, histories, forecasts and verdict',flush=True)
if __name__=='__main__':main()
