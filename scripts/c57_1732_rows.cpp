// Enumerate root-compatible L1249 rows in the frozen v3 native tie order.
#include <array>
#include <cstdint>

extern "C" int c57_1732_rows(int n, int letter, const int* readers, int alphabet,
                            const uint64_t* domains, int capacity, int* output) {
    bool reader[64] = {};
    for (int x = 0; x < alphabet; ++x) reader[readers[x]] = true;
    const int forbidden = (readers[letter] + n - 1) % n;
    uint64_t required = 0;
    for (int i = 0; i < n; ++i)
        if (!(domains[i] & (1ULL << i))) required |= 1ULL << i;

    int count = 0;
    const auto consider = [&](int size, std::array<int, 4> sites, std::array<int, 4> images) {
        int preimage = forbidden;
        uint64_t changed = 0;
        for (int i = 0; i < size; ++i) {
            if (!(domains[sites[i]] & (1ULL << images[i]))) return;
            changed |= 1ULL << sites[i];
            if (images[i] == forbidden) preimage = sites[i];
        }
        if ((required & ~changed) || reader[preimage]) return;

        if (count < capacity) {
            int* row = output + count * 8;
            for (int i = 0; i < 4; ++i) {
                row[i] = i < size ? sites[i] : n;
                row[i+4] = i < size ? images[i] : n;
            }
        }
        ++count;
    };
    consider(0, {}, {});
    if (letter != 0)
        for (int x = 0; x < n; ++x)
            for (int y = x + 1; y < n; ++y)
                for (int z = y + 1; z < n; ++z) {
                    consider(3, {x,y,z}, {y,z,x});
                    consider(3, {x,y,z}, {z,x,y});
                    for (int t = z + 1; t < n; ++t) {
                        consider(4, {x,y,z,t}, {y,x,t,z});
                        consider(4, {x,y,z,t}, {z,t,x,y});
                        consider(4, {x,y,z,t}, {t,z,y,x});
                    }
                }
    return count;
}

// Score in the native order, including its floating-point addition to the
// identity score. Small differences here can change very large tied blocks.
#include <algorithm>
#include <cmath>

extern "C" void c57_1732_scores(int n, const double* probs, int count,
                               const int* candidates, double* output) {
    double logs[64*64], delta[64*64];
    for (int i = 0; i < n*n; ++i) logs[i] = std::log(std::max(probs[i], 1e-250));
    double base = 0;
    for (int i = 0; i < n; ++i) base += logs[i*n+i];
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j)
            delta[i*n+j] = logs[i*n+j] - logs[i*n+i];
    for (int row = 0; row < count; ++row) {
        double score = base;
        const int* entry = candidates + row*8;
        for (int i = 0; i < 4 && entry[i] < n; ++i) score += delta[entry[i]*n+entry[i+4]];
        output[row] = score;
    }
}
