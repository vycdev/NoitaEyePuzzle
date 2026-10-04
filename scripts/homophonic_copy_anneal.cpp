// Shared many-to-one homophonic search with one optional shared COPY opcode.
// No language, text, or file parsing. The original homophonic_anneal.cpp is
// preserved; this new source is its copy-aware extension.
// C++17; stdin is whitespace-separated:
//   HOMOPHONIC_COPY_ANNEAL_V1
//   A
//   seed_u64 restarts proposals_per_restart
//   temperature_start temperature_end swap_probability opcode_move_probability
//   A^4 finite nonnegative weights, indexed (((a*A+b)*A+c)*A+d)
//   training_body_count holdout_body_count
//   length labels...  (all training bodies, then all holdout bodies)
// Labels are 0..82. No quad crosses a body boundary. All symbols, including
// unobserved ones, may map to any of A characters; surjectivity is not required.
// The opcode is None or a single shared label. Each opcode occurrence copies
// the most recent preceding non-opcode label's mapped character in THIS body.
// It cannot start a body: there is no initial seed, marker output, or wrap.
// Restarts initialize uniformly over None plus fit-admissible opcode labels.
// Opcode proposals rebuild and fullscore training only. Heldout is transformed
// only for the fit winner; an invalid first-copy reports null heldout scores.
//
// Objective = quad_sum * H/log(A), where H is Shannon entropy of the mapped
// training POSITION counts. Supply e.g. log(quad_count+floor), floor>=1.
// This is a search heuristic, not a likelihood, p-value, or decoding claim.
// Held-out bodies do not affect initialization, moves, acceptance, or selection.
// SplitMix64 and rejection sampling specify the random stream. Floating-point
// libm differences can affect paths across platforms; replay uses the same binary.
// Incremental quad caches and entropy are rebased every 4096 proposals and before
// saving an apparent improvement. Returned scores are recomputed from the map.

#include <algorithm>
#include <array>
#include <charconv>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <limits>
#include <locale>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {
constexpr unsigned CIPHER_LABELS = 83;
constexpr std::uint64_t MAX_POSITIONS = 1000000;
constexpr std::uint64_t MAX_TOTAL_PROPOSALS = 100000000;
constexpr std::uint64_t REBASE_INTERVAL = 4096;
using Map = std::array<unsigned, CIPHER_LABELS>;
using LabelCounts = std::array<std::uint64_t, CIPHER_LABELS>;
using Quad = std::array<unsigned char, 4>;

void require(bool condition, const std::string& reason) {
    if (!condition) throw std::runtime_error(reason);
}

std::string token(const char* field) {
    std::string value;
    require(bool(std::cin >> value), std::string("missing ") + field);
    return value;
}

std::uint64_t integer(const char* field) {
    const std::string value = token(field);
    require(!value.empty() && std::all_of(value.begin(), value.end(), [](char c) {
        return c >= '0' && c <= '9';
    }), std::string("invalid integer: ") + field);
    std::uint64_t answer = 0;
    const auto result = std::from_chars(value.data(), value.data()+value.size(), answer);
    require(result.ec == std::errc() && result.ptr == value.data()+value.size(),
            std::string("integer overflow: ") + field);
    return answer;
}

double real(const char* field) {
    const std::string value = token(field);
    std::size_t used = 0;
    double answer = 0;
    try { answer = std::stod(value, &used); }
    catch (const std::exception&) { throw std::runtime_error(std::string("invalid real: ") + field); }
    require(used == value.size() && std::isfinite(answer), std::string("nonfinite/invalid real: ") + field);
    return answer;
}

struct Random {
    std::uint64_t state;
    std::uint64_t next() {
        std::uint64_t z = (state += UINT64_C(0x9e3779b97f4a7c15));
        z = (z ^ (z >> 30)) * UINT64_C(0xbf58476d1ce4e5b9);
        z = (z ^ (z >> 27)) * UINT64_C(0x94d049bb133111eb);
        return z ^ (z >> 31);
    }
    unsigned bounded(unsigned bound) {
        const std::uint64_t threshold = (std::uint64_t(0)-bound) % bound;
        std::uint64_t value;
        do { value = next(); } while (value < threshold);
        return unsigned(value % bound);
    }
    double unit() { return double(next() >> 11) * 0x1.0p-53; }
};

struct Corpus {
    std::vector<std::vector<unsigned char>> bodies;
    std::vector<Quad> quads;
    LabelCounts counts{};
    std::uint64_t positions = 0;
};

