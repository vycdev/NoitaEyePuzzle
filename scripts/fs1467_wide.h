// Exact union of supported card positions during one composition pass.
#pragma once

#include <array>
#include <cstdint>

class CompositionUnion {
public:
    using Mask = uint32_t;

    CompositionUnion(const Mask* rows, int cards, Mask full, uint64_t& lookups)
        : rows_(rows), cards_(cards), full_(full), lookups_(lookups) {}

    int chunks() const { return (cards_ + 3) / 4; }

    Mask operator()(Mask selected) {
        if (__builtin_popcount(selected) <= chunks()) {
            Mask result = 0;
            for (; selected; selected &= selected - 1) {
                result |= rows_[__builtin_ctz(selected)];
                if (result == full_) break;
            }
            return result;
        }
        if (!built_) build();
        ++lookups_;
        Mask result = 0;
        int group = 0;
        for (; selected; selected >>= 4, ++group) {
            result |= table_[group][selected & 15u];
        }
        return result;
    }

private:
    void build() {
        for (int group = 0; group < chunks(); ++group) {
            auto& masks = table_[group];
            masks[0] = 0;
            const int start = group * 4;
            const int end = cards_ - start < 4 ? cards_ - start : 4;
            for (int bit = 0; bit < end; ++bit) {
                const Mask row = rows_[start + bit];
                const int high = 1 << bit;
                for (int low = 0; low < high; ++low) masks[high | low] = row | masks[low];
            }
        }
        built_ = true;
    }

    const Mask* rows_;
    int cards_;
    Mask full_;
    uint64_t& lookups_;
    bool built_ = false;
    std::array<std::array<Mask, 16>, 8> table_;
};
