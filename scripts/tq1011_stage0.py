"""Hash pins and historical replay; never reads published Eye values."""
import sys
sys.dont_write_bytecode = True
import shutil
from tq1011_common import *
from tq1011_packet import parse_input,witnesses
from tq1011_search import call

OLD = ROOT/'results/joint_bound_1008_20261104'

def main():
    clock('stage0_before')
    pins = []
    for item in read(OLD/'PINS1008.json')['pins']:
        p = Path(item['path'])
        assert sha(p) == item['sha256'],str(p)
        pins.append(item)
    build = read(OLD/'BUILD1008.json')
    extras = [ROOT/'scripts/jb1008_engine.cpp', OLD/'generated/engine',
              OLD/'LEADING_EQUIVALENCE1008.md', ROOT/'scripts/jb1008_leading_equivalence.py',
              OLD/'LEADING_EQUIVALENCE_CONTROLS1008.json',ROOT/'scripts/jb1008_nulls.py',
              ROOT/'scripts/jb1008_search.py',ROOT/'scripts/jb1008_models.py']
    assert sha(extras[0]) == build['engine_sha256']
    assert sha(extras[1]) == build['binary_sha256']
    for p in extras:
        pins.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
    shutil.copy2(OLD/'generated/engine',G/'engine')
    shutil.copy2(OLD/'generated/null1008.dylib',G/'null1011.dylib')
    for A in [27,30]:
        source = OLD/f'generated/tables/{A}_M61_A4.actions'
        spec = next(t for t in build['tables'] if t['A'] == A)
        assert sha(source) == spec['sha256']
        shutil.copy2(source,G/'tables'/source.name)
        pins.append(dict(path=str(source),sha256=sha(source),bytes=source.stat().st_size))
    write(R/'PINS1011.json',dict(pins=pins,eye_values_read=False,menus=read(OLD/'PINS1008.json')['menus']))
    write(R/'BUILD1011.json',dict(unchanged1008=True,engine_sha256=build['engine_sha256'],
          binary_sha256=sha(G/'engine'),tables=build['tables'],null_binary_sha256=sha(G/'null1011.dylib')))
    name = 'LAD_A27_L188_e1_p0'
    ip = OLD/'generated/inputs'/(name+'.in')
    d = parse_input(ip)
    s, hs = call('S0_REPLAY_'+name,d['A'],d['ct'],d['crib'],e=d['e'],
                 orth=bool(d['orth']),cap=d['cap'],fixed=d['fixed'],domains=d['domains'],
                 mode=d['mode'],limit=d['limit'],fault=d['fault'])
    oldhs = witnesses(OLD/'generated/outputs'/(name+'.jsonl'))
    assert oldhs == sorted(hs,key=lambda h:(h['w'],h['q']))
    write(R/'REPLAY1011.json',dict(historical_call=name,call=s['name'],
          exact_complete_witness_set_match=True,selected_equivalent_alternative_preserved=True,
          historical_input_sha256=sha(ip),historical_output_sha256=sha(OLD/'generated/outputs'/(name+'.jsonl')),
          summary=s,grade_credit=False,clock_counters_not_compared=True))
    clock('stage0_checkpoint',pins=len(pins),replay_keys=len(hs))

if __name__ == '__main__':main()
