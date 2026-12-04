// Independent frontier count: join disjoint 5+5, then join a disjoint 4.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <map>
#include <vector>

using Mask = uint32_t;

struct Bounds {
    std::vector<int> minimum, sum;
    std::vector<std::vector<int>> by_label;
    std::vector<Mask> pair_first, pair_second;
    std::vector<Mask> first_four;
    Mask interface_mask = 0;
    uint64_t menu = 0, passed_weights = 0, passed_both = 0;
    std::vector<uint64_t> patterns;
    std::vector<Mask> example, union_labels, intersection_labels;
    std::vector<Mask> fours;
    std::vector<uint8_t> is_five;
    std::vector<uint16_t> joined_pairs, forward_pairs;
    std::vector<uint32_t> joined_splits;
    std::map<uint32_t, uint64_t> histogram;
    uint64_t total_splits = 0, feasible_count = 0;
    Mask must_be_strict = 0, at_least_one_strict = 0;
    std::clock_t deadline;
    bool complete = true;

    uint16_t forward_pair_count(Mask ten) {
        uint16_t &stored = forward_pairs[ten];
        if (stored) return stored - 1;
        const Mask pivot = ten & -ten;
        uint16_t count = 0;
        for (Mask first = (ten - 1) & ten; first; first = (first - 1) & ten) {
            if ((first & pivot) && is_five[first] && is_five[ten ^ first]) ++count;
        }
        stored = count + 1;
        return count;
    }

    void count_splits(Mask selected) {
        if (joined_splits.empty() || (selected & must_be_strict) ||
            (selected & at_least_one_strict) == at_least_one_strict) return;
        uint32_t forward = 0;
        for (Mask foursome : fours) {
            if ((selected & foursome) == foursome) {
                forward += forward_pair_count(selected ^ foursome);
            }
        }
        assert(forward > 0 && forward == joined_splits[selected]);
        ++histogram[forward];
        ++feasible_count;
        total_splits += forward;
    }

    void scan(int next, int remaining, Mask selected) {
        if (!remaining) {
            if ((++menu & 8191) == 0 && std::clock() >= deadline) {
                complete = false;
                return;
            }
            for (size_t j = 0; j < sum.size(); ++j) {
                if (sum[j] < minimum[j]) return;
            }
            ++passed_weights;
            if (!first_four[selected]) return;
            ++passed_both;
            count_splits(selected);
            Mask pattern = 0;
            int index = 0;
            for (Mask symbols = interface_mask; symbols; symbols &= symbols - 1, ++index) {
                if ((symbols & -symbols) & selected) pattern |= Mask{1} << index;
            }
            ++patterns[pattern];
            if (!example[pattern]) {
                example[pattern] = selected;
                intersection_labels[pattern] = selected;
            } else {
                intersection_labels[pattern] &= selected;
            }
            union_labels[pattern] |= selected;
            return;
        }
        for (int label = next; label + remaining <= static_cast<int>(by_label.size()); ++label) {
            const auto &weights = by_label[label];
            for (size_t j = 0; j < sum.size(); ++j) sum[j] += weights[j];
            scan(label + 1, remaining - 1, selected | (Mask{1} << label));
            if (!complete) return;
            for (size_t j = 0; j < sum.size(); ++j) sum[j] -= weights[j];
        }
    }
};

