// Entry for the frozen synthetic solver wire.
int main(int argc, char** argv) {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout << std::setprecision(12);
        sm2092::Timer timer;
        sm2092::Input in{};
        char arm;
        int width, bodies;
        if (argc != 3 || !(std::cin >> arm >> timer.budget >> timer.deadline >> in.seed >> width
                                      >> in.n >> in.readers >> in.word >> bodies >> in.space >> in.extra) ||
            in.n != N || in.readers != Letters || in.word != 20 || bodies != Lines ||
            in.extra < 0 || in.extra >= N || in.space < 0 || in.space >= N || in.space == in.extra ||
            (arm != 'J' && arm != 'C') || (arm == 'J' && width != 0) ||
            (arm == 'C' && (width < 4 || width > 12)))
            throw std::runtime_error("joint sheet packet");
        Deck deck, pull;
        for (int& p : deck) std::cin >> p;
        for (int& p : pull) std::cin >> p;
        if (!std::cin || !permutation(deck) || !permutation(pull) ||
            sm2092::width(pull, N) < 8 || sm2092::width(pull, N) > 16)
            throw std::runtime_error("invalid deck or space move");
        in.space_push = inverse(pull);
        Packet packet;
        packet.read_bodies();
        packet.read_model(argv[1], 0);
        packet.read_model(argv[2], 1);
        in.bounds.assign(packet.bounds.begin(), packet.bounds.end());
        in.glyphs.assign(packet.glyphs.begin(), packet.glyphs.end());
        jm_job::SearchPair search(in, packet, timer, deck);
        if (arm == 'J') search.joint(deck);
        if (arm == 'C') search.fixed(deck, width);
        search.finish();
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
