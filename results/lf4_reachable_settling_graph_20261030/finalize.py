"""One verified graph -> summary/report/reload path, used by barrier and main."""
import json
from pathlib import Path
import graph_verify


def finish(directory, spec, prefixes=None):
    directory = Path(directory)
    replay = graph_verify.reload_validate(directory, spec, prefixes)
    summary = replay['summary']
    if summary['uniform_C_entrance']:
        conclusion = f"C is closed and every path enters within {summary['maximum_ticks_to_C']} ticks."
    elif summary['realized_tail_refuted']:
        conclusion = 'A reachable true physical loop repeats incompatible arrows; some infinite word never settles.'
    else:
        conclusion = 'A reachable loop avoids C; all cyclic non-C SCC edge sets have fixed bijections, proving word-dependent eventual realized-map settling.'
    report = {'summary': summary, 'conclusion': conclusion}
    text = json.dumps(report, sort_keys=True, indent=2) + '\n'
    (directory / 'report.json').write_text(text)
    loaded = json.loads((directory / 'report.json').read_text())
    if loaded != report or loaded['summary'] != graph_verify.reload_validate(directory, spec, prefixes)['summary']:
        raise ValueError('render/report reload mismatch')
    return replay
