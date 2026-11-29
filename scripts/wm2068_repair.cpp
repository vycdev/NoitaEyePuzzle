// Call the frozen K repair in the worker process, with the same packet fields.
#include <sstream>
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main wm2068_archived_main
#include "br2061_reader.cpp"
#undef main
#pragma clang diagnostic pop

extern "C" int wm_repair(const int* bounds, const int* glyphs, const int* deck, const int* row,
                         int space, uint64_t seed, double budget, double deadline,
                         const char* en, const char* fi, const char* transcript) {
    const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
    std::ostringstream output;
    auto* previous = std::cout.rdbuf(output.rdbuf());
    std::cout << std::setprecision(12);
    int status = 0;
    try {
        Packet packet;
        std::copy_n(bounds, Lines + 1, packet.bounds.begin());
        std::copy_n(glyphs, Cells, packet.glyphs.begin());
        packet.read_model(en, 0);
        packet.read_model(fi, 1);
        Key key;
        std::copy_n(deck, N, key.reset.begin());
        Deck pull;
        std::copy_n(row, N, pull.begin());
        key.push = inverse(pull);
        key.readers[Space] = space;
        br_packet(packet, key, seed, start, budget, deadline, 'K', 24);
    } catch (const std::exception& error) {
        output << "error " << error.what() << '\n';
        status = 1;
    }
    std::cout.rdbuf(previous);
    std::ofstream stream(transcript);
    stream << output.str();
    return stream ? status : 2;
}