struct Problem {
    unsigned alphabet = 0;
    std::uint64_t seed = 0, restarts = 0, proposals = 0;
    double temperature_start = 0, temperature_end = 0, swap_probability = 0;
    double opcode_move_probability = 0;
    std::vector<double> weights;
    Corpus training, holdout;
};

void read_bodies(Corpus& corpus, unsigned body_count, std::uint64_t& combined_positions) {
    for (unsigned body = 0; body < body_count; ++body) {
        const std::uint64_t length = integer("body length");
        require(length <= MAX_POSITIONS-combined_positions, "combined position cap exceeded");
        combined_positions += length;
        corpus.positions += length;
        std::vector<unsigned char> labels;
        labels.reserve(std::size_t(length));
        for (std::uint64_t i = 0; i < length; ++i) {
            const auto label = integer("cipher label");
            require(label < CIPHER_LABELS, "cipher label outside 0..82");
            labels.push_back(static_cast<unsigned char>(label));
            ++corpus.counts[std::size_t(label)];
        }
        for (std::size_t i = 0; i+3 < labels.size(); ++i)
            corpus.quads.push_back({labels[i], labels[i+1], labels[i+2], labels[i+3]});
        corpus.bodies.push_back(std::move(labels));
    }
}

Problem read_problem() {
    require(token("magic") == "HOMOPHONIC_COPY_ANNEAL_V1", "wrong input magic");
    Problem p;
    const auto alphabet = integer("alphabet size");
    require(alphabet >= 2 && alphabet <= 64, "alphabet size outside 2..64");
    p.alphabet = unsigned(alphabet);
    p.seed = integer("seed");
    p.restarts = integer("restarts");
    p.proposals = integer("proposals per restart");
    require(p.restarts >= 1 && p.restarts <= 256, "restarts outside 1..256");
    require(p.proposals >= 1 && p.proposals <= 10000000, "proposals outside 1..10000000");
    require(p.restarts*p.proposals <= MAX_TOTAL_PROPOSALS, "total proposal cap exceeded");
    p.temperature_start = real("temperature start");
    p.temperature_end = real("temperature end");
    p.swap_probability = real("swap probability");
    p.opcode_move_probability = real("opcode move probability");
    require(p.temperature_end >= 1e-9 && p.temperature_start <= 1e9 &&
            p.temperature_start >= p.temperature_end, "require 1e-9 <= end <= start <= 1e9");
    require(p.swap_probability >= 0 && p.swap_probability <= 1, "swap probability outside 0..1");
    require(p.opcode_move_probability >= 0 && p.opcode_move_probability <= 1,
            "opcode move probability outside 0..1");
    const std::size_t a = p.alphabet;
    const std::size_t table_size = a*a*a*a;
    p.weights.reserve(table_size);
    for (std::size_t i = 0; i < table_size; ++i) {
        const double weight = real("quad weight");
        require(weight >= 0 && weight <= 1000000, "quad weight outside 0..1000000");
        p.weights.push_back(weight);
    }
    const auto training_bodies = integer("training body count");
    const auto holdout_bodies = integer("holdout body count");
    require(training_bodies >= 1 && training_bodies <= 64 && holdout_bodies <= 64,
            "body counts outside training 1..64 / holdout 0..64");
    std::uint64_t combined_positions = 0;
    read_bodies(p.training, unsigned(training_bodies), combined_positions);
    read_bodies(p.holdout, unsigned(holdout_bodies), combined_positions);
    require(!p.training.quads.empty(), "training has no quad windows");
    std::string extra;
    require(!(std::cin >> extra), "trailing input tokens");
    return p;
}

bool transform(const Corpus& original, int opcode, Corpus& answer) {
    require(opcode >= -1 && opcode < int(CIPHER_LABELS), "invalid opcode");
    Corpus out;
    for (const auto& body : original.bodies) {
        if (!body.empty() && int(body.front()) == opcode) return false;
        std::vector<unsigned char> effective;
        effective.reserve(body.size());
        for (const auto label : body) {
            // The first-label guard above makes back() defined even in chains.
            const auto chosen = int(label) == opcode ? effective.back() : label;
            effective.push_back(chosen);
            ++out.counts[chosen];
            ++out.positions;
        }
        for (std::size_t i = 0; i+3 < effective.size(); ++i)
            out.quads.push_back({effective[i], effective[i+1], effective[i+2], effective[i+3]});
        out.bodies.push_back(std::move(effective));
    }
    answer = std::move(out);
    return true;
}

