// Independent two-ended scalar checker. It recomputes the full currently
// resolved output support from the assigned digit intervals at every node.
// Input mode: N B CAP NODE_CAP TIME_MILLISECONDS, then N bodies; for each body
// give token_count followed by token_count triples of decimal digits 0..4.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <set>
#include <sstream>
#include <string>
#include <vector>

struct Token { int d[3]; };
struct Triple { int q0, q1, q2; };
struct Body { std::vector<Token> tokens; };

static const std::array<std::array<int,3>,6> AXES{{
    {{0,1,2}}, {{0,2,1}}, {{1,0,2}}, {{1,2,0}}, {{2,0,1}}, {{2,1,0}}
}};
static const int SIDE[8] = {0,1,0,1,0,1,0,1}; // 0=left, 1=right

struct Outcome {
    bool capped=false, found=false, stopped_for_witness=false;
    std::uint64_t nodes=0, pruned=0, terminals=0, covered=0;
    int min_terminal_support=126;
    std::vector<int> witness_order, witness_axes, witness_support;
    std::set<std::string> terminal_keys;
};

static std::uint64_t completions(int remaining) {
    std::uint64_t fact=1, pow6=1;
    for (int i=2;i<=remaining;i++) fact*=static_cast<std::uint64_t>(i);
    for (int i=0;i<remaining;i++) pow6*=6;
    return fact*pow6;
}

static std::vector<Triple> make_triples(int total_digits, int width) {
    std::vector<Triple> out;
    const int block_digits=3*width;
    for (int g=0; g+block_digits<=total_digits; g+=block_digits)
        for (int j=0;j<width;j++) out.push_back({g+j,g+width+j,g+2*width+j});
    return out;
}

static std::vector<int> decode(const std::vector<int>& digits, int width) {
    std::vector<int> out;
    for (int g=0;g+3*width<=static_cast<int>(digits.size());g+=3*width)
        for (int j=0;j<width;j++)
            out.push_back(25*digits[g+j]+5*digits[g+width+j]+digits[g+2*width+j]);
    return out;
}

static std::vector<int> literal_stream(const std::vector<Body>& bodies,
                                       const std::vector<int>& order,
                                       const std::vector<int>& axes) {
    std::vector<int> stream;
    for (int bi:order) for (const Token& t:bodies[bi].tokens)
        for (int slot:AXES[axes[bi]]) stream.push_back(t.d[slot]);
    return stream;
}

class Search {
public:
    Search(const std::vector<Body>& b, int w, int c, std::uint64_t nc,
           int ms, bool stop_first, bool check_unique)
        : bodies(b), width(w), cap(c), node_cap(nc), time_ms(ms),
          stop_after_witness(stop_first), unique_terminals(check_unique) {
        total_digits=0;
        for (const Body& body:bodies) total_digits+=3*static_cast<int>(body.tokens.size());
        digits.assign(total_digits,-1);
        axis_by_body.assign(bodies.size(),-1);
        used.assign(bodies.size(),false);
        triples=make_triples(total_digits,width);
        total_assignments=completions(static_cast<int>(bodies.size()));
    }

    Outcome run() {
        started=Clock::now();
        visit(0,0,total_digits);
        if (!out.capped && !out.stopped_for_witness && out.covered!=total_assignments)
            throw std::runtime_error("exhaustive coverage count mismatch");
        return out;
    }
    std::uint64_t assignment_count() const { return total_assignments; }
    std::size_t output_count() const { return triples.size(); }

private:
    using Clock=std::chrono::steady_clock;
    const std::vector<Body>& bodies;
    int width,cap,time_ms,total_digits=0;
    std::uint64_t node_cap,total_assignments=0;
    bool stop_after_witness,unique_terminals;
    std::vector<int> digits,axis_by_body,left_path,right_path;
    std::vector<bool> used;
    std::vector<Triple> triples;
    Outcome out;
    Clock::time_point started;

