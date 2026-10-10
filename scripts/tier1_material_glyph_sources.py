"""A09 bounded source preflight; no invented five-symbol material codebook."""
import hashlib
import json
from pathlib import Path
import re
from tier1_game_codebooks import DEFAULT_WAK, WAK_SHA, wak_index


def main():
    root = Path(__file__).resolve().parents[1]
    source = Path(DEFAULT_WAK); data = source.read_bytes()
    assert hashlib.sha256(data).hexdigest() == WAK_SHA
    index = wak_index(data)
    names = [f'data/scripts/biomes/orbrooms/orbroom_{n:02}.lua' for n in (2, 5, 7, 9, 10)]
    names.append('data/scripts/biomes/orbrooms/orbroom_shared.lua')
    receipts, links = [], []
    for name in names:
        offset, size = index[name]; raw = data[offset:offset+size]
        receipts.append({'path': name, 'size_bytes': size, 'sha256': hashlib.sha256(raw).hexdigest()})
        for line_number, line in enumerate(raw.decode('utf8').splitlines(), 1):
            match = re.search(r'spawn_material_checker\(\s*(.*?),\s*(.*?),\s*"([^"]+)",\s*"([^"]+)",\s*"([^"]+)"', line)
            if match and not line.lstrip().startswith('--'):
                links.append({'source': name, 'line': line_number, 'x_expression': match[1],
                              'y_expression': match[2], 'material': match[3],
                              'callback': match[4], 'message_asset': match[5]})
    pairs = sorted({(x['material'], x['message_asset']) for x in links})
    material_count = len({x[0] for x in pairs}); message_count = len({x[1] for x in pairs})
    assert material_count == message_count == 6 and len(links) == 10
    result = {'idea': 'A09', 'tier': 1, 'status': 'UNCLEAR',
              'hypothesis': 'Material-triggered orb glyph messages supply a source-defined Eye instruction alphabet.',
              'expected': 'An authored rule maps the five orientations to material/message pairs and supplies a sequence prediction.',
              'test': 'Inspect only six exact October Lua members already identified in LORE_CLUES.md; extract active material/message calls.',
              'numerical_line': 'Six materials/six message assets/ten call locations; no authored five-orientation assignment;0 Eye transforms and0 null trials.',
              'source_wak': {'path': str(source), 'size_bytes': len(data), 'sha256': WAK_SHA},
              'exact_members': receipts, 'material_message_pairs': pairs, 'active_calls': links,
              'null_trials': 0, 'Eye_transformations': 0,
              'reason_no_null': 'No fixed source rule supplies a statistic. Arbitrarily selecting/ordering five of six materials would manufacture the hypothesis rather than test an instruction.',
              'limits': 'No glyph alphabet transcription or Eye interpretation follows from these links. Six symbols need not rule out an encoding; this is an access/rule gap, not a family exclusion.',
              'next': 'Revisit only if a concrete independently sourced glyph/material-to-Eye rule is supplied; other cheap screens continue.',
              'inputs': [{'path': 'scripts/tier1_game_codebooks.py', 'sha256': hashlib.sha256((root/'scripts/tier1_game_codebooks.py').read_bytes()).hexdigest()},
                         {'path': 'notes/LORE_CLUES.md', 'sha256': hashlib.sha256((root/'notes/LORE_CLUES.md').read_bytes()).hexdigest()}],
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'regeneration': 'python scripts/tier1_material_glyph_sources.py',
              'game_or_lua_executed': False, 'outside_named_members_searched': False}
    output = root/'results/tier1_material_glyph_sources_20261010'; output.mkdir(parents=True, exist_ok=True)
    (output/'RESULT.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf8', newline='\n')
    print(json.dumps({'idea': 'A09', 'status': 'UNCLEAR', 'materials': material_count, 'messages': message_count, 'calls': len(links), 'null_trials': 0}))


if __name__ == '__main__':
    main()
