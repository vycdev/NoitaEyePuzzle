print('ENTRY850_WORKER', flush=True)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import argparse
import resource
from schema850 import entry, Meter, read, write, lines, ROOT
entry()


def build(models, algorithm, mutation, meter, capped=False):
    if algorithm == 'A':
        import algorithm_a850 as impl
    else:
        import algorithm_b850 as impl
    items = []; traces = []; decisions = []
    for m in models:
        if capped:
            # Actual zero-edge budget: no decision algorithm is launched.
            certificate = dict(verdict='INCOMPLETE', witness=None, pairs=[], edges=[], parents=[], unreachable=[])
        else:
            certificate = impl.decide(m, meter)
        items.append(dict(table=m, certificate=certificate))
        decisions.append(dict(model=m['id'], verdict=certificate['verdict'], witness=certificate['witness']))
        words = [list(w) for w in m['words']]
        if certificate['witness'] is not None and certificate['witness'] not in words:
            words.append(certificate['witness'])
        for word in sorted(words, key=lambda w: (len(w), w)):
            traces.append(impl.trace(m, word, meter, mutation))
            meter.add('rows', 2)  # physical observer and per-trace decision
    # Count a separate complete summary traversal, including graph edges.
    summary = dict(models=len(models), traces=len(traces), yes=0, no=0, incomplete=0,
                   edges=0, empty=0)
    for item in items:
        meter.add('rows'); meter.add('visits', len(item['certificate']['edges']))
        summary[item['certificate']['verdict'].lower()] += 1
        summary['edges'] += len(item['certificate']['edges'])
    for row in traces:
        meter.add('rows'); summary['empty'] += not row['word']
    return dict(schema='finite-source-reciprocity850-v1', complete=not capped,
                models=items, traces=traces, summary=summary), decisions


def emit(args, meter):
    models = read(args.tables, meter)
    target = Path(args.output)
    if target.exists():
        raise RuntimeError('output storage must be absent')
    target.mkdir()
    report, decisions = build(models, args.algorithm, args.mutation, meter)
    lines(target/'semantic.jsonl', models, meter)
    lines(target/'certificates.jsonl', [dict(model=i['table']['id'], **i['certificate']) for i in report['models']], meter)
    lines(target/'physical.jsonl', report['traces'], meter)
    lines(target/'decisions.jsonl', decisions, meter)
    write(target/'report.json', report, meter)
    meter.add('visits', 2*sum(len(i['certificate']['edges']) for i in report['models']))
    meter.add('rows', len(report['traces'])+2*len(report['models']))
    write(target/'producer_meter.json', meter.n, Meter())


def consume_file(args, meter):
    from consumer850 import parse_entire, consume
    models = read(args.tables, meter)
    target = Path(args.output)
    report = parse_entire((target/'report.json').read_bytes(), meter)
    result = consume(report, models, meter)
    write(target/'consumer.json', result, meter)
    write(target/'consumer_meter.json', meter.n, Meter())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['emit', 'consume'])
    parser.add_argument('--algorithm', choices=['A', 'B'], default='A')
    parser.add_argument('--mutation', choices=['none', 'second', 'inverse'], default='none')
    parser.add_argument('--tables', default=str(ROOT/'TABLES.json'))
    parser.add_argument('--output', required=True)
    args = parser.parse_args(); meter = Meter()
    if args.mode == 'emit':
        emit(args, meter)
    else:
        consume_file(args, meter)
