// Practice-only entry point for occurrence-site pins, using step 1814's unchanged search.
#include "et1814_track.cpp"

extern "C" int ts_pinned(const void* input, int k, int count, const int* lengths,
                         const int* glyphs, const int* fixed, double seconds, double awake_deadline,
                         uint64_t* stats, int* sequence, int* resets, const int* given_bank) {
    try {
        const Deadline end{now(CLOCK_THREAD_CPUTIME_ID) + seconds, awake_deadline};
        const auto& rule = *static_cast<const Rule*>(input);
        if (k < 1 || k > (rule.adjacent ? rule.n : rule.n / 2) || count < 1 || count > 16)
            return -1;
        Bodies bodies;
        for (int b = 0; b < count; ++b) {
            const int length = lengths[b];
            if (length < 1 || length > 1027) return -1;
            bodies.emplace_back(glyphs, glyphs + length);
            glyphs += length;
            for (int g : bodies.back())
                if (g < 0 || g >= rule.n) return -1;
        }
        Search search(rule, bodies, k, true, end);
        stats[2] = search.nodes.size() - search.scopes;
        Mask bank = 0, blocked = 0;
        if (given_bank) {
            search.rotation_free = false;
            for (int i = 0; i < k; ++i) {
                const int r = given_bank[i];
                if (r < 0 || r >= rule.n || ((bank | blocked) & bit(r))) return -1;
                bank |= bit(r);
                blocked |= rule.neighbors[r];
            }
        }
        for (const auto& path : search.paths) {
            for (int id : path) {
                const int r = *fixed++;
                if (r == missing) continue;
                if (r < 0 || r >= rule.n) return -1;
                search.rotation_free = false;
                search.domains[id] &= bit(r);
                if (!search.domains[id]) return infeasible;
            }
        }
        const Verdict verdict = search.visit(search.roots, bank, blocked);
        stats[0] = search.visited;
        stats[1] = search.farthest;
        if (end.reached()) return capped;
        if (verdict == feasible) search.export_key(sequence, resets);
        return verdict;
    } catch (...) {
        return -1;
    }
}
