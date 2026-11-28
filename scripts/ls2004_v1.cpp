// Score each guessed Separator16 support using the archived exact reader.
#include <iterator>
#include <sstream>
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main archived_su1981_main
#include "su1981_v1.cpp"
#undef main
#pragma clang diagnostic pop

namespace {
constexpr int Alphabet = 28, Contexts = Alphabet * Alphabet * Alphabet;
constexpr int Blank = 27, RealSpace = 26;
constexpr double ExactCap = 0.50, CribCap = 0.25;
constexpr int NameSteps = 8192;
const double BlankBits = -std::log2(27.0);

struct Sheet {
    int n{}, a{}, width{};
    std::vector<std::vector<int>> glyphs, crib;

    explicit Sheet(std::istream& in) {
        int count;
        if (!(in >> n >> a >> width >> count) || n < 4 || n > Cards
            || a < 2 || a > Letters || n < 2 * a || width < 2 || width > n || count < 1)
            throw std::runtime_error("sheet header");
        for (int row = 0; row < count; ++row) {
            int size, k;
            if (!(in >> size >> k) || k < 1 || size < k)
                throw std::runtime_error("sheet length");
            glyphs.emplace_back(size);
            crib.emplace_back(k);
            for (int& g : glyphs.back())
                if (!(in >> g) || g < 0 || g >= n)
                    throw std::runtime_error("glyph");
            for (int& x : crib.back())
                if (!(in >> x) || x < 0 || x >= a)
                    throw std::runtime_error("crib token");
        }
    }

    std::string wire(Mask support, bool whole) const {
        std::ostringstream out;
        out << n << ' ' << a << ' ' << width << ' ' << glyphs.size() << '\n';
        for (int i = 0; i < a; ++i)
            out << (i == a - 1 ? 0 : -1) << ' ';
        for (int i = 0; i < 2 * n; ++i)
            out << "-1 ";
        out << width << ' ';
        while (support)
            out << take(support) << ' ';
        for (size_t row = 0; row < glyphs.size(); ++row) {
            const auto& text = glyphs[row];
            const auto& pref = crib[row];
            const size_t size = whole ? text.size() : pref.size();
            out << size << ' ';
            for (size_t t = 0; t < size; ++t)
                out << (t < pref.size() ? pref[t] : -1) << ' ' << text[t] << ' ';
        }
        for (int i = 0; i < (a + 1) * (a + 1) * a; ++i)
            out << "0 ";
        return out.str();
    }
};

struct Trial {
    std::string witness, all, status;
};

Trial read_support(const Sheet& sheet, Mask support, bool whole, double cap, double end,
                   uint64_t key_limit) {
    std::istringstream in(sheet.wire(support, whole));
    std::ostringstream keys, log, receipt;
    Solver solver(in, keys, cap, end, key_limit, log);
    solver.run();
    solver.receipt(receipt);
    Trial result;
    result.all = keys.str();
    result.witness = result.all.substr(0, result.all.find('\n'));
    const auto status = receipt.str();
    const auto begin = status.find(':') + 2;
    result.status = status.substr(begin, status.find('"', begin) - begin);
    return result;
}

std::vector<int> key_field(const std::string& key, const std::string& field) {
    const auto start = key.find("\"" + field + "\":[");
    if (start == std::string::npos)
        throw std::runtime_error("missing witness field");
    const auto begin = start + field.size() + 4;
    std::string list = key.substr(begin, key.find(']', begin) - begin);
    std::replace(list.begin(), list.end(), ',', ' ');
    std::istringstream in(list);
    return {std::istream_iterator<int>(in), std::istream_iterator<int>()};
}

struct Projection {
    std::vector<std::vector<int>> rows;
    std::array<int, Letters> frequency{};
    int covered = 0;
};

Projection project(const Sheet& sheet, const std::string& witness) {
    const auto q = key_field(witness, "q");
    const auto pull = key_field(witness, "separator_row");
    const auto sites = key_field(witness, "sites");
    if (q.size() != size_t(sheet.n) || pull.size() != q.size() || sites.size() != size_t(sheet.a))
        throw std::logic_error("witness dimensions");
    Slots name{};
    name.fill(Blank);
    for (int x = 0; x < sheet.a; ++x)
        name[sites[x]] = x;
    Projection result;
    for (size_t row = 0; row < sheet.glyphs.size(); ++row) {
        auto deck = q;
        const auto& pref = sheet.crib[row];
        auto& text = result.rows.emplace_back();
        for (int g : sheet.glyphs[row]) {
            auto where = std::find(deck.begin(), deck.end(), g);
            if (where == deck.end())
                throw std::logic_error("not a deck permutation");
            const int x = name[where - deck.begin()];
            if (text.size() < pref.size() && x != pref[text.size()])
                throw std::logic_error("crib replay after projection");
            text.push_back(x);
            if (x != Blank) {
                ++result.covered;
                ++result.frequency[x];
            }
            std::rotate(deck.begin(), deck.begin() + 1, deck.end());
            if (x == sheet.a - 1) {
                auto prior = deck;
                for (int p = 0; p < sheet.n; ++p)
                    deck[p] = prior[pull[p]];
            }
        }
    }
    return result;
}

struct Language {
    std::vector<float> logp = std::vector<float>(Contexts * Letters);
    std::array<int, Letters> frequency{};
    using Names = std::array<int, Letters>;