double quad_score(const Quad& q, const Map& map, const Problem& p) {
    std::size_t index = map[q[0]];
    for (unsigned j = 1; j < 4; ++j) index = index*p.alphabet + map[q[j]];
    return p.weights[index];
}

double entropy_term(std::uint64_t count, std::uint64_t positions) {
    if (count == 0 || positions == 0) return 0;
    const double fraction = double(count)/double(positions);
    return -fraction*std::log(fraction);
}

struct Summary {
    double quad_sum = 0, entropy = 0, score = 0;
    std::vector<std::uint64_t> counts;
};

Summary summarize(const Corpus& corpus, const Map& map, const Problem& p,
                  std::vector<double>* cache = nullptr) {
    Summary s;
    s.counts.assign(p.alphabet, 0);
    for (unsigned c = 0; c < CIPHER_LABELS; ++c) s.counts[map[c]] += corpus.counts[c];
    if (cache) cache->resize(corpus.quads.size());
    for (std::size_t i = 0; i < corpus.quads.size(); ++i) {
        const double value = quad_score(corpus.quads[i], map, p);
        s.quad_sum += value;
        if (cache) (*cache)[i] = value;
    }
    for (const auto count : s.counts) s.entropy += entropy_term(count, corpus.positions);
    s.entropy = std::max(0.0, std::min(1.0, s.entropy/std::log(double(p.alphabet))));
    s.score = s.quad_sum*s.entropy;
    return s;
}

struct Best {
    bool present = false;
    Map map{};
    int opcode = -1;
    Summary training;
    std::uint64_t restart = 0, proposal = 0;
};

void consider(Best& best, const Map& map, const Summary& score,
              int opcode, std::uint64_t restart, std::uint64_t proposal) {
    // Equal scores retain the earliest encountered state/restart.
    if (!best.present || score.score > best.training.score) {
        best.present = true;
        best.map = map;
        best.opcode = opcode;
        best.training = score;
        best.restart = restart;
        best.proposal = proposal;
    }
}

using Affected = std::array<std::vector<std::size_t>, CIPHER_LABELS>;

Affected build_affected(const Corpus& corpus) {
    Affected affected;
    for (std::size_t i = 0; i < corpus.quads.size(); ++i) {
        const Quad& q = corpus.quads[i];
        for (unsigned j = 0; j < 4; ++j) {
            bool first = true;
            for (unsigned k = 0; k < j; ++k) if (q[k] == q[j]) first = false;
            if (first) affected[q[j]].push_back(i);
        }
    }
    return affected;
}

struct State {
    Map map;
    int opcode = -1;
    Summary score;
    std::vector<double> cache;
};

struct Move { bool swap; unsigned label, target; };
struct Proposal {
    Move move{};
    unsigned a = 0, b = 0;
    Summary score;
    std::vector<std::size_t> touched;
    std::vector<double> values;
};

// This updater is shared verbatim by search and the literal incremental check.
// It leaves the map in the proposed state; resolve_move either commits caches
// and counts or restores the previous map. The old cache is untouched meanwhile.
void prepare_move(const Problem& p, const Corpus& training, const Affected& affected, State& state,
                  const Move& move, Proposal& proposal) {
    proposal.move = move;
    proposal.a = state.map[move.label];
    proposal.b = move.swap ? state.map[move.target] : move.target;
    proposal.score = state.score;
    proposal.touched.clear();
    proposal.values.clear();
    const unsigned a = proposal.a, b = proposal.b;
    if (a == b) return;
    if (!move.swap) proposal.touched = affected[move.label];
    else {
        const auto& left = affected[move.label];
        const auto& right = affected[move.target];
        std::size_t i = 0, j = 0;
        while (i < left.size() || j < right.size()) {
            if (j == right.size() || (i < left.size() && left[i] < right[j]))
                proposal.touched.push_back(left[i++]);
            else if (i == left.size() || right[j] < left[i])
                proposal.touched.push_back(right[j++]);
            else { proposal.touched.push_back(left[i]); ++i; ++j; }
        }
    }
    state.map[move.label] = b;
    if (move.swap) state.map[move.target] = a;
    double delta = 0;
    for (const auto index : proposal.touched) {
        const double value = quad_score(training.quads[index], state.map, p);
        proposal.values.push_back(value);
        delta += value-state.cache[index];
    }
    const auto old_a = state.score.counts[a], old_b = state.score.counts[b];
    const auto weight_c = training.counts[move.label];
    const auto weight_d = move.swap ? training.counts[move.target] : 0;
    const auto new_a = old_a-weight_c+weight_d;
    const auto new_b = old_b-weight_d+weight_c;
    double entropy = state.score.entropy + (
        entropy_term(new_a, training.positions)+entropy_term(new_b, training.positions)-
        entropy_term(old_a, training.positions)-entropy_term(old_b, training.positions))/
        std::log(double(p.alphabet));
    proposal.score.counts[a] = new_a;
    proposal.score.counts[b] = new_b;
    proposal.score.entropy = std::max(0.0, std::min(1.0, entropy));
    proposal.score.quad_sum = state.score.quad_sum+delta;
    proposal.score.score = proposal.score.quad_sum*proposal.score.entropy;
}