int main(int argc, char **argv) {
    if (argc != 5 && (argc != 6 || std::string(argv[5]) != "multiplicity")) {
        std::cerr << "usage: join checked_menu cpu_seconds receipt utc_from_date_u [multiplicity]\n";
        return 2;
    }
    const bool multiplicity = argc == 6;
    auto start = std::clock();
    std::ifstream in(argv[1]);
    int n, strict, groups, optional, weights, cols, broad, ignored;
    in >> n >> strict >> groups >> optional >> weights >> cols >> broad >> ignored;
    assert(in && n < 128 && optional <= 24 && groups == 3 && strict == 24);
    int s1, s2, s3;
    in >> s1 >> s2 >> s3;
    assert(s1 == 4 && s2 == 5 && s3 == 5);
    std::vector<int> labels(optional), index(n, -1);
    for (int i = 0; i < optional; ++i) {
        in >> labels[i];
        index[labels[i]] = i;
    }
    Bounds check;
    check.deadline = start + std::stod(argv[2]) * CLOCKS_PER_SEC;
    check.by_label.resize(optional);
    check.sum.resize(weights);
    for (int i = 0; i < weights; ++i) {
        int demand;
        in >> demand;
        check.minimum.push_back(demand);
        for (int a = 0; a < n; ++a) {
            int value;
            in >> value;
            if (index[a] >= 0) check.by_label[index[a]].push_back(value);
        }
    }
    auto read_local = [&](int size) {
        Mask result = 0;
        for (int j = 0; j < size; ++j) {
            int a;
            in >> a;
            assert(in && 0 <= a && a < n);
            if (index[a] >= 0) result |= Mask{1} << index[a];
        }
        return result;
    };
    for (int i = 0; i < cols; ++i) {
        int size;
        in >> size;
        Mask local = read_local(size);
        assert(std::popcount(local) <= 1);
        if (size > 1) check.interface_mask |= local;
    }
    assert(std::popcount(check.interface_mask) <= 16);
    std::vector<Mask> fours, fives;
    for (int i = 0; i < broad; ++i) {
        int size;
        in >> size;
        Mask local = read_local(size);
        assert((size == 4 || size == 5) && std::popcount(local) == size);
        (size == 4 ? fours : fives).push_back(local);
    }
    const size_t domain = Mask{1} << optional;
    check.first_four.resize(domain);
    check.pair_first.resize(domain);
    check.pair_second.resize(domain);
    if (multiplicity) {
        check.fours = fours;
        check.is_five.resize(domain);
        for (Mask bag : fives) check.is_five[bag] = 1;
        check.joined_pairs.resize(domain);
        check.forward_pairs.resize(domain);
        check.joined_splits.resize(domain);
        for (int label : {19, 80, 40, 43, 59}) {
            assert(label < n && index[label] >= 0);
            Mask bit = Mask{1} << index[label];
            if (label == 19 || label == 80) check.must_be_strict |= bit;
            else check.at_least_one_strict |= bit;
        }
    }
    std::vector<Mask> pair_unions;
    uint64_t disjoint_pairs = 0, disjoint_joins = 0, unconstrained = 0;
    for (size_t i = 0; i < fives.size(); ++i) {
        for (size_t j = 0; j < i; ++j) {
            if (fives[i] & fives[j]) continue;
            ++disjoint_pairs;
            Mask united = fives[i] | fives[j];
            if (multiplicity) ++check.joined_pairs[united];
            if (!check.pair_first[united]) {
                pair_unions.push_back(united);
                check.pair_first[united] = fives[i];
                check.pair_second[united] = fives[j];
            }
        }
        if (std::clock() >= check.deadline) return 3;
    }
    for (Mask a : fours) {
        for (Mask pair : pair_unions) {
            if (a & pair) continue;
            ++disjoint_joins;
            Mask united = a | pair;
            if (multiplicity) check.joined_splits[united] += check.joined_pairs[pair];
            unconstrained += !check.first_four[united];
            check.first_four[united] = a;
        }
        if (std::clock() >= check.deadline) return 3;
    }
    check.patterns.resize(Mask{1} << std::popcount(check.interface_mask));
    check.example.resize(check.patterns.size());
    check.union_labels.resize(check.patterns.size());
    check.intersection_labels.resize(check.patterns.size());
    check.scan(0, 14, 0);
    if (!check.complete) return 3;
    std::ofstream out(argv[3]);
    out << "{\n  \"utc\":\"" << argv[4] << "\",\n  \"interface_labels\":[";
    bool comma = false;
    for (Mask left = check.interface_mask; left; left &= left - 1) {
        if (comma) out << ',';
        comma = true;
        out << labels[std::countr_zero(left)];
    }
    out << "],\n  \"disjoint_five_pairs\":" << disjoint_pairs
        << ",\n  \"distinct_ten_unions\":" << pair_unions.size()
        << ",\n  \"compatible_four_ten_joins\":" << disjoint_joins
        << ",\n  \"split_pass_ignoring_weights\":" << unconstrained
        << ",\n  \"loose_candidates\":" << check.menu
        << ",\n  \"weight_pass\":" << check.passed_weights
        << ",\n  \"exceptional_pass\":" << check.passed_both << ",\n  \"patterns\":[";
    auto print_mask = [&](Mask mask) {
        out << '[';
        for (bool separator = false; mask; mask &= mask - 1, separator = true) {
            if (separator) out << ',';
            out << labels[std::countr_zero(mask)];
        }
        out << ']';
    };
    comma = false;
    for (size_t p = 0; p < check.patterns.size(); ++p) {
        if (!check.patterns[p]) continue;
        if (comma) out << ',';
        comma = true;
        Mask set = check.example[p], four = check.first_four[set];
        Mask first = check.pair_first[set ^ four], second = check.pair_second[set ^ four];
        out << "\n    {\"mask\":" << p << ",\"count\":" << check.patterns[p] << ",\"bags\":[";
        print_mask(four);
        out << ',';
        print_mask(first);
        out << ',';
        print_mask(second);
        out << "],\"union\":";
        print_mask(check.union_labels[p]);
        out << ",\"intersection\":";
        print_mask(check.intersection_labels[p]);
        out << '}';
    }
    out << "\n  ]";
    if (multiplicity) {
        assert(check.feasible_count == 17140);
        out << ",\n  \"feasible_rosters\":" << check.feasible_count
            << ",\n  \"exceptional_splits\":" << check.total_splits << ",\n  \"histogram\":{";
        comma = false;
        for (auto [splits, rosters] : check.histogram) {
            if (comma) out << ',';
            comma = true;
            out << '\"' << splits << "\":" << rosters;
        }
        out << '}';
    }
    out << ",\n  \"cpu_seconds\":"
        << double(std::clock() - start) / CLOCKS_PER_SEC << "\n}\n";
    std::cout << "independent join: " << check.passed_both << " exceptional sets\n";
}
