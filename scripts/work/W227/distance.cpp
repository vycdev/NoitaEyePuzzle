// W227: exact role-substitution distance to terminated Morse Playfair digraphs.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace {
constexpr int directions = 5;
constexpr int glyphs = 125;
constexpr int settings = 450;
constexpr int far = 100000;
using Byte = unsigned char;
using RoleVector = std::vector<Byte>;
using RoleTable = std::array<Byte, glyphs>;

constexpr std::array<std::string_view, 26> morse = {
    ".-", "-...", "-.-.", "-..", ".", "..-.", "--.", "....", "..", ".---",
    "-.-", ".-..", "--", "-.", "---", ".--.", "--.-", ".-.", "...", "-",
    "..-", "...-", ".--", "-..-", "-.--", "--.."
};

Byte role(char c) {
    return c == '.' ? 0 : c == '-' ? 1 : 2;
}

struct LetterCost {
    int name = -1;
    int edits = far;
};

struct TokenCost {
    LetterCost first;
    LetterCost second;

    void consider(LetterCost candidate) {
        if (candidate.edits < first.edits) {
            second = first;
            first = candidate;
        } else if (candidate.edits < second.edits) {
            second = candidate;
        }
    }
};

using TokenTable = std::array<std::array<TokenCost, 243>, 6>;

TokenTable token_table() {
    TokenTable table;
    int possibilities = 1;
    for (int length = 1; length <= 5; ++length) {
        possibilities *= 3;
        for (int word = 0; word < possibilities; ++word) {
            std::array<Byte, 5> observed{};
            int packed = word;
            for (int i = length - 1; i >= 0; --i) {
                observed[i] = packed % 3;
                packed /= 3;
            }
            for (int letter = 0; letter < static_cast<int>(morse.size()); ++letter) {
                if (letter == 'J' - 'A' || static_cast<int>(morse[letter].size()) + 1 != length) {
                    continue;
                }
                int cost = observed[length - 1] != 2;
                for (int i = 0; i + 1 < length; ++i) {
                    cost += observed[i] != role(morse[letter][i]);
                }
                table[length][word].consider({letter, cost});
            }
        }
    }
    return table;
}

const auto tokens = token_table();

int pair_cost(const TokenCost& a, const TokenCost& b) {
    if (a.first.name != b.first.name) {
        return a.first.edits + b.first.edits;
    }
    return std::min(a.first.edits + b.second.edits, a.second.edits + b.first.edits);
}

int paired_distance(const RoleVector& observed) {
    const int size = static_cast<int>(observed.size());
    std::vector<std::array<const TokenCost*, 6>> costs(size);
    for (int start = 0; start < size; ++start) {
        int packed = 0;
        for (int len = 1; len <= 5 && start + len <= size; ++len) {
            packed = 3 * packed + observed[start + len - 1];
            costs[start][len] = &tokens[len][packed];
        }
    }
    std::vector<int> best(size + 1, far);
    best[0] = 0;
    for (int start = 0; start + 4 <= size; ++start) {
        if (best[start] == far) {
            continue;
        }
        for (int first = 2; first <= 5 && start + first + 2 <= size; ++first) {
            const int mid = start + first;
            for (int second = 2; second <= 5 && mid + second <= size; ++second) {
                const int next = mid + second;
                const int additional = pair_cost(*costs[start][first], *costs[mid][second]);
                best[next] = std::min(best[next], best[start] + additional);
            }
        }
    }
    return best.back();
}

int divider_bound(const RoleVector& observed) {
    const int size = static_cast<int>(observed.size());
    std::vector<int> prefix(size + 1);
    std::vector<std::array<int, 2>> best(size + 1, {far, far});
    best[0][0] = 0;
    for (int i = 0; i < size; ++i) {
        prefix[i + 1] = prefix[i] + (observed[i] == 2);
    }
    for (int end = 2; end <= size; ++end) {
        int cost = prefix[end - 1] + (observed[end - 1] != 2);
        for (int start = std::max(0, end - 5); start <= end - 2; ++start) {
            const int extra = cost - prefix[start];
            best[end][0] = std::min(best[end][0], best[start][1] + extra);
            best[end][1] = std::min(best[end][1], best[start][0] + extra);
        }
    }
    return best.back()[0];
}

struct DividerChoices {
    RoleTable table;
    std::vector<int> members;
};

struct Menu {
    std::vector<RoleTable> full;
    std::vector<DividerChoices> grouped;
};

