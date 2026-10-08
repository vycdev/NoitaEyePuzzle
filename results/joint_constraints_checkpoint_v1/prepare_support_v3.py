"""Preserve the support-only trial and prepare a different, smoother objective."""
from pathlib import Path

p = Path('results/insertion_support_search_v3')
p.mkdir()
s = Path('results/insertion_support_search_v2/search.cpp').read_text()
s = s.replace('argc != 4', 'argc != 5').replace('int n, k, events;',
    'int n, k, events;\n    const int inventory = std::stoi(argv[4]);\n    if (inventory < 1 || inventory >= 83) return 8;')
s = s.replace('int global_best = 84;', '''int global_best = 84;
    double best_cost = 1e9;
    auto cost = [inventory](const std::array<int, 83>& counts, int support) {
        auto ordered = counts;
        std::nth_element(ordered.begin(), ordered.begin() + inventory, ordered.end(), std::greater<int>());
        return std::accumulate(ordered.begin() + inventory, ordered.end(), 0) + support * 0.01;
    };''')
s = s.replace('int local_best = support;\n        if (support < global_best) {global_best = support; best_bits = bits;}',
    'double score = cost(counts, support);\n        int local_best = support;\n        if (score < best_cost) {best_cost = score; global_best = support; best_bits = bits;}')
s = s.replace('const double temperature = 2.0 * std::pow(0.025,',
              'const double temperature = 6.0 * std::pow(1.0 / 120.0,')
s = s.replace('bool accept = proposal <= support || uniform(rng) < std::exp(double(support - proposal) / temperature);',
    'double proposed_score = cost(next_counts, proposal);\n            bool accept = proposed_score <= score || uniform(rng) < std::exp((score - proposed_score) / temperature);')
s = s.replace('bits[a] = 0; bits[b] = 1;', 'bits[a] = 0; bits[b] = 1; score = proposed_score;')
s = s.replace('if (support < global_best) {global_best = support; best_bits = bits;}',
              'if (score < best_cost) {best_cost = score; global_best = support; best_bits = bits;}')
with (p / 'search.cpp').open('x', encoding='utf-8', newline='\n') as f:
    f.write(s)
d = Path('results/insertion_support_search_v2/run.py').read_text()
d = d.replace("'temperature': '2 * 0.025^(step/99999)'", "'temperature': '6 * (1/120)^(step/99999)', 'inventories': [20,26,30,20,26,30]")
d = d.replace('minimize number of distinct repeated-event ranks;', 'minimize events outside the most frequent m ranks plus 0.01 times distinct ranks;')
d = d.replace('str(output_file)], capture_output', 'str(output_file), str([20,26,30,20,26,30][run])], capture_output')
d = d.replace("'best_support': len(set(ranks)), 'input_sha256'",
    "'best_support': len(set(ranks)), 'declared_inventory': [20,26,30,20,26,30][run], 'events_outside_top_inventory': len(ranks)-sum(sorted([ranks.count(r) for r in set(ranks)],reverse=True)[:[20,26,30,20,26,30][run]]), 'input_sha256'")
with (p / 'run.py').open('x', encoding='utf-8', newline='\n') as f:
    f.write(d)
