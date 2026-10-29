"""Recompute saved synthetic results in an ignored directory; never overwrite seals."""
import os
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import sys
sys.dont_write_bytecode=True
import common as c
def main():
    original=c.OUT
    target=(c.ROOT/sys.argv[1]).resolve() if len(sys.argv)>1 else c.GEN/'reproduction'
    assert target.is_relative_to(original/'generated') and not target.exists()
    target.mkdir(parents=True)
    for name in ['PROTOCOL.json','PROTOCOL.sha256','law.py']:
        (target/name).write_bytes((original/name).read_bytes())
    c.OUT=target;c.GEN=target/'generated';c.START=c.dt.datetime.now(c.dt.timezone.utc)
    import attribution,law,summarize
    attribution.all_packets()
    law.freeze();law.seal_predictions();summarize.decomposition();summarize.evaluation()
    checks={}
    for name in ['attributions.jsonl','forecasts.jsonl']:
        a=c.pin(original/'generated'/name);b=c.pin(target/'generated'/name)
        assert a['bytes']==b['bytes'] and a['sha256']==b['sha256']
        checks[name]=dict(bytes=a['bytes'],sha256=a['sha256'],exact=True)
    for name in ['STAGE2_DECOMPOSITION.json','STAGE3_VALIDATION.json']:
        assert c.json.loads((original/name).read_text())==c.json.loads((target/name).read_text())
        checks[name]=dict(structured_exact=True)
    (original/'REPRODUCTION.json').write_text(c.json.dumps(dict(status='PASS',directory=str(target.relative_to(c.ROOT)),
        checks=checks,scope='Deterministic rerun of the same saved synthetic inputs; no new plants, outcomes, freeze amendment or scientific credit.'),indent=2)+'\n')
    print(c.json.dumps(dict(reproduction='PASS',checks=checks)),flush=True)
if __name__=='__main__':main()
