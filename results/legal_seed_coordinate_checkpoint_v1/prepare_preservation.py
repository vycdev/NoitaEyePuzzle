"""Create the checkpoint archiver from the preceding reviewed implementation."""
from pathlib import Path
import json

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FOLDERS = [
    'results/coordinate_largeblock_design_v1',
    'results/coordinate_largeblock_review_v1',
    'results/eye_primary_update_v1',
    'results/insertion_count_formulation_review_v1',
    'results/recency_legal_seed_design_v1',
    'results/recency_legal_seed_review_v1',
    'results/recency_legal_seed_trial_review_v1',
    'results/recency_merge_repair_review_v1',
    'results/recency_run_language_diagnostic_v1',
    'results/legal_seed_coordinate_checkpoint_v1',
]
FILES = ['README.md', 'data/research-map.json', 'research-map.html',
         'web/research-map.css', 'web/research-map.js', 'web/research-map.template.html',
         'tests/test_research_map.cjs', 'scripts/build_research_map.py']
source = (ROOT / 'results/union_context_checkpoint_v1/preserve.py').read_text(encoding='utf-8')
source = '\n'.join('FOLDERS = ' + repr(FOLDERS) if line.startswith('FOLDERS = ') else
                   'FILES = ' + repr(FILES) if line.startswith('FILES = ') else line
                   for line in source.splitlines()) + '\n'
with (OUT / 'preserve.py').open('x', encoding='utf-8', newline='\n') as stream:
    stream.write(source)
print(json.dumps({'status': 'READY', 'folders': len(FOLDERS), 'archive_created': False}))
