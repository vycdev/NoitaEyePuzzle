// Length geometry and literal recurrence counts for known Noita texts.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <random>
#include <string>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using namespace std;
using Text = u32string;
using Count = uint64_t;
using Key = uint64_t;
struct Doc {
    int family, origin;
    vector<vector<int>> lines;
};
struct Window {
    int id, s, t, n;
};
struct Geometry {
    int set, a, b, message, n, m, delta, conflict;
};
struct Pair {
    int set, a, b, reverse, conflict;
};
struct Stats {
    map<int, Count> line;
    map<pair<int, int>, Count> neighbor;
    map<tuple<int, int, int>, Count> whole_gap;
};
struct Hit {
    int doc, origin, start;
    Key digest;
};
struct Sides {
    vector<Hit> left, right;
};
struct Sample {
    vector<Stats> lengths;
    vector<unordered_map<Text, Sides>> repeat;
    vector<unordered_map<Text, Sides>> joint;
    Sample(int windows, int pairs) : lengths(3), repeat(windows*3), joint(pairs*3) {}
};
struct Document {
    Text full;
    vector<int> starts, lengths, letters;
    Key digest = 0;
    int alphabet_letters(int start, int size) const {
        return letters[start+size] - letters[start];
    }
    bool contains_in_unit(int start, int size) const {
        auto it = upper_bound(starts.begin(), starts.end(), start);
        if (it == starts.begin()) return false;
        int k = int(it-starts.begin()) - 1;
        return start+size <= starts[k]+lengths[k];
    }
};
struct Corpus {
    vector<Doc> docs;
    vector<array<Text, 2>> dict;
    vector<Window> windows;
    vector<Geometry> geometry;
    vector<Pair> pairs;
    int families;
};
uint32_t get(ifstream &in) {
    uint32_t n;
    in.read(reinterpret_cast<char*>(&n), sizeof n);
    if (!in) throw runtime_error("truncated corpus");
    return n;
}
Corpus open_corpus(const string &path) {
    ifstream in(path, ios::binary);
    Corpus c;
    if (get(in) != 1478) throw runtime_error("wrong corpus format");
    c.families = get(in);
    c.dict.resize(get(in));
    for (auto &token : c.dict) {
        for (auto &variant : token) {
            variant.resize(get(in));
            for (char32_t &ch : variant) ch = get(in);
        }
    }
    c.docs.resize(get(in));
    for (auto &d : c.docs) {
        d.family = get(in); d.origin = get(in);
        d.lines.resize(get(in));
        for (auto &line : d.lines) {
            line.resize(get(in));
            for (int &w : line) w = get(in);
        }
    }
    c.windows.resize(get(in));
    for (size_t j = 0; j < c.windows.size(); ++j) {
        auto &w = c.windows[j];
        w.id = get(in); w.s = get(in); w.t = get(in); w.n = get(in);
        if (size_t(w.id) != j) throw runtime_error("window IDs out of order");
    }
    c.geometry.resize(get(in));
    for (auto &g : c.geometry) {
        g.set = get(in); g.a = get(in); g.b = get(in); g.message = get(in);
        g.n = get(in); g.m = get(in); g.delta = get(in); g.conflict = get(in);
    }
    c.pairs.resize(get(in));
    for (auto &p : c.pairs) {
        p.set = get(in); p.a = get(in); p.b = get(in); p.reverse = get(in); p.conflict = get(in);
    }
    return c;
}
vector<vector<int>> shuffled(const Doc &d, int kind, mt19937 &rng) {
    auto lines = d.lines;
    if (kind == 1) {
        shuffle(lines.begin(), lines.end(), rng);
    } else if (kind == 2) {
        vector<int> pool;
        for (const auto &line : lines) pool.insert(pool.end(), line.begin(), line.end());
        shuffle(pool.begin(), pool.end(), rng);
        auto cursor = pool.begin();
        for (auto &line : lines) {
            copy_n(cursor, line.size(), line.begin());
            cursor += line.size();
        }
    }
    return lines;
}
Document render(const vector<vector<int>> &lines, const Corpus &c, int mode, bool joined) {
    Document d;
    int cursor = 0;
    for (const auto &line : lines) {
        const int start = cursor;
        int length = 0;
        for (int w : line) {
            const Text &text = c.dict[w][mode == 2];
            if (text.empty()) continue;
            if (mode && length) {
                if (joined) d.full.push_back(U' ');
                ++length;
            }
            if (joined) d.full += text;
            length += text.size();
        }
        if (!length) continue;
        d.starts.push_back(start);
        d.lengths.push_back(length);
        cursor += length + (mode != 0);
        if (joined && mode) d.full.push_back(U' ');
    }
    if (joined) {
        if (mode && !d.full.empty()) d.full.pop_back();
        d.letters.resize(d.full.size()+1);
        Key hash = 14695981039346656037ULL;
        for (size_t k = 0; k < d.full.size(); ++k) {
            char32_t ch = d.full[k];
            d.letters[k+1] = d.letters[k] + (ch != U' ');
            hash = (hash ^ ch) * 1099511628211ULL;
        }
        d.digest = hash;
    }
    return d;
}
void length_stats(Stats &s, const Document &d, int gap, int doc, int mode, ostream *list) {
    const auto &lens = d.lengths;
    for (size_t i = 0; i < lens.size(); ++i) {
        int n = lens[i];
        ++s.line[n];
        if (n >= 23 && n <= 36 && list)
            *list << doc << '\t' << mode << '\t' << d.starts[i] << '\t' << n << '\n';
        if (i+1 < lens.size()) {
            ++s.neighbor[{n,lens[i+1]}];
            ++s.whole_gap[{n,lens[i+1],gap}];
        }
    }
}
template<typename M, typename K>
Count lookup(const M &m, const K &key) {
    auto i = m.find(key);
    return i == m.end() ? 0 : i->second;
}
Count one_unit(int length, const Geometry &g) {
    return max(0, length-max(g.n,g.delta+g.m)+1);
}
pair<int,int> adjacent_units(int left, int right, int sep, const Geometry &g) {
    int lo = max(0,left+sep-g.delta);
    int hi = min(left-g.n,left+sep-g.delta+right-g.m);
    return {lo,hi};
}
pair<Count,Count> placements(const Stats &s, const Geometry &g, int gap) {
    Count whole = lookup(s.whole_gap, make_tuple(g.n,g.m,g.delta-g.n));
    Count separate = 0;
    for (auto [len, occurrences] : s.line)
        separate += occurrences * one_unit(len,g);
    for (auto [sizes, occurrences] : s.neighbor) {
        auto [lo,hi] = adjacent_units(sizes.first,sizes.second,gap,g);
        separate += occurrences * max(hi-lo+1,0);
    }
    return {whole,separate-whole};
}
bool valid(const Document &d, int start, int size) {
    return start >= 0 && start+size <= int(d.full.size()) && d.alphabet_letters(start,size) >= 25;
}
void add_hit(unordered_map<Text, Sides> &index, Text text, int side, Hit hit) {
    auto &s = index[move(text)];
    (side ? s.right : s.left).push_back(hit);
}
vector<pair<int,int>> joint_starts(const Window &a, const Window &b, bool reverse) {
    if (!reverse) return {{a.s,b.s},{a.t,b.t}};
    return {{a.s,b.t},{a.t,b.s}};
}
void anchors(Sample &sample, const Corpus &c, const Doc &doc, const Document &d, int mode, int k) {
    if (d.full.size() < 50) return;
    for (size_t j = 0; j < c.windows.size(); ++j) {
        const auto &w = c.windows[j];
        for (int side = 0; side < 2; ++side) {
            int start = side ? w.t : w.s;
            if (valid(d,start,w.n))
                add_hit(sample.repeat[j*3+mode], d.full.substr(start,w.n), side,
                        {k,doc.origin,start,d.digest});
        }
    }
    for (size_t j = 0; j < c.pairs.size(); ++j) {
        const auto &p = c.pairs[j];
        const auto &a = c.windows[p.a], &b = c.windows[p.b];
        const auto starts = joint_starts(a,b,p.reverse);
        for (int side = 0; side < 2; ++side) {
            auto [s,t] = starts[side];
            if (s+a.n > int(d.full.size()) || t+b.n > int(d.full.size())) continue;
            if (!d.contains_in_unit(s,a.n) || !d.contains_in_unit(t,b.n)) continue;
            Text key = d.full.substr(s,a.n);
            key += d.full.substr(t,b.n); // First length is fixed by this geometry.
            add_hit(sample.joint[j*3+mode],move(key),side,{k,doc.origin,s,d.digest});
        }
    }
}
pair<Count,Count> matches(const unordered_map<Text,Sides> &index, ostream *out,
                          string kind, int item, int mode, int family) {
    Count phrases = 0, pairs = 0;
    vector<const pair<const Text,Sides>*> ordered;
    if (out) {
        for (const auto &v : index) ordered.push_back(&v);
        sort(ordered.begin(),ordered.end(),[](auto *a,auto *b){return a->first < b->first;});
    }
    auto count = [&](const auto &entry) {
        const auto &s = entry.second;
        bool seen = false;
        for (const auto &a : s.left) {
            for (const auto &b : s.right) {
                if (a.doc == b.doc || a.origin == b.origin || a.digest == b.digest) continue;
                ++pairs;
                seen = true;
                if (out) *out << kind << '\t' << family << '\t' << mode << '\t' << item
                              << '\t' << a.doc << '\t' << a.start << '\t'
                              << b.doc << '\t' << b.start << '\n';
            }
        }
        phrases += seen;
    };
    if (out) {
        for (const auto *v : ordered) count(*v);
    } else {
        for (const auto &v : index) count(v);
    }
    return {phrases,pairs};
}
void add_counts(const Stats &src, Stats &dest) {
    for (auto [k,n] : src.line) dest.line[k] += n;
    for (auto [k,n] : src.neighbor) dest.neighbor[k] += n;
    for (auto [k,n] : src.whole_gap) dest.whole_gap[k] += n;
}
void add_index(const unordered_map<Text,Sides> &src, unordered_map<Text,Sides> &dst) {
    for (const auto &[key,s] : src) {
        auto &d = dst[key];
        d.left.insert(d.left.end(),s.left.begin(),s.left.end());
        d.right.insert(d.right.end(),s.right.begin(),s.right.end());
    }
}
void run(const Corpus &c, int kind, int draw, bool length, bool recurrence,
         ostream &metrics, ostream *length_rows, ostream *anchor_rows, ostream *geometry_rows) {
    vector<Sample> samples;
    for (int k = 0; k <= c.families; ++k) samples.emplace_back(c.windows.size(),c.pairs.size());
    vector<mt19937> rng;
    for (int k = 0; k < c.families; ++k) {
        seed_seq seeds{1478,20261119,kind,draw,k};
        rng.emplace_back(seeds);
    }
    for (int k = 0; k < int(c.docs.size()); ++k) {
        const Doc &doc = c.docs[k];
        auto &sample = samples[doc.family];
        // Short single units cannot create an offset or an adjacency and their
        // length is invariant under either shuffle.
        int bound = 0;
        for (const auto &line : doc.lines)
            for (int word : line) bound += max(c.dict[word][0].size(),c.dict[word][1].size())+1;
        bool useful_anchor = recurrence && bound >= 50;
        if (!length && !useful_anchor) continue;
        bool permute = kind && (doc.lines.size() > 1 || useful_anchor);
        auto order = permute ? shuffled(doc,kind,rng[doc.family]) : vector<vector<int>>{};
        const auto &lines = permute ? order : doc.lines;
        for (int mode = 0; mode < 3; ++mode) {
            auto rendered = render(lines,c,mode,useful_anchor);
            if (length) length_stats(sample.lengths[mode],rendered,mode!=0,k,mode,length_rows);
            if (useful_anchor) anchors(sample,c,doc,rendered,mode,k);
        }
    }
    const int last = c.families;
    for (int k = 0; k < last; ++k) {
        for (int mode = 0; mode < 3; ++mode) add_counts(samples[k].lengths[mode],samples[last].lengths[mode]);
        for (size_t j = 0; j < samples[k].repeat.size(); ++j) add_index(samples[k].repeat[j],samples[last].repeat[j]);
        for (size_t j = 0; j < samples[k].joint.size(); ++j) add_index(samples[k].joint[j],samples[last].joint[j]);
    }
    for (int f = 0; f <= last; ++f) {
        auto &s = samples[f];
        for (int mode = 0; mode < 3; ++mode) {
            auto emit = [&](const string &metric, int item, Count n) {
                metrics << kind << '\t' << draw << '\t' << f << '\t' << mode << '\t'
                        << metric << '\t' << item << '\t' << n << '\n';
            };
            auto &stats = s.lengths[mode];
            if (length) {
                for (int n = 23; n <= 36; ++n) emit("length",n,lookup(stats.line,n));
                array<Count,2> whole{}, contained{}, blocked_whole{}, blocked_contained{};
                for (size_t j = 0; j < c.geometry.size(); ++j) {
                    const auto &g = c.geometry[j];
                    auto [a,b] = placements(stats,g,mode!=0);
                    (g.conflict ? blocked_whole : whole)[g.set] += a;
                    (g.conflict ? blocked_contained : contained)[g.set] += b;
                    if (geometry_rows && (a || b))
                        *geometry_rows << f << '\t' << mode << '\t' << j << '\t' << a << '\t' << b << '\n';
                }
                for (int j = 0; j < 2; ++j) {
                    emit("whole",j,whole[j]); emit("contained",j,contained[j]);
                    emit("blocked_whole",j,blocked_whole[j]); emit("blocked_contained",j,blocked_contained[j]);
                }
            }
            if (recurrence) {
                for (size_t j = 0; j < c.windows.size(); ++j) {
                    auto [phrases,pairs] = matches(s.repeat[j*3+mode],anchor_rows,"repeat",j,mode,f);
                    emit("repeat",j,phrases); emit("repeat_doc_pairs",j,pairs);
                }
                array<Count,2> joint{}, blocked{};
                for (size_t j = 0; j < c.pairs.size(); ++j) {
                    auto [phrases,pairs] = matches(s.joint[j*3+mode],anchor_rows,"joint",j,mode,f);
                    (c.pairs[j].conflict ? blocked : joint)[c.pairs[j].set] += phrases;
                    if (geometry_rows && phrases)
                        *geometry_rows << f << '\t' << mode << '\t' << j << '\t' << phrases << '\t' << pairs << '\n';
                }
                for (int j = 0; j < 2; ++j) {
                    emit("joint",j,joint[j]); emit("blocked_joint",j,blocked[j]);
                }
            }
        }
    }
}
int main(int argc, char **argv) {
    if (argc != 4) return 2;
    const string prefix = argv[3], mode = argv[2];
    const auto corpus = open_corpus(argv[1]);
    ofstream metrics(prefix+".tsv");
    if (mode == "length") {
        ofstream rows(prefix+"_rows.tsv"), geom(prefix+"_geometry.tsv");
        run(corpus,0,0,true,false,metrics,&rows,nullptr,&geom);
    } else if (mode == "repeat") {
        ofstream rows(prefix+"_rows.tsv"), geom(prefix+"_geometry.tsv");
        run(corpus,0,0,false,true,metrics,nullptr,&rows,&geom);
    } else if (mode == "null") {
        for (int kind = 1; kind <= 2; ++kind) {
            for (int draw = 0; draw < 200; ++draw) {
                run(corpus,kind,draw,true,true,metrics,nullptr,nullptr,nullptr);
                if (draw % 10 == 9) {
                    metrics.flush();
                    cerr << kind << ' ' << draw+1 << '\n';
                }
            }
        }
    } else return 2;
}
