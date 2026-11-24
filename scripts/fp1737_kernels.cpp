// Replay the frozen NumPy operations for the 83-card puzzle on Apple Silicon.
#define ACCELERATE_NEW_LAPACK
#include <Accelerate/Accelerate.h>

#include <arm_neon.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <memory>

namespace {
constexpr int n = 83;
constexpr int cells = n * n;
constexpr double floor_weight = 1e-250;

void multiply(const double* left, const double* right, double* out,
              CBLAS_TRANSPOSE left_order = CblasNoTrans,
              CBLAS_TRANSPOSE right_order = CblasNoTrans) {
    cblas_dgemm(CblasRowMajor, left_order, right_order, n, n, n, 1.0, left, n, right, n, 0.0, out, n);
}

// NumPy uses eight partial sums for a contiguous reduction of length 83.
inline double row_sum(const double* row) {
    std::array<double, 8> sums;
    std::copy_n(row, sums.size(), sums.begin());
    for (int i = 8; i < n - n % 8; i += 8)
        for (int j = 0; j < 8; ++j)
            sums[j] += row[i + j];
    double total = ((sums[0] + sums[1]) + (sums[2] + sums[3])) +
                   ((sums[4] + sums[5]) + (sums[6] + sums[7]));
    for (int i = n - n % 8; i < n; ++i) total += row[i];
    return total;
}

double row_max(const double* row, double minimum) {
    auto largest = vdupq_n_f64(minimum);
    for (int c = 0; c < n - 1; c += 2) largest = vmaxq_f64(largest, vld1q_f64(row + c));
    return std::max(vmaxvq_f64(largest), row[n - 1]);
}

void divide(double* row, double value) {
    const auto divisor = vdupq_n_f64(value);
    for (int c = 0; c < n - 1; c += 2)
        vst1q_f64(row + c, vdivq_f64(vld1q_f64(row + c), divisor));
    row[n - 1] /= value;
}

void normalize_max(double* matrix, double minimum) {
    for (int r = 0; r < n; ++r) {
        double* row = matrix + r * n;
        divide(row, row_max(row, minimum));
    }
}

void project(double* matrix, int iterations) {
    std::array<double, n> totals;
    for (int k = 0; k < iterations; ++k) {
        for (int r = 0; r < n; ++r) {
            double* row = matrix + r * n;
            const double sum = std::max(row_sum(row), floor_weight);
            divide(row, sum);
        }
        // Axis 0 is a strided reduction and retains the order of rows.
        totals.fill(0);
        for (int r = 0; r < n; ++r)
            for (int c = 0; c < n; ++c)
                totals[c] += matrix[r * n + c];
        for (double& sum : totals) sum = std::max(sum, floor_weight);
        for (int r = 0; r < n; ++r)
            for (int c = 0; c < n; ++c)
                matrix[r * n + c] /= totals[c];
    }
}

void emission(const double* source, double* target, int glyph, int seat, bool forward) {
    constexpr double noise = 1e-4;
    const double selected = source[glyph * n + seat];
    std::copy_n(source, cells, target);
    for (int i = 0; i < n; ++i) target[glyph * n + i] *= noise;
    for (int i = 0; i < n; ++i) target[i * n + seat] *= noise;
    target[glyph * n + seat] = selected;
    if (forward) {
        for (int i = 0; i < cells; ++i) target[i] = std::max(target[i], floor_weight);
        project(target, 5);
    } else {
        normalize_max(target, floor_weight);
    }
}

void advance(const double* source, double* target, bool backward) {
    for (int r = 0; r < n; ++r) {
        const double* in = source + r * n;
        double* out = target + r * n;
        if (backward) {
            out[0] = in[n - 1];
            std::copy_n(in, n - 1, out + 1);
        } else {
            std::copy_n(in + 1, n - 1, out);
            out[n - 1] = in[0];
        }
    }
}

void permute_columns(const double* source, double* target, const int* pull) {
    for (int r = 0; r < n; ++r)
        for (int c = 0; c < n; ++c)
            target[r * n + c] = source[r * n + pull[c]];
}
}