    std::vector<int> recompute_support(int left,int right) const {
        std::array<bool,125> present{};
        for (const Triple& t:triples) {
            auto assigned=[&](int q){return q<left || q>=right;};
            if (assigned(t.q0) && assigned(t.q1) && assigned(t.q2)) {
                if (digits[t.q0]<0 || digits[t.q1]<0 || digits[t.q2]<0)
                    throw std::runtime_error("resolved source digit was never assigned");
                int v=25*digits[t.q0]+5*digits[t.q1]+digits[t.q2];
                present[v]=true;
            }
        }
        std::vector<int> support;
        for (int v=0;v<125;v++) if (present[v]) support.push_back(v);
        return support;
    }

    std::string terminal_key() const {
        std::string key;
        std::vector<int> final_order=left_path;
        final_order.insert(final_order.end(),right_path.rbegin(),right_path.rend());
        for (int bi:final_order) {
            key.push_back(static_cast<char>('0'+bi));
            key.push_back(static_cast<char>('0'+axis_by_body[bi]));
        }
        return key;
    }

    void visit(int depth,int left,int right) {
        if (out.capped || out.stopped_for_witness) return;
        if (out.nodes>=node_cap) { out.capped=true; return; }
        auto now=Clock::now();
        if (std::chrono::duration_cast<std::chrono::milliseconds>(now-started).count()>=time_ms) {
            out.capped=true; return;
        }
        ++out.nodes;
        std::vector<int> support=recompute_support(left,right);
        int used_count=depth;
        if (static_cast<int>(support.size())>cap) {
            ++out.pruned;
            out.covered+=completions(static_cast<int>(bodies.size())-used_count);
            return;
        }
        if (depth==static_cast<int>(bodies.size())) {
            if (left!=right) throw std::runtime_error("terminal intervals do not meet");
            ++out.terminals;
            ++out.covered;
            out.min_terminal_support=std::min(out.min_terminal_support,static_cast<int>(support.size()));
            if (unique_terminals && !out.terminal_keys.insert(terminal_key()).second)
                throw std::runtime_error("duplicate terminal order/axis assignment");
            out.found=true;
            if (out.witness_order.empty()) {
                out.witness_order=left_path;
                out.witness_order.insert(out.witness_order.end(),right_path.rbegin(),right_path.rend());
                out.witness_axes=axis_by_body;
                out.witness_support=support;
                auto replay=decode(literal_stream(bodies,out.witness_order,out.witness_axes),width);
                std::array<bool,125> replay_seen{};
                std::vector<int> replay_support;
                for (int value:replay) replay_seen[value]=true;
                for (int value=0;value<125;value++) if (replay_seen[value]) replay_support.push_back(value);
                if (replay_support!=out.witness_support)
                    throw std::runtime_error("reported whole-body order/axes fail independent full replay");
            }
            if (stop_after_witness) out.stopped_for_witness=true;
            return;
        }
        int side=SIDE[depth];
        for (int bi=0;bi<static_cast<int>(bodies.size());bi++) {
            if (used[bi]) continue;
            for (int ai=0;ai<6;ai++) {
                int digits_for_body=3*static_cast<int>(bodies[bi].tokens.size());
                int start= side==0 ? left : right-digits_for_body;
                int next_left= side==0 ? left+digits_for_body : left;
                int next_right= side==0 ? right : start;
                if (next_left>next_right) throw std::runtime_error("assigned intervals overlap");
                int pos=start;
                for (const Token& token:bodies[bi].tokens)
                    for (int slot:AXES[ai]) digits[pos++]=token.d[slot];
                used[bi]=true; axis_by_body[bi]=ai;
                if (side==0) left_path.push_back(bi); else right_path.push_back(bi);
                visit(depth+1,next_left,next_right);
                if (side==0) left_path.pop_back(); else right_path.pop_back();
                axis_by_body[bi]=-1; used[bi]=false;
                std::fill(digits.begin()+start,digits.begin()+start+digits_for_body,-1);
                if (out.capped || out.stopped_for_witness) return;
            }
        }
    }
};

