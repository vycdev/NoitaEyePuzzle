// Single-row oracle for supplied names and every other planted move.
#pragma once

struct FloorBody {
    vector<int> deck;
    vector<int> text;
    vector<int> cipher;
};

struct OracleRow {
    Solver& s;
    vector<vector<int>> pull;
    vector<int> names;
    explicit OracleRow(Solver& solver) : s(solver), pull(s.a, vector<int>(s.n)), names(s.n) {
        for (int x = 0; x < s.a; ++x)
            for (int r = 0; r < s.n; ++r) pull[x][r] = s.truthvals[s.ix(x, r)];
        for (int r = 0; r < s.n; ++r) names[r] = s.truthvals[s.ix(s.a, r)];
    }

    vector<FloorBody> prepare(int target, vector<int>& forced) const {
        vector<FloorBody> bodies;
        for (size_t b = 0; b < s.knowntext.size(); ++b) {
            const auto& text = s.knowntext[b];
            size_t known = find(text.begin(), text.end(), -1) - text.begin();
            if (any_of(text.begin() + known, text.end(), [](int x) { return x >= 0; })) {
                throw runtime_error("expected a known prefix");
            }
            size_t first = 0;
            vector<int> deck = names, next(s.n);
            for (; first < known && text[first] != target; ++first) {
                for (int r = 0; r < s.n; ++r) next[r] = deck[pull[text[first]][r]];
                deck.swap(next);
            }
            if (first + 1 >= known) continue;
            const auto& cipher = s.fullcipher[b];
            bodies.push_back({deck, {text.begin() + first, text.begin() + known},
                              {cipher.begin() + first, cipher.begin() + known}});
            // Before the first target move, the deck is fixed. Until its
            // next occurrence, each read directly fixes one source slot.
            vector<int> pos(s.n), origin(s.n);
            for (int r = 0; r < s.n; ++r) pos[deck[r]] = r;
            iota(origin.begin(), origin.end(), 0);
            for (size_t t = first + 1; t < known; ++t) {
                int x = text[t], r = origin[s.readers[x]], source = pos[cipher[t]];
                if (forced[r] != -1 && forced[r] != source) throw runtime_error("inconsistent oracle");
                forced[r] = source;
                if (x == target) break;
                for (int j = 0; j < s.n; ++j) next[j] = origin[pull[x][j]];
                origin.swap(next);
            }
        }
        return bodies;
    }

    bool replay(const vector<FloorBody>& bodies, int letter, const int* row) const {
        array<int, 43> first{}, second{};
        for (const auto& b : bodies) {
            copy(b.deck.begin(), b.deck.end(), first.begin());
            int* deck = first.data();
            int* next = second.data();
            for (size_t t = 0; t < b.text.size(); ++t) {
                int x = b.text[t];
                if (deck[s.readers[x]] != b.cipher[t]) return false;
                if (t + 1 == b.text.size()) break;
                const int* move = x == letter ? row : pull[x].data();
                for (int r = 0; r < s.n; ++r) next[r] = deck[move[r]];
                swap(deck, next);
            }
        }
        return true;
    }

    int count(int letter) const {
        vector<int> forced(s.n, -1);
        auto bodies = prepare(letter, forced);
        vector<pair<int, int>> checks;
        for (int r = 0; r < s.n; ++r)
            if (forced[r] >= 0) checks.emplace_back(r, forced[r]);
        // Try slots forced away from the progressive baseline first.
        stable_partition(checks.begin(), checks.end(), [&](auto check) {
            return check.second != (check.first + 1) % s.n;
        });
        int count = 0;
        bool planted = false;
        array<int, 43> row{};
        for (const auto& candidate : s.catalogue[letter]) {
            if (!all_of(checks.begin(), checks.end(), [&](auto check) {
                return (candidate[check.first] + 1) % s.n == check.second;
            })) continue;
            for (int r = 0; r < s.n; ++r) row[r] = (candidate[r] + 1) % s.n;
            if (!replay(bodies, letter, row.data())) continue;
            ++count;
            planted |= equal(pull[letter].begin(), pull[letter].end(), row.begin());
        }
        if (!planted) throw runtime_error("planted row lost in single-row oracle");
        return count;
    }
};
