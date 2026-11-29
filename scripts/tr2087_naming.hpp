#pragma once

// The frozen reader's letter anneals on a completed two-mover path.
// The second move's letter name is free to swap with every nonspace name.
static void tr_name(const Packet& packet, const std::vector<int>& path, const std::vector<int>& bank,
                    uint64_t seed, const auto& expired) {
    if (bank.size() != Letters || path.size() != Cells)
        throw std::runtime_error("size of two-mover naming witness");
    Trace named_path{};
    std::copy(path.begin(), path.end(), named_path.sites.begin());
    Bank initial{}, selected{};
    std::copy(bank.begin(), bank.end(), initial.begin());
    for (int p : path) ++named_path.counts[p];
    auto ordered = initial;
    std::sort(ordered.begin(), ordered.begin() + Space, [&](int a, int b) {
        return std::pair{named_path.counts[a], -a} > std::pair{named_path.counts[b], -b};
    });
    std::mt19937_64 rng(seed);
    std::uniform_int_distribution<int> pick(0, Space - 1);
    std::uniform_real_distribution<double> uniform;
    double best = -std::numeric_limits<double>::infinity();
    int best_language = -1;
    Key names{};
    for (int language = 0; language < 2; ++language) {
        for (int restart = 0; restart < 12 && !expired(); ++restart) {
            names.readers = initial;
            if (restart % 3 == 1) {
                auto site = ordered.begin();
                for (int a : packet.frequency[language])
                    if (a != Space) names.readers[a] = *site++;
            }
            if (restart % 3 == 2)
                std::shuffle(names.readers.begin(), names.readers.begin() + Space, rng);
            auto value = score(packet, names, named_path, Cells, language);
            for (int step = 0; step <= 50000; ++step) {
                if (value.letters > best) {
                    selected = names.readers;
                    best = value.letters;
                    best_language = language;
                }
                if (step == 50000 || (step % 128 == 0 && expired())) break;
                const int a = pick(rng), b = pick(rng);
                std::swap(names.readers[a], names.readers[b]);
                const auto trial = score(packet, names, named_path, Cells, language);
                const double delta = trial.letters - value.letters;
                const double temperature = 90 * std::pow(.003, step / 50000.0);
                if (delta >= 0 || uniform(rng) < std::exp(delta / temperature)) value = trial;
                else std::swap(names.readers[a], names.readers[b]);
            }
        }
    }
    if (best_language >= 0) {
        std::cout << "names " << best_language << ' ' << best;
        for (int p : selected) std::cout << ' ' << p;
        std::cout << '\n';
    }
}