    explicit Language(const char* path) {
        static_assert(sizeof(float) == 4 && sizeof(int) == 4);
        std::ifstream in(path, std::ios::binary);
        in.read(reinterpret_cast<char*>(logp.data()), logp.size() * sizeof(float));
        in.read(reinterpret_cast<char*>(frequency.data()), frequency.size() * sizeof(int));
        if (!in || in.peek() != std::ifstream::traits_type::eof())
            throw std::runtime_error("language table length");
    }

    double score(const Projection& projection, const Names& names) const {
        double total = 0;
        for (const auto& row : projection.rows) {
            int context = Contexts - 1;
            for (const int x : row) {
                if (x == Blank) {
                    total += BlankBits;
                    context = Contexts - 1;
                } else {
                    const int letter = names[x];
                    total += logp[context * Letters + letter];
                    context = (context * Alphabet + letter) % Contexts;
                }
            }
        }
        return total;
    }

    std::pair<double, Names> rank(const Projection& projection, int a, double end) const {
        Names names{};
        std::iota(names.begin(), names.end(), 0);
        names[a - 1] = RealSpace;
        if (a != Letters)
            return {score(projection, names), names};
        Names order{};
        std::iota(order.begin(), order.end(), 0);
        std::stable_sort(order.begin(), order.begin() + RealSpace,
            [&](int x, int y) { return projection.frequency[x] > projection.frequency[y]; });
        int i = 0;
        for (int letter : frequency)
            if (letter != RealSpace)
                names[order[i++]] = letter;
        auto best = names;
        double current = score(projection, names), high = current;
        std::mt19937_64 rng(20040301);
        for (int step = 0; step < NameSteps; ++step) {
            if (step % 128 == 0 && awake() >= end)
                break;
            if (step % 2048 == 0) {
                names = best;
                current = high;
            }
            const int x = static_cast<int>(rng() % RealSpace);
            const int y = (x + 1 + static_cast<int>(rng() % (RealSpace - 1))) % RealSpace;
            std::swap(names[x], names[y]);
            const double trial = score(projection, names);
            const double heat = 30.0 * std::pow(0.015, (step % 2048) / 2047.0);
            if (trial >= current || std::generate_canonical<double, 53>(rng)
                                    < std::exp((trial - current) / heat)) {
                current = trial;
                if (current > high) {
                    high = current;
                    best = names;
                }
            } else {
                std::swap(names[x], names[y]);
            }
        }
        return {high, best};
    }
};

struct Completion {
    Trial exact, crib;
    Projection projection;
    double bits = 0, seconds = 0;
    Language::Names names{};
    bool scored() const { return !exact.witness.empty() || !crib.witness.empty(); }
};

Completion complete(const Sheet& sheet, const Language& language, Mask support,
                    double end, double cpu_left) {
    Completion result;
    const double start = cpu();
    result.exact = read_support(sheet, support, true, std::min(cpu_left, ExactCap), end, 1);
    const double spare = cpu_left - (cpu() - start);
    if (result.exact.witness.empty() && spare > 0 && awake() < end) {
        result.crib = read_support(sheet, support, false, std::min(spare, CribCap), end, 1);
    } else {
        result.crib.status = "NOT_RUN";
    }
    if (result.scored()) {
        const auto& witness = result.exact.witness.empty() ? result.crib.witness : result.exact.witness;
        result.projection = project(sheet, witness);
        if (!result.exact.witness.empty() &&
            result.projection.covered != std::accumulate(sheet.glyphs.begin(), sheet.glyphs.end(), 0,
                [](int sum, const auto& row) { return sum + static_cast<int>(row.size()); }))
            throw std::logic_error("full key produced a suffix erasure");
        std::tie(result.bits, result.names) = language.rank(result.projection, sheet.a, end);
    }
    result.seconds = cpu() - start;
    return result;
}

void describe(const Completion& result, Mask support, double elapsed, bool keep_witness) {
    std::vector<int> positions;
    while (support)
        positions.push_back(take(support));
    std::cout << std::setprecision(12) << "{\"support\":";
    array_json(std::cout, positions);
    std::cout << ",\"exact_status\":\"" << result.exact.status
              << "\",\"crib_status\":\"" << result.crib.status << "\",\"cpu_seconds\":"
              << result.seconds << ",\"elapsed_cpu_seconds\":" << elapsed << ",\"bits\":";
    if (result.scored()) {
        std::cout << result.bits << ",\"covered\":" << result.projection.covered;
        if (keep_witness || !result.exact.witness.empty()) {
            const auto& witness = result.exact.witness.empty() ? result.crib.witness : result.exact.witness;
            std::cout << ",\"witness\":" << witness << ",\"names\":";
            array_json(std::cout, result.names);
        }
    } else {
        std::cout << "null";
    }
    std::cout << "}\n" << std::flush;
}

int draw(Mask options, std::mt19937_64& rng) {
    int index = static_cast<int>(rng() % count(options));
    while (index-- > 0)
        take(options);
    return first(options);
}

Mask draw_set(Mask options, int size, std::mt19937_64& rng) {
    Mask sample = 0;
    while (size--) {
        const Mask picked = bit(draw(options, rng));
        options ^= picked;
        sample |= picked;
    }
    return sample;
}

void guided(const Sheet& sheet, const Language& language, uint64_t seed, double cap, double end) {
    const Mask full = bit(sheet.n) - 1;
    std::mt19937_64 rng(seed);
    const double started = cpu();
    std::map<Mask, double> seen;
    Mask current = 0;
    double score = -std::numeric_limits<double>::infinity();
    for (int step = 0; cpu() - started < cap && awake() < end; ++step) {
        const int phase = step % 256;
        Mask candidate;
        if (!phase) {
            candidate = draw_set(full, sheet.width, rng);
        } else {
            const int draw_size = static_cast<int>(rng() % 100);
            const int size = std::min(draw_size < 70 ? 1 : draw_size < 95 ? 2 : 3,
                                      std::min(sheet.width, sheet.n - sheet.width));
            candidate = (current ^ draw_set(current, size, rng))
                        | draw_set(full ^ current, size, rng);
        }
        auto cached = seen.find(candidate);
        double next;
        if (cached != seen.end()) {
            next = cached->second;
        } else {
            const auto result = complete(sheet, language, candidate, end, cap - (cpu() - started));
            describe(result, candidate, cpu() - started, false);
            if (!result.exact.witness.empty())
                return;
            next = result.scored() ? result.bits : -std::numeric_limits<double>::infinity();
            seen.emplace(candidate, next);
        }
        const double heat = 40.0 * std::pow(0.05, phase / 255.0);
        if (!phase || next >= score || std::generate_canonical<double, 53>(rng)
                                        < std::exp((next - score) / heat)) {
            current = candidate;
            score = next;
        }
    }
}

bool next_support(std::istream& in, const Sheet& sheet, Mask& support) {
    support = 0;
    for (int i = 0; i < sheet.width; ++i) {
        int p;
        if (!(in >> p)) {
            if (!i && in.eof())
                return false;
            throw std::runtime_error("incomplete support");
        }
        if (p < 0 || p >= sheet.n || (support & bit(p)))
            throw std::runtime_error("invalid support");
        support |= bit(p);
    }
    return true;
}
}

