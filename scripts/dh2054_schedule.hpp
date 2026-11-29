// Included in Search. Each move size keeps an independent slot in each round.
int prefix_rank(const Key& key) {
    const int space = key.readers[Space];
    const auto& prefix = screen.check(key, forces[space], holes.preference[space], holes);
    const int size = width(key.push);
    if (prefix.refuted) return -1;
    best_prefix[size] = std::max(best_prefix[size], prefix.rank);
    return prefix.rank;
}

bool screened_move(Key& key, int size, bool flexible) {
    const int space = key.readers[Space];
    Key best = key;
    int rank = -1;
    for (int attempt = 0; attempt < 3; ++attempt) {
        Key candidate = key;
        move_row(candidate, flexible);
        const int moves = width(candidate.push);
        if (!allowed(moves) || (!flexible && moves != size) || candidate.push[mod(space - 1)] == space)
            continue;
        const int quality = prefix_rank(candidate);
        if (quality > rank) {
            best = candidate;
            rank = quality;
        }
        if (rank > Cells) break;
    }
    if (rank < 0) return false;
    key = best;
    return true;
}

void run_holes(const Key& initial) {
    small_moves(initial);
    std::array<int, MaxWidth - MinWidth + 1> sizes{};
    std::iota(sizes.begin(), sizes.end(), MinWidth);
    double slice = .25;
    for (int round = 0; !spaces.empty() && !exact.present && time_left(budget); ++round) {
        std::stable_sort(sizes.begin(), sizes.end(), [&](int a, int b) {
            if (best_prefix[a] != best_prefix[b]) return best_prefix[a] > best_prefix[b];
            const auto& left = by_size[a];
            return left.present && better_coverage(left.score, by_size[b]);
        });
        for (int size : sizes) {
            for (size_t i = 0; i < spaces.size(); ++i) {
                if (exact.present || !time_left(budget)) break;
                const int s = spaces[(i + static_cast<size_t>(round)) % spaces.size()];
                model = (round + size + s) % 2;
                const auto& seen = by_space[s][size];
                const bool warm = round % 3 != 2 && seen.present;
                const Key current = warm ? seen.key : fresh(initial, s, size);
                if (current.advance == 0) {
                    tick();
                    continue;
                }
                epoch(current, size, slice / spaces.size(), round % 3 == 1, round % 3 != 2, false);
            }
            if (exact.present || !time_left(budget)) break;
        }
        slice = std::min(32.0, 2 * slice);
    }
}
