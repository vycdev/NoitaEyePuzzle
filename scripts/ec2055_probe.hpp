// Included in a generated copy of the reader. The deck-hole binder is unchanged.

namespace ec2055 {

template<int Cards, int Readers, int Bodies>
struct Failure {
    using Replay = dh2050::Replay<Cards, Readers, Bodies>;
    int depth = 0;
    int origin = -1;
    int site = -1;
    int neighbors[2] = {-1, -1};
    int recent[8] = {-1, -1, -1, -1, -1, -1, -1, -1};
    bool complete = false;
};

template<int Cards, int Readers, int Bodies>
Failure<Cards, Readers, Bodies> replay(
    const std::vector<typename dh2050::Replay<Cards, Readers, Bodies>::Cell>& cells,
    const dh2050::Slots<Cards>& at, const dh2050::Slots<Cards>& push, int space, bool prelude
) {
    using Replay = dh2050::Replay<Cards, Readers, Bodies>;
    auto wrap = dh2050::wrap<Cards>;
    dh2050::Move<Cards> move(push);
    std::array<dh2050::Motion<Cards>, Bodies> decks;
    std::array<bool, Bodies> ended{};
    typename Replay::Seen seen{};
    dh2050::Slots<Cards> first;
    first.fill(-1);
    seen[space] = true;
    int required = 1, reads = 0;
    const int forbidden = prelude ? -1 : push[wrap(space - 1)];
    Failure<Cards, Readers, Bodies> result;
    if (forbidden == space || !Replay::extendible(seen, space, forbidden)) return result;
    for (const auto& cell : cells) {
        if (!ended[cell.body]) {
            auto& deck = decks[cell.body];
            const int origin = at[cell.glyph];
            const int site = wrap(deck.position_of[origin] - cell.phase);
            const int left = wrap(site - 1), right = wrap(site + 1);
            const bool add = !seen[site];
            if (site != forbidden && add && required < Readers && !seen[left] && !seen[right]) {
                seen[site] = true;
                first[site] = origin;
                ++required;
            }
            if (site == forbidden || !seen[site] ||
                (add && !Replay::extendible(seen, space, forbidden))) {
                result.origin = origin;
                result.site = site;
                result.neighbors[0] = first[left];
                result.neighbors[1] = first[right];
                return result;
            }
            if (site == space) {
                if (first[space] < 0) first[space] = origin;
                if (prelude) ended[cell.body] = true;
                else move.apply(deck, wrap(cell.phase + 1));
            }
            result.recent[reads++ % 8] = origin;
        }
        ++result.depth;
    }
    result.complete = true;
    return result;
}

#ifndef EC2055_TOY
struct Branch {
    int space, size, coverage;
    Deck push;
};

void rank(const Packet& packet, const Key& initial,
          const std::array<Winner, MaxWidth + 1>& by_size, double cpu_end, double awake_end) {
    using Miss = Failure<N, Letters, Lines>;
    const auto cells = Miss::Replay::chronological(packet.glyphs.data(), packet.bounds.data());
    const auto at = inverse(initial.reset);
    std::array<std::vector<Branch>, 2> branches;
    for (int s = 0; s < N; ++s) branches[0].push_back({s, 0, 0, identity()});
    for (int size = MinWidth; size <= MaxWidth; ++size) {
        const auto& row = by_size[size];
        if (row.present)
            branches[1].push_back({row.key.readers[Space], size, row.score.covered, row.key.push});
    }

    std::array<double, N> totals{};
    bool capped = false;
    for (const auto& group : branches) {
        std::vector<std::pair<const Branch*, Miss>> failures;
        for (const auto& branch : group) {
            const auto miss = replay<N, Letters, Lines>(
                cells, at, branch.push, branch.space, branch.size == 0);
            std::cerr << "ec_branch " << branch.size << ' ' << branch.space << ' '
                      << branch.coverage << ' ' << miss.depth << ' ' << miss.complete << ' '
                      << miss.origin << ' ' << miss.site;
            for (int p : miss.neighbors) std::cerr << ' ' << p;
            for (int p : miss.recent) std::cerr << ' ' << p;
            for (int p : branch.push) std::cerr << ' ' << p;
            std::cerr << '\n';
            if (miss.origin >= 0) failures.emplace_back(&branch, miss);
        }
        std::stable_sort(failures.begin(), failures.end(), [](const auto& a, const auto& b) {
            if (a.second.depth != b.second.depth) return a.second.depth > b.second.depth;
            return a.first->coverage > b.first->coverage;
        });
        if (failures.size() > 8) failures.resize(8);
        std::array<double, N> direct{}, rescue{};
        for (const auto& [branch, miss] : failures) {
            Deck votes{};
            for (int p : miss.recent)
                if (p >= 0) votes[p] = 1;
            for (int p : miss.neighbors)
                if (p >= 0) votes[p] += 2;
            votes[miss.origin] += 4;
            const double mass = double(miss.depth + 1) * (miss.depth + 1);
            for (int p = 0; p < N; ++p) direct[p] += mass * votes[p];

            Deck endpoints{};
            int best = miss.depth + 1, ties = 0;
            auto altered = at;
            for (int p = 0; p < N - 1 && !capped; ++p) {
                if (seconds(CLOCK_PROCESS_CPUTIME_ID) >= cpu_end ||
                    seconds(CLOCK_UPTIME_RAW) >= awake_end) {
                    capped = true;
                    break;
                }
                for (int q = p + 1; q < N; ++q) {
                    const int a = initial.reset[p], b = initial.reset[q];
                    std::swap(altered[a], altered[b]);
                    const int depth = replay<N, Letters, Lines>(
                        cells, altered, branch->push, branch->space, branch->size == 0).depth;
                    std::swap(altered[a], altered[b]);
                    if (depth < best || depth < miss.depth + 2) continue;
                    if (depth > best) {
                        best = depth;
                        endpoints.fill(0);
                        ties = 0;
                    }
                    ++ties;
                    ++endpoints[p];
                    ++endpoints[q];
                }
            }
            std::cerr << "ec_rescue " << branch->size << ' ' << branch->space << ' '
                      << miss.depth << ' ' << best << ' ' << ties << ' ' << capped << '\n';
            if (capped || !ties) continue;
            for (int p = 0; p < N; ++p)
                rescue[p] += mass * double(endpoints[p]) / (2 * ties);
        }
        // Give each nonempty evidence vector equal weight after normalization.
        for (const auto& scores : {direct, rescue}) {
            const double sum = std::accumulate(scores.begin(), scores.end(), 0.0);
            if (sum == 0) continue;
            for (int p = 0; p < N; ++p) totals[p] += scores[p] / sum;
        }
    }
    Deck order = identity();
    std::stable_sort(order.begin(), order.end(), [&](int p, int q) { return totals[p] > totals[q]; });
    std::cerr << "ec_suspects " << capped << ' ' << std::setprecision(12) << seconds(CLOCK_PROCESS_CPUTIME_ID);
    for (int p : order) std::cerr << ' ' << p;
    std::cerr << '\n';
    for (int p = 0; p < N; ++p)
        std::cerr << "ec_score " << p << ' ' << totals[p] << '\n';
}

#endif


}  // namespace ec2055
