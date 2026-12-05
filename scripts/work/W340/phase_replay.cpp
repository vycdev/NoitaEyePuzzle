// Verify phase proofs starting from physical trigram digits and the pin string.
#include <array>
#include <cassert>
#include <chrono>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

namespace {
constexpr int modulus = 83;
constexpr int width = 93;
using Counts = std::array<int, width>;
using Indexes = std::vector<int>;
using Endpoint = std::array<int, 4>;
using Clock = std::chrono::steady_clock;

int residue(int value) {
    return (value % modulus + modulus) % modulus;
}

int base5(const std::string& token) {
    assert(token.size() == 3);
    int number = 0;
    for (char digit : token) {
        assert(digit >= '0' && digit <= '4');
        number = 5 * number + (digit - '0');
    }
    return number;
}

struct Physical {
    int start;
    std::string schedule;
    Indexes phases;
    std::array<int, 125> chart;
    std::vector<Indexes> trigrams;
    std::vector<Endpoint> edges;
};

struct Delta {
    int rank, previous, rail, tick;
};

Delta recount(const Physical& packet, int body, int body_cell, int phase) {
    const int raw = 1 + body_cell;
    const int t = raw - packet.start;
    const std::string& schedule = packet.schedule;
    const int period = static_cast<int>(schedule.size());
    const char rail = schedule[(t + phase) % period];
    int previous = -1;
    int tick = 0;
    for (int i = t - 1; i >= 0; --i) {
        if (schedule[(i + phase) % period] == rail) {
            previous = previous == -1 ? i + packet.start : previous;
            ++tick;
        }
    }
    assert(t >= 0 && previous >= packet.start);
    const int g = packet.chart[packet.trigrams[body].at(raw)];
    const int p = packet.chart[packet.trigrams[body].at(previous)];
    assert(g >= 0 && p >= 0);
    return {g, p, rail - '0', tick};
}

Physical read_packet() {
    int bodies, phase_count, edge_count;
    Physical packet{};
    std::cin >> bodies >> phase_count >> edge_count >> packet.start >> packet.schedule;
    assert(bodies >= 2 && bodies <= 4 && phase_count >= 1 && phase_count <= 30 && edge_count > 0);
    assert(packet.start == 1 || packet.start == 2);
    assert(packet.schedule.size() == 30);
    while (phase_count--) {
        int phase;
        std::cin >> phase;
        assert(phase >= 0 && phase < 30);
        packet.phases.push_back(phase);
    }
    packet.chart.fill(-1);
    for (int i = 0; i < modulus; ++i) {
        int label;
        std::cin >> label;
        assert(label >= 0 && label < 125 && packet.chart[label] == -1);
        packet.chart[label] = i;
    }
    for (int i = 0; i < bodies; ++i) {
        int length;
        std::cin >> length;
        Indexes glyphs;
        while (length--) {
            std::string digits;
            std::cin >> digits;
            glyphs.push_back(base5(digits));
        }
        assert(glyphs.size() > 2 && glyphs[1] == 66);
        packet.trigrams.push_back(std::move(glyphs));
    }
    for (int i = 0; i < edge_count; ++i) {
        Endpoint cells{};
        std::cin >> cells[0] >> cells[1] >> cells[2] >> cells[3];
        packet.edges.push_back(cells);
    }
    assert(std::cin.good());
    return packet;
}

struct EdgeDeltas {
    std::array<int, 2> body;
    std::array<std::vector<Delta>, 2> delta;
};

std::vector<EdgeDeltas> prepare(const Physical& packet) {
    std::vector<EdgeDeltas> rows;
    for (auto cells : packet.edges) {
        EdgeDeltas edge{};
        for (int i = 0; i < 2; ++i) {
            const int body = cells[2 * i];
            const int body_cell = cells[2 * i + 1];
            edge.body[i] = body;
            for (int p : packet.phases) {
                edge.delta[i].push_back(recount(packet, body, body_cell, p));
            }
        }
        rows.push_back(std::move(edge));
    }
    return rows;
}

Indexes digits(int code, int radix, int length) {
    Indexes indices(length);
    for (int i = length - 1; i >= 0; --i) {
        indices[i] = code % radix;
        code /= radix;
    }
    assert(code == 0);
    return indices;
}

int check_block(std::istream& proofs, const std::vector<EdgeDeltas>& rows,
                const int bodies, const int radix, std::vector<bool>& covered) {
    int representative, a, b, claimed, terms;
    proofs >> representative >> a >> b >> claimed >> terms;
    assert(representative >= 0 && representative < static_cast<int>(covered.size()));
    assert(a >= 0 && a < modulus && b >= 0 && b < modulus && a != b);
    assert(terms > 0 && terms <= static_cast<int>(rows.size()));
    std::vector<std::vector<Counts>> sum(bodies, std::vector<Counts>(radix));
    std::vector<bool> used(rows.size());
    while (terms--) {
        int row, coefficient;
        proofs >> row >> coefficient;
        assert(row >= 0 && row < static_cast<int>(rows.size()) && !used[row]);
        assert(coefficient > 0 && coefficient < modulus);
        used[row] = true;
        for (int leg = 0; leg < 2; ++leg) {
            const int body = rows[row].body[leg];
            const int signed_weight = leg == 0 ? coefficient : -coefficient;
            int p = 0;
            for (const auto& route : rows[row].delta[leg]) {
                Counts& current = sum[body][p++];
                current[route.rank] += signed_weight;
                current[route.previous] -= signed_weight;
                current[modulus + route.rail] -= signed_weight * route.tick;
                current[modulus + 2 + body * 2 + route.rail] -= signed_weight;
            }
        }
    }
    assert(proofs.good());
    const auto selected = digits(representative, radix, bodies);
    Counts total{};
    std::vector<Indexes> live(bodies);
    for (int body = 0; body < bodies; ++body) {
        for (auto& contribution : sum[body]) {
            for (int& v : contribution) {
                v = residue(v);
            }
        }
        const auto& original = sum[body][selected[body]];
        for (int i = 0; i < width; ++i) {
            total[i] += original[i];
        }
        for (int p = 0; p < radix; ++p) {
            if (sum[body][p] == original) {
                live[body].push_back(p);
            }
        }
    }
    for (int col = 0; col < width; ++col) {
        const int required = col == a ? 1 : (col == b ? modulus - 1 : 0);
        assert(residue(total[col]) == required);
    }
    Indexes cursor(bodies);
    int added = 0;
    while (true) {
        int index = 0;
        for (int body = 0; body < bodies; ++body) {
            index = index * radix + live[body][cursor[body]];
        }
        if (!covered[index]) {
            covered[index] = true;
            ++added;
        }
        int body = bodies - 1;
        for (; body >= 0; --body) {
            ++cursor[body];
            if (cursor[body] < static_cast<int>(live[body].size())) {
                break;
            }
            cursor[body] = 0;
        }
        if (body < 0) {
            break;
        }
    }
    assert(added > 0 && added == claimed && covered[representative]);
    return added;
}
}  // namespace