int main(int argc, char** argv) {
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    try {
        if (argc < 5)
            throw std::runtime_error("expected mode, sheet, LM file and awake deadline");
        const std::string mode = argv[1];
        std::ifstream input(argv[2]);
        const Sheet sheet(input);
        const Language language(argv[3]);
        const double end = std::stod(argv[4]);
        if (mode == "guided" && argc == 7) {
            guided(sheet, language, std::stoull(argv[5]), std::stod(argv[6]), end);
        } else if (mode == "pilot" || mode == "oracle-full" || mode == "oracle-crib") {
            Mask support;
            const double started = cpu();
            while (awake() < end && next_support(std::cin, sheet, support)) {
                if (mode == "pilot") {
                    const auto result = complete(sheet, language, support, end, 2.0);
                    describe(result, support, cpu() - started, true);
                } else {
                    auto all = read_support(sheet, support, mode == "oracle-full", 45, end, 0);
                    if (all.status != "KEYLESS" && all.status != "EXHAUSTED_WITH_KEYS")
                        throw std::runtime_error("toy reader was capped");
                    std::cout << all.all << std::flush;
                }
            }
        } else {
            throw std::runtime_error("invalid mode");
        }
    } catch (const std::exception& error) {
        std::cerr << "ls2004-v1: " << error.what() << '\n';
        return 1;
    }
}