static std::vector<Body> make_tiny_bodies() {
    const int lens[4]={3,4,5,6};
    std::vector<Body> bodies(4);
    for (int b=0;b<4;b++) for (int i=0;i<lens[b];i++) {
        int value=(17*b+29*i+7*b*i+i*i)%125;
        bodies[b].tokens.push_back({{value/25,(value/5)%5,value%5}});
    }
    return bodies;
}

static std::pair<int,std::uint64_t> brute_min(const std::vector<Body>& bodies,int width) {
    std::vector<int> order(bodies.size()),axes(bodies.size(),0);
    for (int i=0;i<static_cast<int>(bodies.size());i++) order[i]=i;
    int best=126; std::uint64_t terminals=0;
    do {
        std::uint64_t axis_count=1;
        for (std::size_t i=0;i<bodies.size();i++) axis_count*=6;
        for (std::uint64_t code=0;code<axis_count;code++) {
            std::uint64_t x=code;
            for (std::size_t i=0;i<bodies.size();i++) { axes[i]=static_cast<int>(x%6);x/=6; }
            auto stream=literal_stream(bodies,order,axes);
            auto decoded=decode(stream,width);
            std::array<bool,125> seen{};
            int count=0;
            for (int v:decoded) if (!seen[v]) {seen[v]=true;++count;}
            best=std::min(best,count);++terminals;
        }
    } while (std::next_permutation(order.begin(),order.end()));
    return {best,terminals};
}

static bool tail_invariant(const std::vector<Body>& bodies,int width) {
    int n=0; for (const Body& b:bodies) n+=static_cast<int>(b.tokens.size());
    int tail=n%width; if (!tail) return true;
    std::vector<int> order(bodies.size()),axes(bodies.size(),0);
    for (int i=0;i<static_cast<int>(bodies.size());i++) order[i]=i;
    auto changed=bodies;
    // Mutate only token positions at the end of the concatenated stream.
    int remaining=tail;
    for (int oi=static_cast<int>(order.size())-1;oi>=0 && remaining>0;oi--) {
        int bi=order[oi];
        for (int ti=static_cast<int>(changed[bi].tokens.size())-1;ti>=0 && remaining>0;ti--,remaining--)
            for (int d=0;d<3;d++) changed[bi].tokens[ti].d[d]=(changed[bi].tokens[ti].d[d]+1)%5;
    }
    auto a=decode(literal_stream(bodies,order,axes),width);
    auto b=decode(literal_stream(changed,order,axes),width);
    return a==b && a.size()==static_cast<std::size_t>((n/width)*width);
}