extern "C" void fp1737_sinkhorn(const double* source, const double* mask, int iterations, double* out) {
    for (int i = 0; i < cells; ++i) {
        out[i] = std::max(source[i], floor_weight);
        if (mask) out[i] *= mask[i];
    }
    project(out, iterations);
}

extern "C" double fp1737_joint(
        const int* cuts, int messages, const int* letters, const int* glyphs, const int* readers,
        const int* fixed, const int* inverse, const int* unknown,
        const double* moves, const double* reset, double* counts, double* names, bool score_only) {
    const int longest = *std::max_element(cuts, cuts + messages);
    // Both tapes are written before use. Skip value-initializing the full allocation.
    auto forward = std::make_unique_for_overwrite<double[]>(longest * cells);
    auto prior = std::make_unique_for_overwrite<double[]>(longest * cells);
    std::array<double, cells> backward, evidence, weighted, product;
    double loss = 0;
    int used = 0;
    for (int m = 0; m < messages; ++m) {
        const int length = cuts[m];
        loss -= std::log(std::max(reset[glyphs[0] * n + readers[letters[0]]], floor_weight));
        emission(reset, forward.get(), glyphs[0], readers[letters[0]], true);
        for (int t = 1; t < length; ++t) {
            const int letter = letters[t - 1];
            const int* pull = fixed + letter * n;
            const double* before = forward.get() + (t - 1) * cells;
            double* pre = prior.get() + t * cells;
            if (pull[0] >= 0) permute_columns(before, pre, pull);
            else multiply(before, moves + letter * cells, pre, CblasNoTrans, CblasTrans);
            loss -= std::log(std::max(pre[glyphs[t] * n + readers[letters[t]]], floor_weight));
            emission(pre, forward.get() + t * cells, glyphs[t], readers[letters[t]], true);
        }
        if (!score_only) {
            backward.fill(1);
            for (int t = length - 1; t > 0; --t) {
                const int letter = letters[t - 1];
                const double* move = moves + letter * cells;
                emission(backward.data(), evidence.data(), glyphs[t], readers[letters[t]], false);
                if (unknown[letter]) {
                    const double* pre = prior.get() + t * cells;
                    for (int i = 0; i < cells; ++i) product[i] = pre[i] * evidence[i];
                    for (int r = 0; r < n; ++r) {
                        const double sum = std::max(row_sum(product.data() + r * n), floor_weight);
                        for (int c = 0; c < n; ++c) {
                            const int i = r * n + c;
                            weighted[i] = evidence[i] / sum;
                        }
                    }
                    multiply(weighted.data(), forward.get() + (t - 1) * cells,
                             product.data(), CblasTrans, CblasNoTrans);
                    double* tally = counts + letter * cells;
                    for (int i = 0; i < cells; ++i) tally[i] += move[i] * product[i];
                }
                const int* pull = inverse + letter * n;
                if (pull[0] >= 0) permute_columns(evidence.data(), backward.data(), pull);
                else multiply(evidence.data(), move, backward.data());
                normalize_max(backward.data(), floor_weight);
            }
            for (int i = 0; i < cells; ++i) product[i] = forward[i] * backward[i];
            for (int r = 0; r < n; ++r) {
                const double sum = std::max(row_sum(product.data() + r * n), floor_weight);
                for (int c = 0; c < n; ++c) names[r * n + c] += product[r * n + c] / sum;
            }
        }
        letters += length;
        glyphs += length;
        used += length;
    }
    return loss / std::max(1, used);
}

