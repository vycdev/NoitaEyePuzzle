print('ENTRY820_DELIVERY_COUNTS', flush=True)
import faulthandler
import signal
faulthandler.enable()
signal.alarm(0)
import os
import sys
from pathlib import Path
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'))
import json
import math
import resource
from common820 import dump

s = json.loads((D/'SCIENCE_FINAL.json').read_text())['summary']
pf_cases = s['PF_cases']
per_catalogue_cases = pf_cases+s['TC_pairs']+s['TC_packets']+s['TC_binary_words']
pf_frames = 4*pf_cases
counts = {
    'meaning': 'administrative accounting of frozen recipes, not extra finite science',
    'unique_paired_cases_per_full_catalogue': per_catalogue_cases,
    'PF_paired_bodies': pf_cases,
    'PF_frames_per_arm': pf_frames,
    'PF_wire_labels_per_arm': sum(row['cases']*4*row['n'] for row in s['PF']),
    'JP_unbalanced_forks': sum(row['JP_unbalanced_fork_cases'] for row in s['PF']),
    'JP_unbalanced_all_frames': sum(sum(v for k, v in row['JP_distinct_hist'].items() if int(k) != row['n']) for row in s['PF']),
    'PF_k_by_N': {str(n): ((n-1)*math.factorial(n-1)).bit_length()-1 for n in (4,5,7,83)},
    'TC_pair_rows': s['TC_pairs'],
    'TC_state_comparisons_both_arms': 2*sum(row['pair_rows']*row['n'] for row in s['TC']),
    'TC_packets_paired': s['TC_packets'],
    'TC_binary_bodies_both_arms': 2*s['TC_binary_words'],
    'full_physical_object_constructions': 9,
    'full_construction_paired_evaluations_including_replays': 9*per_catalogue_cases,
    'fixture_physical_object_constructions': 3,
    'fixture_paired_cases_per_construction': 6+72+12+126,
    'fixture_construction_paired_evaluations': 3*(6+72+12+126),
    'total_paired_physical_construction_evaluations': 9*per_catalogue_cases+3*(6+72+12+126),
    'preferred_100000_aim_met_including_all_reconstruction': False,
    'preferred_aim_scope': 'The aim is not a hard cap. Frozen exact-domain pilot, independent oracles and reconstruction repeat the same finite domain; no expansion occurred.',
    'primary_sampling_failure_missing_cap_count': 0,
    'self_cpu_s': 0,
}
r = resource.getrusage(resource.RUSAGE_SELF)
counts['self_cpu_s'] = r.ru_utime+r.ru_stime
dump(D/'COVERAGE_COUNTS.json', counts)
print(json.dumps(counts, sort_keys=True), flush=True)
