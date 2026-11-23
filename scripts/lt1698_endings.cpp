// Enumerate legal L1249 row replacements around an already verified puzzle key.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_set>
#include <vector>

using Row = std::array<int, 37>;

struct Body {
    std::vector<int> cipher, crib, reference;
    std::vector<Row> positions;
    std::vector<int> first;
};

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    int n, alphabet, count;
    in >> n >> alphabet >> count;
    if (!in || n > 37 || n < 2 || alphabet > 27 || alphabet < 2 || count < 1) return 3;

    Row sites{}, lookup{}, reset{}, identity{};
    lookup.fill(-1);
    for (int x = 0; x < alphabet; ++x) {
        in >> sites[x];
        lookup[sites[x]] = x;
    }
    for (int i = 0; i < n; ++i) {
        int glyph;
        in >> glyph;
        reset[glyph] = i;
    }
    std::iota(identity.begin(), identity.end(), 0);
    std::vector<Row> moves(alphabet), push(alphabet);
    std::vector<int> fixed(alphabet);
    for (int x = 0; x < alphabet; ++x) {
        for (int i = 0; i < n; ++i) {
            in >> moves[x][i];
            push[x][(moves[x][i] + 1) % n] = i;
        }
        in >> fixed[x];
    }
    std::string baseline;
    std::vector<Body> bodies(count);
    for (auto& body : bodies) {
        int size;
        in >> size;
        body.cipher.resize(size);
        body.crib.resize(size);
        body.reference.resize(size);
        body.first.assign(alphabet, size);
        body.positions.assign(size, reset);
        for (int& g : body.cipher) in >> g;
        for (int& x : body.crib) in >> x;
        for (int& x : body.reference) in >> x;
        if (!in) return 4;
        Row pos = reset;
        for (int t = 0; t < size; ++t) {
            int x = body.reference[t];
            if (lookup[pos[body.cipher[t]]] != x || (body.crib[t] >= 0 && body.crib[t] != x))
                return 5;
            baseline.push_back(static_cast<char>('A' + x));
            body.first[x] = std::min(body.first[x], t);
            body.positions[t] = pos;
            for (int g = 0; g < n; ++g) pos[g] = push[x][pos[g]];
        }
    }

    std::unordered_set<std::string> seen{baseline};
    long long index = 0, legal = 1;
    std::string reading;
    reading.reserve(baseline.size());
    out << "0 -1 " << baseline << '\n';
    for (int x = 1; x < alphabet; ++x) {
        if (fixed[x]) continue;
        int predecessor = (sites[x] + n - 1) % n;
        auto consider = [&](std::initializer_list<int> targets, std::initializer_list<int> sources) {
            auto from = sources.begin();
            int image = predecessor;
            for (int t : targets) {
                if (*from++ == predecessor) image = t;
            }
            if (lookup[image] >= 0) return;
            ++index;
            Row row = identity;
            from = sources.begin();
            for (int t : targets) row[t] = *from++;
            if (std::equal(row.begin(), row.begin() + n, moves[x].begin())) return;
            Row replacement{};
            for (int t = 0; t < n; ++t) replacement[(row[t] + 1) % n] = t;
            reading.clear();
            for (const auto& body : bodies) {
                const int size = static_cast<int>(body.cipher.size());
                const int first = body.first[x];
                for (int t = 0; t < std::min(first + 1, size); ++t)
                    reading.push_back(static_cast<char>('A' + body.reference[t]));
                if (first + 1 >= size) continue;
                Row pos = body.positions[first];
                for (int g = 0; g < n; ++g) pos[g] = replacement[pos[g]];
                for (int t = first + 1; t < size; ++t) {
                    int letter = lookup[pos[body.cipher[t]]];
                    if (letter < 0 || (body.crib[t] >= 0 && body.crib[t] != letter)) return;
                    reading.push_back(static_cast<char>('A' + letter));
                    const Row& next = letter == x ? replacement : push[letter];
                    for (int g = 0; g < n; ++g) pos[g] = next[pos[g]];
                }
            }
            ++legal;
            if (seen.insert(reading).second) {
                out << index << ' ' << x << ' ' << reading;
                for (int t = 0; t < n; ++t) out << ' ' << row[t];
                out << '\n';
            }
        };
        consider({}, {});
        for (int i = 0; i < n; ++i)
            for (int j = i + 1; j < n; ++j)
                for (int k = j + 1; k < n; ++k) {
                    consider({i, j, k}, {j, k, i});
                    consider({i, j, k}, {k, i, j});
                    for (int l = k + 1; l < n; ++l) {
                        consider({i, j, k, l}, {j, i, l, k});
                        consider({i, j, k, l}, {k, l, i, j});
                        consider({i, j, k, l}, {l, k, j, i});
                    }
                }
    }
    out << "COMPLETE " << index << ' ' << legal << ' ' << seen.size() << '\n';
    return out ? 0 : 6;
}
