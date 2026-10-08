// Independent verifier: recompute every resolved output from scratch at each prefix.
#include <algorithm>
#include <array>
#include <cstdint>
#include <functional>
#include <iostream>
#include <vector>

int main() {
    int count, width_count, cap;
    uint64_t node_cap;
    if (!(std::cin >> count >> width_count >> cap >> node_cap)) return 2;
    if (count < 1 || count > 8 || cap < 0 || cap > 125) return 3;
    const std::array<std::array<int,3>,6> axes{{{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}}};
    std::vector<std::array<std::vector<int>,6>> variants(count);
    int total_digits = 0;
    for (int b=0; b<count; ++b) {
        int length; std::cin >> length;
        if (length < 1) return 4;
        total_digits += 3*length;
        for (int i=0; i<length; ++i) {
            int value; std::cin >> value;
            if (value < 0 || value > 124) return 5;
            std::array<int,3> d{value/25,value/5%5,value%5};
            for (int a=0; a<6; ++a) for (int slot : axes[a]) variants[b][a].push_back(d[slot]);
        }
    }
    std::vector<int> widths(width_count), digits(total_digits);
    for (int &width : widths) { std::cin >> width; if (width < 1) return 6; }
    std::vector<uint64_t> completions(count+1,1);
    for (int k=1; k<=count; ++k) completions[k] = completions[k-1]*k*6;
    for (int width : widths) {
        uint64_t nodes=0, prunes=0, covered=0, terminals=0;
        int smallest_pruned=126;
        bool capped=false;
        auto support = [&](int known_digits) {
            uint64_t low=0, high=0;
            for (int g=0; g+3*width<=total_digits; g+=3*width) {
                for (int j=0; j<width; ++j) {
                    const int third=g+2*width+j;
                    if (third>=known_digits) break;
                    const int value=25*digits[g+j]+5*digits[g+width+j]+digits[third];
                    if (value<64) low |= uint64_t(1)<<value;
                    else high |= uint64_t(1)<<(value-64);
                }
            }
            return __builtin_popcountll(low)+__builtin_popcountll(high);
        };
        std::function<void(int,int,int)> visit = [&](int used,int depth,int end) {
            for (int b=0; b<count; ++b) if (!(used & (1<<b))) {
                for (int a=0; a<6; ++a) {
                    if (nodes>=node_cap) { capped=true; return; }
                    ++nodes;
                    const auto &piece=variants[b][a];
                    std::copy(piece.begin(),piece.end(),digits.begin()+end);
                    const int after=end+int(piece.size());
                    const int size=support(after);
                    if (size>cap) {
                        ++prunes;
                        smallest_pruned=std::min(smallest_pruned,size);
                        covered += completions[count-depth-1];
                    } else if (depth+1==count) {
                        ++terminals; ++covered;
                    } else visit(used | (1<<b),depth+1,after);
                    if (capped) return;
                }
            }
        };
        visit(0,0,0);
        std::cout << width << ' ' << nodes << ' ' << prunes << ' ' << covered << ' '
                  << terminals << ' ' << capped << ' ' << smallest_pruned << ' '
                  << completions[count] << '\n';
    }
    return 0;
}