Menu make_menu() {
    Menu menu;
    std::map<std::pair<int, int>, size_t> groups;
    for (const int weight : {25, 5, 1}) {
        for (int code = 0; code < 243; ++code) {
            std::array<Byte, directions> table{};
            int packed = code;
            int roles = 0;
            int divider = 0;
            for (int i = directions - 1; i >= 0; --i) {
                table[i] = packed % 3;
                packed /= 3;
                roles |= 1 << table[i];
                if (table[i] == 2) {
                    divider |= 1 << i;
                }
            }
            if (roles != 7) {
                continue;
            }
            RoleTable exact{};
            RoleTable coarse{};
            for (int glyph = 0; glyph < glyphs; ++glyph) {
                exact[glyph] = table[(glyph / weight) % directions];
                coarse[glyph] = exact[glyph] == 2 ? 2 : 0;
            }
            auto [location, new_group] = groups.try_emplace({weight, divider}, menu.grouped.size());
            if (new_group) {
                menu.grouped.push_back({coarse, {}});
            }
            menu.grouped[location->second].members.push_back(static_cast<int>(menu.full.size()));
            menu.full.push_back(exact);
        }
    }
    assert(menu.full.size() == settings);
    assert(menu.grouped.size() == 75);
    return menu;
}

struct Body {
    std::string faces;
    std::vector<int> labels;

    RoleVector project(const RoleTable& up, const RoleTable& down) const {
        RoleVector output;
        output.reserve(labels.size());
        for (size_t i = 0; i < labels.size(); ++i) {
            output.push_back((faces[i] == '1' ? down : up)[labels[i]]);
        }
        return output;
    }
};

using Packet = std::array<Body, 9>;
using PanelCosts = std::array<int, 9>;

struct Winner {
    int setting;
    PanelCosts costs;
};

struct Summary {
    int minimum = far;
    int lower_bound = far;
    int groups_expanded = 0;
    int settings_expanded = 0;
    std::vector<Winner> winners;
};

void visit_exact(Summary& summary, const Packet& packet, const RoleTable& up, const RoleTable& down, int setting) {
    PanelCosts costs{};
    int total = 0;
    ++summary.settings_expanded;
    for (size_t i = 0; i < packet.size(); ++i) {
        costs[i] = paired_distance(packet[i].project(up, down));
        total += costs[i];
        if (total > summary.minimum) {
            return;
        }
    }
    if (total < summary.minimum) {
        summary.winners.clear();
        summary.minimum = total;
    }
    summary.winners.push_back({setting, costs});
}

Summary primary(const Packet& packet, const Menu& menu) {
    Summary summary;
    for (int i = 0; i < settings; ++i) {
        visit_exact(summary, packet, menu.full[i], menu.full[i], i);
    }
    return summary;
}

struct Shape {
    int bound;
    int up;
    int down;
};

Summary oriented(const Packet& packet, const Menu& menu) {
    Summary summary;
    std::vector<Shape> shapes;
    const int size = static_cast<int>(menu.grouped.size());
    for (int a = 0; a < size; ++a) {
        for (int b = 0; b < size; ++b) {
            int bound = 0;
            for (const auto& body : packet) {
                bound += divider_bound(body.project(menu.grouped[a].table, menu.grouped[b].table));
            }
            shapes.push_back({bound, a, b});
        }
    }
    std::stable_sort(shapes.begin(), shapes.end(), [](const Shape& a, const Shape& b) {
        return a.bound < b.bound;
    });
    summary.lower_bound = shapes.front().bound;
    for (const auto& choice : shapes) {
        if (choice.bound > summary.minimum) {
            break;
        }
        ++summary.groups_expanded;
        for (int a : menu.grouped[choice.up].members) {
            for (int b : menu.grouped[choice.down].members) {
                visit_exact(summary, packet, menu.full[a], menu.full[b], a * settings + b);
            }
        }
    }
    assert(!summary.winners.empty());
    return summary;
}

void publish(const Summary& summary) {
    std::cout << summary.minimum << ' ' << summary.lower_bound << ' ' << summary.groups_expanded << ' '
              << summary.settings_expanded << ' ' << summary.winners.size();
    for (const auto& [setting, costs] : summary.winners) {
        std::cout << ' ' << setting;
        for (int cost : costs) {
            std::cout << ' ' << cost;
        }
    }
    std::cout << '\n';
}
}  // namespace

int main(int argc, char** argv) {
    std::cin.tie(nullptr);
    std::ios::sync_with_stdio(false);
    int cases;
    if (!(std::cin >> cases)) {
        return 1;
    }
    if (argc == 2 && std::string_view(argv[1]) == "wires") {
        for (int i = 0; i < cases; ++i) {
            std::string wire;
            std::cin >> wire;
            RoleVector observed;
            for (char c : wire) {
                observed.push_back(role(c));
            }
            std::cout << paired_distance(observed) << ' ' << divider_bound(observed) << '\n';
        }
        return 0;
    }
    const auto menu = make_menu();
    for (int c = 0; c < cases; ++c) {
        char kind;
        std::cin >> kind;
        Packet packet;
        for (auto& body : packet) {
            std::cin >> body.faces;
            body.labels.resize(body.faces.size());
            for (int& value : body.labels) {
                std::cin >> value;
            }
        }
        publish(kind == 'P' ? primary(packet, menu) : oriented(packet, menu));
    }
}