extern "C" void fp1737_upward(
        int size, const int* offsets, const int* labels, const int* children,
        const double* emissions, const double* moves, double* below, double* through) {
    std::copy_n(emissions, size * cells, below);
    for (int i = size - 1; i >= 0; --i) {
        double* here = below + i * cells;
        for (int edge = offsets[i]; edge < offsets[i + 1]; ++edge) {
            const int child = children[edge];
            double* next = through + child * cells;
            if (labels[edge] == 0) advance(below + child * cells, next, true);
            else multiply(below + child * cells, moves + labels[edge] * cells, next);
            normalize_max(next, 1e-200);
            for (int j = 0; j < cells; ++j) here[j] *= next[j];
        }
        normalize_max(here, 1e-200);
    }
}

extern "C" void fp1737_tree_counts(
        int size, const int* offsets, const int* labels, const int* children, const int* unknown,
        const double* below, const double* through, const double* moves, const double* names,
        double* outside, double* counts) {
    std::array<double, cells> whole, exterior, prediction, weighted, product;
    std::copy_n(names, cells, outside);
    for (int i = 0; i < size; ++i) {
        if (offsets[i] == offsets[i + 1]) continue;
        const double* here = below + i * cells;
        const double* out = outside + i * cells;
        for (int j = 0; j < cells; ++j) whole[j] = out[j] * here[j];
        for (int edge = offsets[i]; edge < offsets[i + 1]; ++edge) {
            const int child = children[edge];
            const int letter = labels[edge];
            const double* passed = through + child * cells;
            const double* next = below + child * cells;
            const double* move = moves + letter * cells;
            for (int j = 0; j < cells; ++j) exterior[j] = whole[j] / std::max(passed[j], 1e-200);
            normalize_max(exterior.data(), 1e-200);
            if (letter == 0) advance(exterior.data(), prediction.data(), false);
            else multiply(exterior.data(), move, prediction.data(), CblasNoTrans, CblasTrans);
            double* prediction_norm = outside + child * cells;
            std::copy_n(prediction.data(), cells, prediction_norm);
            normalize_max(prediction_norm, 1e-200);
            if (unknown[letter]) {
                for (int j = 0; j < cells; ++j) product[j] = prediction[j] * next[j];
                for (int r = 0; r < n; ++r) {
                    const double norm = std::max(row_sum(product.data() + r * n), 1e-200);
                    for (int c = 0; c < n; ++c) {
                        const int j = r * n + c;
                        weighted[j] = next[j] / norm;
                    }
                }
                multiply(weighted.data(), exterior.data(), product.data(), CblasTrans, CblasNoTrans);
                double* tally = counts + letter * cells;
                for (int j = 0; j < cells; ++j) tally[j] += product[j] * move[j];
            }
        }
    }
}

// Expand compact CPython JSON using its two-space pretty-printer conventions.
// A null destination measures the exact allocation before the second pass.
extern "C" size_t fp1737_pretty(const char* input, size_t size, char* output) {
    size_t used = 0, depth = 0;
    bool quoted = false, escaped = false;
    auto emit = [&](char next) {
        if (output) output[used] = next;
        ++used;
    };
    auto line = [&]() {
        emit('\n');
        const size_t spaces = 2 * depth;
        if (output && spaces) std::memset(output + used, ' ', spaces);
        used += spaces;
    };
    for (size_t i = 0; i < size; ++i) {
        const char c = input[i];
        if (quoted) {
            emit(c);
            if (escaped) escaped = false;
            else if (c == '\\') escaped = true;
            else if (c == '"') quoted = false;
            continue;
        }
        switch (c) {
            case '"':
                quoted = true;
                emit(c);
                break;
            case '{':
            case '[':
                emit(c);
                if (input[i + 1] == (c == '{' ? '}' : ']')) emit(input[++i]);
                else {
                    ++depth;
                    line();
                }
                break;
            case '}':
            case ']':
                --depth;
                line();
                emit(c);
                break;
            case ',':
                emit(c);
                line();
                break;
            case ':':
                emit(c);
                emit(' ');
                break;
            default:
                emit(c);
        }
    }
    emit('\n');
    return used;
}