void resolve_move(State& state, const Proposal& proposal, bool commit) {
    if (commit) {
        for (std::size_t i = 0; i < proposal.touched.size(); ++i)
            state.cache[proposal.touched[i]] = proposal.values[i];
        state.score = proposal.score;
    } else {
        state.map[proposal.move.label] = proposal.a;
        if (proposal.move.swap) state.map[proposal.move.target] = proposal.b;
    }
}

struct OpcodeProposal {
    int opcode = -1;
    Corpus training;
    Summary score;
    std::vector<double> cache;
};

OpcodeProposal prepare_opcode(const Problem& p, const State& state, int opcode) {
    OpcodeProposal proposal;
    proposal.opcode = opcode;
    require(transform(p.training, opcode, proposal.training), "fit-admissible opcode proposal failed");
    proposal.score = summarize(proposal.training, state.map, p, &proposal.cache);
    return proposal;
}

void resolve_opcode(State& state, Corpus& training, Affected& affected,
                    OpcodeProposal& proposal, bool commit) {
    if (!commit) return;
    state.opcode = proposal.opcode;
    training = std::move(proposal.training);
    state.cache = std::move(proposal.cache);
    state.score = std::move(proposal.score);
    affected = build_affected(training);
}

struct SearchResult { Best best; std::vector<Best> restarts; };

SearchResult search(const Problem& p) {
    std::array<bool, CIPHER_LABELS> forbidden{};
    for (const auto& body : p.training.bodies) if (!body.empty()) forbidden[body.front()] = true;
    std::vector<int> opcode_choices{-1};
    for (unsigned c = 0; c < CIPHER_LABELS; ++c) if (!forbidden[c]) opcode_choices.push_back(int(c));
    Random rng{p.seed};
    SearchResult answer;
    const double cooling = std::log(p.temperature_end/p.temperature_start);
    Proposal candidate;
    for (std::uint64_t restart = 0; restart < p.restarts; ++restart) {
        State state;
        unsigned opcode_index = rng.bounded(unsigned(opcode_choices.size()));
        state.opcode = opcode_choices[opcode_index];
        for (auto& value : state.map) value = rng.bounded(p.alphabet);
        Corpus training;
        require(transform(p.training, state.opcode, training), "fit-admissible initial opcode failed");
        Affected affected = build_affected(training);
        state.score = summarize(training, state.map, p, &state.cache);
        Best restart_best;
        consider(restart_best, state.map, state.score, state.opcode, restart, 0);
        for (std::uint64_t proposal = 1; proposal <= p.proposals; ++proposal) {
            const double fraction = p.proposals == 1 ? 0 : double(proposal-1)/double(p.proposals-1);
            const double temperature = p.temperature_start*std::exp(cooling*fraction);
            if (rng.unit() < p.opcode_move_probability) {
                unsigned proposed_index = rng.bounded(unsigned(opcode_choices.size()-1));
                if (proposed_index >= opcode_index) ++proposed_index;
                const int proposed_opcode = opcode_choices[proposed_index];
                OpcodeProposal opcode_proposal = prepare_opcode(p, state, proposed_opcode);
                const double gain = opcode_proposal.score.score-state.score.score;
                const bool commit = gain >= 0 || rng.unit() < std::exp(gain/temperature);
                resolve_opcode(state, training, affected, opcode_proposal, commit);
                if (commit) {
                    opcode_index = proposed_index;
                    consider(restart_best, state.map, state.score, state.opcode, restart, proposal);
                }
            } else {
                const bool swap = rng.unit() < p.swap_probability;
                const unsigned c = rng.bounded(CIPHER_LABELS);
                unsigned target;
                if (swap) {
                    target = rng.bounded(CIPHER_LABELS-1);
                    if (target >= c) ++target;
                } else {
                    target = rng.bounded(p.alphabet-1);
                    if (target >= state.map[c]) ++target;
                }
                prepare_move(p, training, affected, state, Move{swap, c, target}, candidate);
                const double gain = candidate.score.score-state.score.score;
                const bool commit = gain >= 0 || rng.unit() < std::exp(gain/temperature);
                resolve_move(state, candidate, commit);
                if (commit && state.score.score >= restart_best.training.score) {
                    state.score = summarize(training, state.map, p, &state.cache);
                    consider(restart_best, state.map, state.score, state.opcode, restart, proposal);
                }
            }
            if (proposal % REBASE_INTERVAL == 0 || proposal == p.proposals) {
                state.score = summarize(training, state.map, p, &state.cache);
                consider(restart_best, state.map, state.score, state.opcode, restart, proposal);
            }
        }
        Corpus best_training;
        require(transform(p.training, restart_best.opcode, best_training), "best fit opcode failed");
        restart_best.training = summarize(best_training, restart_best.map, p);
        consider(answer.best, restart_best.map, restart_best.training, restart_best.opcode, restart, restart_best.proposal);
        answer.restarts.push_back(restart_best);
    }
    return answer;
}

