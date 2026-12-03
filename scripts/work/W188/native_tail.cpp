// Appended to W144's unchanged Ring implementation, above its one-action driver.
int main(int argc, char** argv) {
    if (argc != 2) throw std::runtime_error("expected domains or pairs");
    const auto begin = std::clock();
    Ring ring;
    std::string planted, tokens;
    if (!ring.decode(planted)) throw std::runtime_error("planted key missed the bank");
    const std::string mode = argv[1];
    if (mode == "domains") {
        std::uint64_t tested = 0;
        for (int site = 0; site < size; ++site) {
            if (!ring.bank[site]) continue;
            const Move original = ring.actions[site];
            auto evaluate = [&](Move action) {
                if (action.first == original.first && action.second == original.second) return;
                if (seconds_since(begin) >= 55.0) throw std::runtime_error("domain CPU cap");
                ++tested;
                ring.actions[site] = action;
                if (ring.decode(tokens)) {
                    std::cout << site << ' ' << action.first << ' ' << action.second << ' '
                              << (planted != tokens) << '\n';
                }
            };
            evaluate({-1, -1});
            for (int first = 0; first < size; ++first) {
                for (int second = first + 1; second < size; ++second) {
                    if (ring.legal_swap(site, first, second)) evaluate({first, second});
                }
            }
            ring.actions[site] = original;
        }
        std::cout << "DONE " << tested << ' ' << seconds_since(begin) << '\n';
    } else if (mode == "pairs") {
        int proposals;
        std::cin >> proposals;
        if (proposals < 0 || proposals > 128) throw std::runtime_error("proposal count outside budget");
        for (int i = 0; i < proposals; ++i) {
            Witness left{}, right{};
            std::cin >> left.site >> left.move.first >> left.move.second
                     >> right.site >> right.move.first >> right.move.second;
            if (!std::cin || left.site == right.site) throw std::runtime_error("bad pair");
            const Move original_left = ring.actions.at(left.site);
            const Move original_right = ring.actions.at(right.site);
            ring.actions[left.site] = left.move;
            ring.actions[right.site] = right.move;
            if (ring.decode(tokens)) print_hex(tokens);
            else std::cout << '-';
            std::cout << '\n';
            ring.actions[left.site] = original_left;
            ring.actions[right.site] = original_right;
        }
        std::cout << "DONE " << proposals << ' ' << seconds_since(begin) << '\n';
    } else {
        throw std::runtime_error("unknown mode");
    }
}
