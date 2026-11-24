// The archived Sinkhorn normalization with NumPy's two reduction orders.
#include <algorithm>

namespace {
double contiguous_sum(const double* values, int length) {
    double lanes[8];
    std::copy_n(values, 8, lanes);
    int index = 8;
    for (; index + 7 < length; index += 8)
        for (int lane = 0; lane < 8; ++lane)
            lanes[lane] += values[index + lane];
    double sum = ((lanes[0] + lanes[1]) + (lanes[2] + lanes[3])) +
                 ((lanes[4] + lanes[5]) + (lanes[6] + lanes[7]));
    for (; index < length; ++index) sum += values[index];
    return sum;
}

void normalize_contiguous(double* values, int n) {
    for (int i = 0; i < n; ++i) {
        double* row = values + n * i;
        double divisor = std::max(contiguous_sum(row, n), 1e-250);
        for (int j = 0; j < n; ++j) row[j] /= divisor;
    }
}

void normalize_strided(double* values, int n) {
    double sums[43] = {};
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j)
            sums[j] += values[n * i + j];
    for (int j = 0; j < n; ++j) sums[j] = std::max(sums[j], 1e-250);
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j)
            values[n * i + j] /= sums[j];
}
}

extern "C" void mp1711_normalize(double* values, int n, int iterations) {
    for (int iteration = 0; iteration < iterations; ++iteration) {
        normalize_contiguous(values, n);
        normalize_strided(values, n);
    }
}