template<class Sequence> void array_json(const Sequence& values) {
    std::cout << '[';
    bool first = true;
    for (const auto value : values) {
        if (!first) std::cout << ',';
        first = false;
        std::cout << value;
    }
    std::cout << ']';
}

void output(const Problem& p, const SearchResult& answer) {
    const Best& best = answer.best;
    Corpus transformed_holdout;
    const bool holdout_valid = transform(p.holdout, best.opcode, transformed_holdout);
    const Summary holdout = holdout_valid ? summarize(transformed_holdout, best.map, p) : Summary{};
    std::cout << std::setprecision(17)
        << "{\"schema\":\"homophonic-copy-anneal-v1\","
        << "\"objective\":\"quad_sum_times_normalized_symbol_entropy\","
        << "\"cipher_labels\":83,\"alphabet_size\":" << p.alphabet << ",\"opcode\":";
    if (best.opcode < 0) std::cout << "null"; else std::cout << best.opcode;
    std::cout << ",\"map\":";
    array_json(best.map);
    std::cout << ",\"train_quad_sum\":" << best.training.quad_sum
        << ",\"train_entropy\":" << best.training.entropy
        << ",\"train_score\":" << best.training.score << ",\"train_counts\":";
    array_json(best.training.counts);
    std::cout << ",\"holdout_valid\":" << (holdout_valid ? "true" : "false");
    if (holdout_valid) {
        std::cout << ",\"holdout_quad_sum\":" << holdout.quad_sum
            << ",\"holdout_entropy\":" << holdout.entropy
            << ",\"holdout_score\":" << holdout.score << ",\"holdout_counts\":";
        array_json(holdout.counts);
    } else std::cout << ",\"holdout_quad_sum\":null,\"holdout_entropy\":null,\"holdout_score\":null,\"holdout_counts\":null";
    std::cout << ",\"train_positions\":" << p.training.positions
        << ",\"holdout_positions\":" << p.holdout.positions
        << ",\"train_windows\":" << p.training.quads.size()
        << ",\"holdout_windows\":" << p.holdout.quads.size()
        << ",\"seed\":" << p.seed << ",\"restarts\":" << p.restarts
        << ",\"proposals_per_restart\":" << p.proposals
        << ",\"opcode_move_probability\":" << p.opcode_move_probability
        << ",\"restart_opcode_initialization\":\"uniform_fit_admissible_choices_including_none\""
        << ",\"proposals_completed\":" << p.restarts*p.proposals
        << ",\"best_restart\":" << best.restart
        << ",\"best_proposal\":" << best.proposal << ",\"restart_results\":[";
    for (std::size_t i = 0; i < answer.restarts.size(); ++i) {
        const Best& r = answer.restarts[i];
        if (i) std::cout << ',';
        std::cout << "{\"restart\":" << r.restart << ",\"opcode\":";
        if (r.opcode < 0) std::cout << "null"; else std::cout << r.opcode;
        std::cout << ",\"map\":";
        array_json(r.map);
        std::cout << ",\"train_quad_sum\":" << r.training.quad_sum
            << ",\"train_entropy\":" << r.training.entropy
            << ",\"train_score\":" << r.training.score << ",\"train_counts\":";
        array_json(r.training.counts);
        std::cout << ",\"best_proposal\":" << r.proposal << '}';
    }
    std::cout << "]}\n";
}

