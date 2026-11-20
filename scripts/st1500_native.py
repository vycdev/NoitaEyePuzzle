"""Build the single-threaded clause shuffler for the pinned CaDiCaL extension."""
from pathlib import Path
import subprocess
import sys

SOURCE = r"""
#include <algorithm>
#include <cstdint>
#include <numeric>
#include <random>
#include <vector>

using Number = std::uint32_t;
using Literal = std::int32_t;
using Generator = std::mt19937_64;

static std::uint64_t below(Generator& gen, std::uint64_t bound) {
    const auto threshold = (std::uint64_t(0) - bound) % bound;
    std::uint64_t value;
    do { value = gen(); } while (value < threshold);
    return value % bound;
}

template<class Item>
static void shuffle(Item* data, std::size_t count, Generator& gen) {
    for (auto size = count; size > 1; --size)
        std::swap(data[size - 1], data[below(gen, size)]);
}

extern "C" void load_seeded(
    void (*add)(void*, int), void* solver, std::uint64_t seed,
    const Number* ends, const Literal* literals, Number clauses,
    Number* mapping, Number variables
) {
    Generator gen(seed);
    std::iota(mapping + 1, mapping + variables + 1, Number(1));
    shuffle(mapping + 1, variables, gen);

    std::vector<Number> indices(clauses);
    std::iota(indices.begin(), indices.end(), Number(0));
    shuffle(indices.data(), indices.size(), gen);

    std::vector<Literal> clause;
    for (const Number index : indices) {
        clause.clear();
        for (Number offset = ends[index]; offset < ends[index + 1]; ++offset) {
            const Literal literal = literals[offset];
            const auto variable = static_cast<Literal>(mapping[std::abs(literal)]);
            clause.push_back(literal > 0 ? variable : -variable);
        }
        shuffle(clause.data(), clause.size(), gen);
        for (const auto literal : clause)
            add(solver, literal);
        add(solver, 0);
    }
}
"""


def compile_helper(directory):
    path = Path(directory) / "clause_shuffle.cpp"
    lib = path.with_suffix(".dylib")
    path.write_text(SOURCE)
    subprocess.run(["clang++", "-O3", "-std=c++17", "-dynamiclib", str(path), "-o", str(lib)],
                   check=True, timeout=90)
    return lib


if __name__ == "__main__":
    compile_helper(sys.argv[1])
