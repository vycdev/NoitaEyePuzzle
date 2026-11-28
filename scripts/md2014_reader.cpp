// Name letters on exact window-bank traces using the step 2000 language scorer.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main co2000_archived_main
#include "co2000_v1.cpp"
#undef main
#pragma clang diagnostic pop

namespace {
void name_bank(const Packet& packet, const Key& seed, uint64_t random_seed,
               double begin, double budget, double deadline) {
    const Trace path = trace(packet, seed, Cells);
    Key selected = seed;
    auto best = score(packet, seed, path, Cells);
    if (best.covered != Cells || !valid(seed)) throw std::runtime_error("incomplete bank");
    std::mt19937_64 rng(random_seed);
    uint64_t trials = 0;
    unsigned last_improvement = 0;
    for (unsigned epoch = 0;; ++epoch) {
        if (epoch >= 24 && epoch - last_improvement >= 12) break;
        double elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - begin;
        if (elapsed >= budget || seconds(CLOCK_UPTIME_RAW) >= deadline) break;
        Key current = epoch % 3 == 0 ? seed : selected;
        if (epoch % 3 == 0 && epoch > 0)
            std::shuffle(current.readers.begin(), current.readers.begin() + Space, rng);
        auto value = score(packet, current, path, Cells);
        const double span = std::min(1.5, budget - elapsed);
        const double stop = elapsed + span;
        while (elapsed < stop && seconds(CLOCK_UPTIME_RAW) < deadline) {
            const double heat = 0.18 + (epoch % 3 ? 16.0 : 48.0) *
                                std::pow((stop - elapsed) / span, 2);
            for (int i = 0; i < 32; ++i) {
                Key trial = current;
                int a = rng() % Space;
                int b = (a + 1 + rng() % (Space - 1)) % Space;
                std::swap(trial.readers[a], trial.readers[b]);
                const auto next = score(packet, trial, path, Cells);
                ++trials;
                if (next.letters > best.letters) {
                    best = next;
                    selected = trial;
                    last_improvement = epoch;
                }
                const double delta = next.letters - value.letters;
                if (delta >= 0 || std::generate_canonical<double, 53>(rng) < std::exp(delta / heat)) {
                    current = trial;
                    value = next;
                }
            }
            elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - begin;
        }
    }
    Winner result;
    result.save(selected, best);
    std::cout << "reader " << seconds(CLOCK_PROCESS_CPUTIME_ID) - begin << ' ' << trials << '\n';
    Search::print("selected", result);
}
}  // namespace

int main(int argc, char** argv) {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(12);
        const double begin = seconds(CLOCK_PROCESS_CPUTIME_ID);
        if (argc != 2) throw std::runtime_error("expected language model");
        Key key;
        key.advance = 1;
        uint64_t seed;
        double budget, deadline;
        std::cin >> seed >> budget >> deadline;
        for (int& glyph : key.reset) std::cin >> glyph;
        Packet packet;
        packet.read_bodies();
        packet.read_model(argv[1]);
        for (int& site : key.readers) std::cin >> site;
        Deck row;
        for (int& site : row) std::cin >> site;
        if (!std::cin || !permutation(row) || !permutation(key.reset)) throw std::runtime_error("key");
        key.push = inverse(row);
        name_bank(packet, key, seed, begin, budget, deadline);
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