void snapshot_json(const Map& map, const Summary& score) {
    std::cout << "{\"map\":";
    array_json(map);
    std::cout << ",\"quad_sum\":" << score.quad_sum
        << ",\"entropy\":" << score.entropy << ",\"score\":" << score.score << ",\"counts\":";
    array_json(score.counts);
    std::cout << '}';
}

// Fixed independent-oracle fixture: Python must fullscore every snapshot from
// these literal bodies/table/map. No summarize/rebase occurs during the moves.
void incremental_check() {
    Problem p;
    p.alphabet = 3;
    for (unsigned i = 0; i < 81; ++i) p.weights.push_back(double((37*i+11)%101)+0.25*(i%3));
    const std::vector<std::vector<unsigned>> bodies{{0,1,0,2,3,4,1,5,2},{6,2,6,1,7,0}};
    for (const auto& body : bodies) {
        p.training.positions += body.size();
        for (const auto label : body) ++p.training.counts[label];
        for (std::size_t i = 0; i+3 < body.size(); ++i)
            p.training.quads.push_back({static_cast<unsigned char>(body[i]),
                static_cast<unsigned char>(body[i+1]), static_cast<unsigned char>(body[i+2]),
                static_cast<unsigned char>(body[i+3])});
    }
    State state;
    for (unsigned c = 0; c < CIPHER_LABELS; ++c) state.map[c] = c%3;
    state.score = summarize(p.training, state.map, p, &state.cache);
    const Affected affected = build_affected(p.training);
    const std::array<Move, 8> moves{{{false,0,2},{true,1,2},{false,3,1},{true,4,7},
                                    {false,82,2},{true,0,6},{false,1,0},{false,2,2}}};
    const std::array<bool, 8> commits{{true,true,false,true,true,false,true,false}};
    std::cout << std::setprecision(17)
        << "{\"schema\":\"homophonic-anneal-incremental-check-v1\",\"initial\":";
    snapshot_json(state.map, state.score);
    std::cout << ",\"steps\":[";
    Proposal proposal;
    for (std::size_t i = 0; i < moves.size(); ++i) {
        if (i) std::cout << ',';
        prepare_move(p, p.training, affected, state, moves[i], proposal);
        std::cout << "{\"kind\":\"" << (moves[i].swap ? "swap" : "substitution")
            << "\",\"c\":" << moves[i].label << ",\"arg\":" << moves[i].target
            << ",\"commit\":" << (commits[i] ? "true" : "false") << ",\"proposed\":";
        snapshot_json(state.map, proposal.score);
        resolve_move(state, proposal, commits[i]);
        std::cout << ",\"committed\":";
        snapshot_json(state.map, state.score);
        std::cout << '}';
    }
    std::cout << "]}\n";
}

void bodies_json(const std::vector<std::vector<unsigned char>>& bodies) {
    std::cout << '[';
    for (std::size_t i = 0; i < bodies.size(); ++i) {
        if (i) std::cout << ',';
        std::cout << '[';
        for (std::size_t j = 0; j < bodies[i].size(); ++j) {
            if (j) std::cout << ',';
            std::cout << unsigned(bodies[i][j]);
        }
        std::cout << ']';
    }
    std::cout << ']';
}

void copy_transform_check() {
    const std::vector<std::vector<unsigned char>> chains{
        {0,82,82,1,82,2,82,82}, {3,82,4,82}};
    auto invalid_boundary = chains;
    invalid_boundary.push_back({82,6,82});
    const std::vector<std::vector<unsigned char>> later{{6,82,82,5,82}};
    const std::array<int, 6> opcodes{{-1,82,81,0,82,82}};
    std::cout << "{\"schema\":\"homophonic-copy-transform-check-v1\",\"cases\":[";
    for (std::size_t i = 0; i < opcodes.size(); ++i) {
        if (i) std::cout << ',';
        Corpus original, projected;
        original.bodies = i == 4 ? invalid_boundary : i == 5 ? later : chains;
        const bool valid = transform(original, opcodes[i], projected);
        std::cout << "{\"bodies\":";
        bodies_json(original.bodies);
        std::cout << ",\"opcode\":";
        if (opcodes[i] < 0) std::cout << "null"; else std::cout << opcodes[i];
        std::cout << ",\"valid\":" << (valid ? "true" : "false") << ",\"transformed\":";
        if (valid) bodies_json(projected.bodies); else std::cout << "null";
        std::cout << '}';
    }
    std::cout << "]}\n";
}

