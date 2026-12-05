// Independent column-pivot reduction of the complete augmented comparison matrix.
#include <iostream>
#include <map>
#include <string>
#include <vector>

namespace {
int modulo(int value, int field) {
    const int remainder = value % field;
    return remainder < 0 ? remainder + field : remainder;
}

int inverse(int value, int field) {
    for (int i = 1; i < field; ++i) {
        if ((i * value) % field == 1) {
            return i;
        }
    }
    return 0;
}

std::string classify(std::vector<std::vector<int>>& matrix, int width, int glyphs, int field) {
    const int count = static_cast<int>(matrix.size());
    std::vector<int> row_for_column(width, -1);
    int pivot_row = 0;
    for (int col = 0; col < width && pivot_row < count; ++col) {
        int next = pivot_row;
        while (next < count && matrix[next][col] == 0) {
            ++next;
        }
        if (next == count) {
            continue;
        }
        matrix[next].swap(matrix[pivot_row]);
        const int norm = inverse(matrix[pivot_row][col], field);
        for (int i = col; i <= width; ++i) {
            matrix[pivot_row][i] = (matrix[pivot_row][i] * norm) % field;
        }
        for (int r = 0; r < count; ++r) {
            const int factor = matrix[r][col];
            if (r == pivot_row || factor == 0) {
                continue;
            }
            for (int i = col; i <= width; ++i) {
                matrix[r][i] = modulo(matrix[r][i] - factor * matrix[pivot_row][i], field);
            }
        }
        row_for_column[col] = pivot_row;
        ++pivot_row;
    }
    for (int r = pivot_row; r < count; ++r) {
        if (matrix[r][width] != 0) {
            return "inconsistent";
        }
    }
    std::map<std::vector<int>, int> seen;
    for (int col = 0; col < glyphs; ++col) {
        std::vector<int> signature;
        const int r = row_for_column[col];
        for (int free = 0; free < width; ++free) {
            if (row_for_column[free] == -1) {
                signature.push_back(r == -1 ? static_cast<int>(free == col) : modulo(-matrix[r][free], field));
            }
        }
        signature.push_back(r == -1 ? 0 : matrix[r][width]);
        if (!seen.emplace(signature, col).second) {
            return "tie";
        }
    }
    return "open";
}
}  // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int field, count, width, glyphs;
    while (std::cin >> field >> count >> width >> glyphs) {
        std::vector<std::vector<int>> matrix(count, std::vector<int>(width + 1));
        for (auto& row : matrix) {
            int entries;
            std::cin >> entries;
            for (int e = 0; e < entries; ++e) {
                int col, value;
                std::cin >> col >> value;
                row.at(col) = value;
            }
            std::cin >> row[width];
        }
        std::cout << classify(matrix, width, glyphs, field) << '\n';
    }
}
