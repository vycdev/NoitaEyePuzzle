"""Build the preference-only variant of the step 1929 W4 reader."""

from st1933_intake import G_SOURCE, SOURCE, WORK

INCLUDE = WORK / "lw1933_global.inc"


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new, 1)


def build_source():
    SOURCE.write_text(replace_once(G_SOURCE.read_text(), '"lw1929_global.inc"', '"lw1933_global.inc"'))
    source = (WORK / "lw1929_global.inc").read_text()
    source = replace_once(source, "    int key_limit;", """    int key_limit;
    std::vector<std::vector<int>> window_partners;

    // Only consult singleton domains after forward checking. A disagreement
    // changes the trial order and leaves every feasible letter available.
    int window_votes(int id, Labels options, std::array<int, 32>* votes = nullptr) const {
        int bound = 0;
        if (window_partners.empty()) return bound;
        for (int partner : window_partners[id]) {
            const Labels xs = domains[partner];
            if (!std::has_single_bit(xs)) continue;
            ++bound;
            if (votes && (xs & options)) ++(*votes)[first_label(xs)];
        }
        return bound;
    }
""")
    source = replace_once(source, "        chosen.assign(reads.size(), -1);", """        int preferences;
        in >> preferences;
        assert(in && preferences >= 0 && (!pairs || !preferences));
        if (preferences) {
            window_partners.resize(reads.size());
            for (int k = 0; k < preferences; ++k) {
                int b, t, c, u;
                in >> b >> t >> c >> u;
                assert(in);
                const int left = lines.at(b).at(t), right = lines.at(c).at(u);
                if (left == right) continue;
                window_partners[left].push_back(right);
                window_partners[right].push_back(left);
            }
            for (auto& partners : window_partners) {
                std::sort(partners.begin(), partners.end());
                partners.erase(std::unique(partners.begin(), partners.end()), partners.end());
            }
        }
        chosen.assign(reads.size(), -1);""")
    source = replace_once(source, """    void branch_letters(int r, Labels options) {
        while (options && !stop_now()) {
            chosen[r] = first_label(options);
            options &= options - 1;""", """    void branch_letters(int r, Labels options) {
        std::array<int, 32> votes{};
        const bool prefer = window_votes(r, options, &votes) > 0;
        while (options && !stop_now()) {
            int x = first_label(options);
            if (prefer) {
                for (Labels rest = options & (options - 1); rest; rest &= rest - 1) {
                    const int candidate = first_label(rest);
                    if (votes[candidate] > votes[x]) x = candidate;
                }
            }
            chosen[r] = x;
            options &= ~label(x);""")
    source = replace_once(source, "std::tuple<int, int, int, int, int> best{a + 1, 0, n + 1, 0, 0};",
                          "std::tuple<int, int, int, int, int, int> best{a + 1, 0, 0, n + 1, 0, 0};")
    source = replace_once(source, "std::tuple(std::popcount(xs), -(read_root[read.glyph] < 0),",
                          "std::tuple(std::popcount(xs), -window_votes(id, xs), -(read_root[read.glyph] < 0),")
    INCLUDE.write_text(source)
