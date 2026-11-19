// Independent seven-card exhaustive oracle using whole decks.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

using Deck = std::array<int, 7>;

int type(const Deck& move) {
    int moved = 0, inversions = 0;
    for (int i = 0; i < 7; ++i) {
        moved += move[i] != i;
        for (int j = i+1; j < 7; ++j) inversions += move[i] > move[j];
    }
    if (moved > 4) return 0;
    return inversions % 2 ? 2 : 1; // odd W4, or common even L1249/W4
}

int main(int argc, char** argv) {
    if (argc != 2) return 3;
    std::ifstream input(argv[1]);
    Deck move{0,1,2,3,4,5,6};
    std::vector<Deck> rows;
    std::vector<int> kinds;
    do {
        int shape = type(move);
        if (!shape) continue;
        Deck pull;
        for (int s = 0; s < 7; ++s) pull[move[(s+1)%7]] = s;
        rows.push_back(pull);
        kinds.push_back(shape);
    } while (std::next_permutation(move.begin(), move.end()));
    if (std::count(kinds.begin(), kinds.end(), 1) != 176 || rows.size() != 407) return 2;

    int count;
    input >> count;
    std::cout << "{\"queries\":[";
    for (int trial = 0; trial < count; ++trial) {
        std::string phrase, expected;
        int wide;
        input >> phrase >> expected >> wide;
        bool found = false;
        for (int r = 1; r < 7 && !found; ++r) {
            for (size_t a = 0; a < rows.size() && !found; ++a) {
                if (!wide && kinds[a] == 2) continue;
                for (size_t b = 0; b < rows.size() && !found; ++b) {
                    if (!wide && kinds[b] == 2) continue;
                    Deck deck{0,1,2,3,4,5,6};
                    Deck labels{-1,-1,-1,-1,-1,-1,-1};
                    int next = 0;
                    found = true;
                    for (size_t t = 0; t < phrase.size(); ++t) {
                        int g = deck[phrase[t] == '0' ? 0 : r];
                        if (labels[g] == -1) labels[g] = next++;
                        if (labels[g] != expected[t]-'0') {
                            found = false;
                            break;
                        }
                        const Deck& pull = rows[phrase[t] == '0' ? a : b];
                        Deck newer;
                        for (int s = 0; s < 7; ++s) newer[s] = deck[pull[s]];
                        deck = newer;
                    }
                }
            }
        }
        if (trial) std::cout << ',';
        std::cout << (found ? "true" : "false");
    }
    std::cout << "],\"L1249_rows\":176,\"W4_rows\":407}\n";
}
