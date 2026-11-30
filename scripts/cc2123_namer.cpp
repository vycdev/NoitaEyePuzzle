// Use co2012's frozen naming routine with the anonymous structure from repair.
#include "co2012_naming_source.cpp"

int main(int argc, char** argv) {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(12);
        if (argc != 3) throw std::runtime_error("expected English and Finnish models");
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        int mode = 0;
        Key key;
        uint64_t seed = 0;
        double budget = 0, deadline = 0;
        std::cin >> mode >> key.advance >> seed >> budget >> deadline;
        for (int& card : key.reset) std::cin >> card;
        if (mode != 1 || key.advance != 1 || !permutation(key.reset))
            throw std::runtime_error("expected a unit-advance reset deck");
        Packet packet;
        packet.read_bodies(false);
        for (int& site : key.readers) std::cin >> site;
        Deck pull;
        for (int& slot : pull) std::cin >> slot;
        if (!std::cin || !permutation(pull)) throw std::runtime_error("space move");
        key.push = inverse(pull);
        if (!valid(key) || !std::is_sorted(key.readers.begin(), key.readers.begin() + Space))
            throw std::runtime_error("expected a legal anonymous bank in site order");
        packet.read_model(argv[1], 0);
        packet.read_model(argv[2], 1);
        Search search(packet, key, seed, start, budget, deadline);
        const auto path = trace(packet, key, Cells);
        search.tick();
        if (!search.refit(key, path, false)) throw std::runtime_error("full read bank required");
        const auto initial = score(packet, key, path, Cells, 0);
        if (initial.covered != Cells) throw std::runtime_error("incomplete physical replay");
        search.record(key, initial, width(key.push));
        search.name_exact();
        search.tick();
        std::cout << "search " << search.elapsed << " 0 0 0 0 1 "
                  << (search.awake >= deadline) << '\n';
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
