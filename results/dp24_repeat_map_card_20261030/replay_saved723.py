"""Delivery CLI for the already-sealed independent consumer; no new study."""
from common723 import *
import reconstruct723 as V
import argparse
def run():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);args=p.parse_args();out=pathlib.Path(args.out).resolve();assert out.is_relative_to(G.resolve());out.mkdir(exist_ok=False)
    data=list(rows(G/'main/rows.jsonl'));allocation=load(D/'ALLOCATION.json');V.write(data,allocation,load(D/'PUBLISHED_H.json'),out/'report');V.compare_files(G/'main/report',out/'report')
    V.independent_bootstrap(data,allocation,out/'BOOTSTRAP.json',draws=2000,seed=723030001);assert (out/'BOOTSTRAP.json').read_bytes()==(G/'main/BOOTSTRAP.json').read_bytes()
    save(out/'REPLAY.json',dict(status='PASS',source_rows=pin(G/'main/rows.jsonl'),bootstrap=pin(out/'BOOTSTRAP.json'),canonical_JSON_Markdown=True,no_producer_measurement_or_report_imports=True))
if __name__=='__main__':run()