static void run_tiny() {
    auto bodies=make_tiny_bodies();
    const int widths[3]={2,5,7};
    std::cout << "{\"mode\":\"tiny\",\"widths\":[";
    for (int wi=0;wi<3;wi++) {
        int w=widths[wi];
        auto brute=brute_min(bodies,w);
        Search all(bodies,w,125,1000000,30000,false,true);
        Outcome exhaustive=all.run();
        Search at(bodies,w,brute.first,1000000,30000,false,false);
        Outcome at_cap=at.run();
        Search below(bodies,w,brute.first-1,1000000,30000,false,false);
        Outcome below_cap=below.run();
        Search limited(bodies,w,brute.first-1,1,30000,false,false);
        Outcome capped=limited.run();
        if (brute.second!=31104 || exhaustive.terminals!=31104 || exhaustive.covered!=31104 ||
            exhaustive.min_terminal_support!=brute.first || exhaustive.terminal_keys.size()!=31104)
            throw std::runtime_error("full traversal differs from scalar brute force/bijection count");
        if (!at_cap.found || at_cap.min_terminal_support!=brute.first || at_cap.covered!=31104)
            throw std::runtime_error("cap-at-minimum semantics failed");
        if (below_cap.found || below_cap.capped || below_cap.covered!=31104)
            throw std::runtime_error("one-below-minimum exclusion/coverage failed");
        if (!capped.capped || capped.covered>=31104)
            throw std::runtime_error("node cap did not return partial UNKNOWN");
        bool tail_ok=(w==2) ? true : tail_invariant(bodies,w);
        if (!tail_ok) throw std::runtime_error("incomplete tail affected complete outputs");
        if (wi) std::cout << ",";
        std::cout << "{\"B\":"<<w<<",\"brute_min\":"<<brute.first
                  <<",\"brute_terminals\":"<<brute.second
                  <<",\"dfs_terminals\":"<<exhaustive.terminals
                  <<",\"unique_terminal_assignments\":"<<exhaustive.terminal_keys.size()
                  <<",\"covered_completions_at_cap125\":"<<exhaustive.covered
                  <<",\"cap_min_status\":\"WITNESS_FOUND\",\"cap_min_covered\":"<<at_cap.covered
                  <<",\"cap_below_status\":\"EXCLUDED\",\"cap_below_covered\":"<<below_cap.covered
                  <<",\"node_cap_status\":\"CAPPED_UNKNOWN\",\"node_cap_covered\":"<<capped.covered
                  <<",\"tail_invariant\":"<<(tail_ok?"true":"false")<<"}";
    }
    std::cout << "]}\n";
}

static void run_input() {
    int n,width,cap,time_ms; std::uint64_t node_cap;
    if (!(std::cin>>n>>width>>cap>>node_cap>>time_ms)) throw std::runtime_error("bad input header");
    if (n<1 || n>8 || width<1 || cap<0 || cap>125) throw std::runtime_error("header outside supported range");
    std::vector<Body> bodies(n);
    for (int b=0;b<n;b++) {
        int len; if (!(std::cin>>len) || len<1) throw std::runtime_error("bad body length");
        for (int i=0;i<len;i++) {
            Token t{};
            for (int d=0;d<3;d++) if (!(std::cin>>t.d[d]) || t.d[d]<0 || t.d[d]>4)
                throw std::runtime_error("bad token digit");
            bodies[b].tokens.push_back(t);
        }
    }
    Search search(bodies,width,cap,node_cap,time_ms,true,false);
    Outcome out=search.run();
    bool complete=!out.capped && !out.stopped_for_witness;
    std::string status=out.capped?"CAPPED_UNKNOWN":(out.found?"WITNESS_FOUND":"EXCLUDED");
    std::cout << "{\"status\":\""<<status<<"\",\"complete\":"<<(complete?"true":"false")
              <<",\"nodes\":"<<out.nodes<<",\"pruned\":"<<out.pruned
              <<",\"terminals\":"<<out.terminals<<",\"covered_completions\":"<<out.covered
              <<",\"total_completions\":"<<search.assignment_count()
              <<",\"complete_outputs\":"<<search.output_count()<<",\"witness_order\":[";
    for (std::size_t i=0;i<out.witness_order.size();i++) {if(i)std::cout<<",";std::cout<<out.witness_order[i];}
    std::cout << "],\"witness_axes\":[";
    for (std::size_t i=0;i<out.witness_axes.size();i++) {if(i)std::cout<<",";std::cout<<out.witness_axes[i];}
    std::cout << "],\"witness_support\":[";
    for (std::size_t i=0;i<out.witness_support.size();i++) {if(i)std::cout<<",";std::cout<<out.witness_support[i];}
    std::cout << "],\"witness_support_size\":"<<out.witness_support.size()<<"}\n";
}

int main(int argc,char**argv) {
    try {
        if (argc>1 && std::string(argv[1])=="tiny") run_tiny();
        else run_input();
    } catch (const std::exception& e) {
        std::cerr<<"audit_checker: "<<e.what()<<"\n"; return 2;
    }
    return 0;
}
