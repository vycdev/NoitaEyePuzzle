#include "sc1823_sound_root.inc"

// Carry possible sites forward without choosing a hidden letter or key. A
// union discards correlations, so only a contradiction serves as evidence.
template<class Mask>
bool suffix_possible(Solver<Mask>& solver, int state, const int* glyphs, int count) {
    vector<Mask> current(solver.n), next(solver.n);
    for (int g = 0; g < solver.n; ++g) current[g] = solver.d[solver.ix(solver.a + state, g, true)];
    for (int i = 0; i < count; ++i) {
        solver.check_clock();
        const int glyph = glyphs[i];
        bool emitted = false;
        fill(next.begin(), next.end(), 0);
        for (int x = 0; x < solver.a; ++x) {
            const Mask site = Mask(1) << solver.readers[x];
            if (!(current[glyph] & site)) continue;
            emitted = true;
            if (i + 1 == count) return true;
            const Mask* pull = &solver.d[solver.ix(x, 0)];
            const Mask* push = &solver.d[solver.ix(x, 0, true)];
            for (int g = 0; g < solver.n; ++g) {
                if (next[g] == solver.full) continue;
                const Mask before = g == glyph ? site : (current[g] & ~site);
                next[g] |= solver.reached(push, pull, before, solver.full & ~next[g]);
            }
        }
        if (!emitted || find(next.begin(), next.end(), Mask(0)) != next.end()) return false;
        // Dense masks stay vacuous if every site is still possible.
        if (all_of(next.begin(), next.end(), [&](Mask mask) { return mask == solver.full; })) return true;
        current.swap(next);
    }
    return true;
}

// Reuse the frozen propagation rules and return only a bounded proof verdict.
template<class Mask>
int prove_prefix(const char* wire, const int* tails, int size) {
    Solver<Mask> solver;
    solver.start = solver.awake();
    solver.root_only = true;
    istringstream input(wire);
    try {
        solver.read(input);
        if (solver.rootdone) return 1;

        Mask reader_sites = 0;
        for (int site : solver.readers) reader_sites |= Mask(1) << site;
        for (int i = 0; i < size; i += 2 + tails[i + 1]) {
            const int state = tails[i];
            const int glyph = tails[i + 2];
            if (!solver.reduce(solver.ix(solver.a + state, glyph, true), reader_sites)) return 1;
        }
        solver.check_clock();
        if (!solver.propagate()) return 1;
        for (int i = 0; i < size; i += 2 + tails[i + 1]) {
            if (!suffix_possible(solver, tails[i], tails + i + 2, tails[i + 1])) return 1;
        }
        return 0;
    } catch (const Stop&) {
        return 2;
    } catch (const exception& error) {
        cerr << error.what() << '\n';
        return -1;
    }
}

extern "C" int sc1823_prove(int cards, const char* wire, const int* tails, int size) {
    if (cards < 32) return prove_prefix<uint32_t>(wire, tails, size);
    return prove_prefix<WideMask>(wire, tails, size);
}