void copy_snapshot_json(const Map& map, int opcode, const Summary& score) {
    std::cout << "{\"opcode\":";
    if (opcode < 0) std::cout << "null"; else std::cout << opcode;
    std::cout << ",\"map\":";
    array_json(map);
    std::cout << ",\"quad_sum\":" << score.quad_sum
        << ",\"entropy\":" << score.entropy << ",\"score\":" << score.score << ",\"counts\":";
    array_json(score.counts);
    std::cout << '}';
}

void copy_state_check() {
    Problem p;
    p.alphabet = 3;
    for (unsigned i = 0; i < 81; ++i) p.weights.push_back(double((37*i+11)%101)+0.25*(i%3));
    Corpus original;
    original.bodies = {{0,82,82,1,82,2,82,82},{3,82,4,82}};
    require(transform(original, -1, p.training), "literal identity fixture failed");
    State state;
    for (unsigned c = 0; c < CIPHER_LABELS; ++c) state.map[c] = c%3;
    Corpus training = p.training;
    Affected affected = build_affected(training);
    state.score = summarize(training, state.map, p, &state.cache);
    struct Fixture { int kind; unsigned c; int arg; bool commit; };
    const std::array<Fixture, 10> steps{{{0,0,82,true},{1,0,2,true},{2,1,2,false},
        {0,0,-1,true},{2,82,3,true},{0,0,1,true},{1,82,2,true},
        {0,0,82,false},{1,2,0,false},{2,1,0,true}}};
    std::cout << std::setprecision(17)
        << "{\"schema\":\"homophonic-copy-state-check-v1\",\"alphabet_size\":3,\"bodies\":";
    bodies_json(original.bodies);
    std::cout << ",\"initial\":";
    copy_snapshot_json(state.map, state.opcode, state.score);
    std::cout << ",\"steps\":[";
    Proposal map_proposal;
    for (std::size_t i = 0; i < steps.size(); ++i) {
        const auto& step = steps[i];
        if (i) std::cout << ',';
        std::cout << "{\"kind\":\"" << (step.kind == 0 ? "opcode" : step.kind == 1 ? "substitution" : "swap")
            << "\",\"c\":" << step.c << ",\"arg\":";
        if (step.arg < 0) std::cout << "null"; else std::cout << step.arg;
        std::cout << ",\"commit\":" << (step.commit ? "true" : "false") << ",\"proposed\":";
        if (step.kind == 0) {
            OpcodeProposal proposal = prepare_opcode(p, state, step.arg);
            copy_snapshot_json(state.map, proposal.opcode, proposal.score);
            resolve_opcode(state, training, affected, proposal, step.commit);
        } else {
            prepare_move(p, training, affected, state,
                Move{step.kind == 2, step.c, unsigned(step.arg)}, map_proposal);
            copy_snapshot_json(state.map, state.opcode, map_proposal.score);
            resolve_move(state, map_proposal, step.commit);
        }
        std::cout << ",\"committed\":";
        copy_snapshot_json(state.map, state.opcode, state.score);
        std::cout << '}';
    }
    std::cout << "]}\n";
}
} // namespace

int main(int argc, char** argv) {
    try {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::cout.imbue(std::locale::classic());
        if (argc == 2 && std::string(argv[1]) == "--incremental-check") {
            incremental_check();
            return 0;
        }
        if (argc == 2 && std::string(argv[1]) == "--copy-transform-check") {
            copy_transform_check();
            return 0;
        }
        if (argc == 2 && std::string(argv[1]) == "--copy-state-check") {
            copy_state_check();
            return 0;
        }
        require(argc == 1, "only --incremental-check, --copy-transform-check, or --copy-state-check accepted");
        const Problem p = read_problem();
        const SearchResult answer = search(p);
        output(p, answer);
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "homophonic_anneal: " << error.what() << '\n';
        return 2;
    }
}
