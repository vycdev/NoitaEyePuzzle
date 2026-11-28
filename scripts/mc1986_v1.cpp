// Run the pinned cs1984-v1 propagator once per support mask.
#include <sstream>
#include "mc1986_root_kernel.inc"

namespace {
Mask parse_mask(const std::string& digits) {
    Mask value = 0;
    for (const char digit : digits) {
        if (digit < '0' || digit > '9')
            throw std::runtime_error("invalid membership mask");
        value = value * 10 + (digit - '0');
    }
    return value;
}

void write_sites(std::ostream& out, Mask sites) {
    out << count(sites);
    while (sites)
        out << ' ' << take(sites);
    out << '\n';
}

struct PacketTemplate {
    std::string before, after;

    explicit PacketTemplate(std::istream& wire) {
        std::string row;
        for (int i = 0; i < 4; ++i) {
            if (!std::getline(wire, row))
                throw std::runtime_error("truncated wire before memberships");
            before += row + '\n';
        }
        for (int i = 0; i < 2; ++i) {
            if (!std::getline(wire, row) || row != "0")
                throw std::runtime_error("expected two empty membership rows");
        }
        std::ostringstream rest;
        rest << wire.rdbuf();
        after = rest.str();
    }

    std::string with_memberships(Mask inside, Mask outside) const {
        std::ostringstream packet;
        packet << before;
        write_sites(packet, inside);
        write_sites(packet, outside);
        packet << after;
        return packet.str();
    }
};
}

int main(int argc, char** argv) {
    if (argc != 6) {
        std::cerr << "mc1986-v1 wire masks outcomes CPU-cap awake-deadline\n";
        return 2;
    }
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    try {
        const double end_cpu = std::stod(argv[4]), deadline = std::stod(argv[5]);
        std::ifstream wire(argv[1]), requests(argv[2]);
        std::ofstream outcomes(argv[3]);
        if (!wire || !requests || !outcomes)
            throw std::runtime_error("could not open census input or output");
        const PacketTemplate packet(wire);
        std::ostringstream unused;
        outcomes << std::fixed << std::setprecision(6);
        std::string in_digits, out_digits;
        while (requests >> in_digits >> out_digits) {
            const double start = cpu();
            if (start >= end_cpu || awake() >= deadline)
                break;
            const Mask inside = parse_mask(in_digits), outside = parse_mask(out_digits);
            std::istringstream current(packet.with_memberships(inside, outside));
            Solver solver(current, unused, end_cpu - cpu(), deadline, 0, unused);
            const auto [status, nodes, required, possible] = solver.census_root();
            outcomes << status << ' ' << nodes << ' ' << in_digits << ' ' << out_digits
                     << ' ' << decimal(required) << ' ' << decimal(possible) << ' '
                     << cpu() - start << '\n';
            if (status == 'C')
                break;
        }
        outcomes << "CPU " << cpu() << '\n';
    } catch (const std::exception& error) {
        std::cerr << "mc1986-v1: " << error.what() << '\n';
        return 1;
    }
}