int main(int argc, char** argv) {
    assert(argc == 3);
    const auto start = Clock::now();
    const double limit = std::stod(argv[2]);
    const auto packet = read_packet();
    const auto rows = prepare(packet);
    const int bodies = static_cast<int>(packet.trigrams.size());
    const int radix = static_cast<int>(packet.phases.size());
    int tuples = 1;
    for (int i = 0; i < bodies; ++i) {
        tuples *= radix;
    }
    std::vector<bool> covered(tuples);
    std::ifstream proofs(argv[1]);
    assert(proofs.good());
    int count = 0, blocks = 0;
    char kind;
    while (proofs >> kind) {
        if (std::chrono::duration<double>(Clock::now() - start).count() >= limit) {
            std::cout << "CAP " << count << ' ' << blocks << '\n';
            return 0;
        }
        if (kind == 'D') {
            int pairs, full, excluded, open, unexamined;
            proofs >> pairs >> full >> excluded >> open >> unexamined;
            assert(pairs >= 0 && full >= open && excluded == count && open >= 0 && unexamined >= 0);
            assert(tuples == excluded + open + unexamined);
            assert(!(proofs >> kind));
            std::cout << "PASS " << pairs << ' ' << full << ' ' << count << ' ' << open << ' '
                      << unexamined << ' ' << blocks << '\n';
            if (radix <= 4) {
                for (bool cell : covered) {
                    std::cout << (cell ? '1' : '0');
                }
                std::cout << '\n';
            }
            return 0;
        }
        assert(kind == 'C');
        count += check_block(proofs, rows, bodies, radix, covered);
        ++blocks;
    }
    assert(false && "missing producer census");
}
