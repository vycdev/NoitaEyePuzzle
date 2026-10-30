"""Independent TSV writer from a fresh frozen reconstruction, not delivery TSVs."""
import argparse
import csv
import json
import time

from common import ROOT, GENERATED, blob, dump, empty, load, manifest, utc, verify_sources


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('reconstruction_tag')
    parser.add_argument('new_table_tag')
    args = parser.parse_args()
    verify_sources()
    started = time.monotonic()
    source = GENERATED/args.reconstruction_tag/'main'
    assert manifest(source) == load(ROOT/'MAIN.json')['products']
    dest = empty(args.new_table_tag)
    dump(dest/'clock_before.json', dict(utc=utc()))
    records = [json.loads(s) for s in (source/'cells.jsonl').read_text().splitlines()]
    expected = load(ROOT/'PRODUCT_PINS.json')['delivery_copies']
    columns = ('trial language horizon body successes trials d_exact q_lower_exact_rational '
               'q_upper_exact_rational c_lower c_upper count_status c_exact distinct_positive_witnesses seed').split()
    results = {}
    for lang in ['en', 'fi']:
        for horizon in [0, 256, 2048]:
            name = 'CELLS_%s_%d.tsv' % (lang, horizon)
            with (dest/name).open('w', newline='') as output:
                writer = csv.writer(output, delimiter='\t', lineterminator='\n')
                writer.writerow(columns)
                for row in records:
                    if (row['language'], row['horizon']) != (lang, horizon):
                        continue
                    obs, bound, exact = row['observation'], row['bounds'], row['exact']
                    values = [row['trial'], lang, horizon, row['body'], obs['successes'], obs['trials'], row['d'],
                              bound['q_interval'][0], bound['q_interval'][1], bound['c_interval'][0], bound['c_interval'][1],
                              exact['status'], exact['c'], obs['distinct_positive_witnesses'], obs['seed']]
                    writer.writerow([str(x) for x in values])
            results[name] = blob(dest/name)
            assert results[name] == expected[name], name
    result = dict(tables=6, body_state_rows=len(records), differences=0, products=results,
                  empty_destination=args.new_table_tag, from_reconstruction=args.reconstruction_tag,
                  seconds=time.monotonic()-started, checkpoint_utc=utc(),
                  method='separate csv.writer implementation; frozen rebuilt cells, no original TSV read')
    dump(dest/'TABLE_REBUILD.json', result)
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
