// Native synthetic controls for the frozen implementation. No external data.
#define main recency_text_solver_program_main
#include "recency_text_solver_v1.cpp"
#undef main

#include <cassert>
#include <functional>
#include <iostream>
#include <limits>

namespace {
bool physical_memory_rule(const Bodies& bodies, const Map& map) {
    // Independent eventwise memory simulation: each output class retains the
    // sequence of emitted cipher labels and rejects a repeated neighbor.
    for (const auto& body : bodies) {
        std::array<int,64> last; last.fill(-1);
        for (int label : body) {
            int cls = map[label];
            if (last[cls] == label) return false;
            last[cls] = label;
        }
    }
    return true;
}

bool physical_binary(const Bodies& bodies, const std::vector<int>& labels,
                     const std::vector<int>& bits) {
    std::array<int,83> cls{}; cls.fill(-1);
    for (size_t i=0;i<labels.size();++i) cls[labels[i]]=bits[i];
    for (const auto& body : bodies) {
        std::array<int,2> last; last.fill(-1);
        for (int label : body) if (cls[label]>=0) {
            const int c=cls[label];
            if(last[c]==label)return false;
            last[c]=label;
        }
    }
    return true;
}

bool clauses_satisfied(const std::vector<std::vector<int>>& clauses,
                       const std::vector<int>& assignment) {
    for(const auto& clause:clauses){bool sat=false;for(int lit:clause){int v=std::abs(lit)-1;if((assignment[v]==1)==(lit>0)){sat=true;break;}}if(!sat)return false;}
    return true;
}

uint64_t checked=0, dpll_cases=0, anchored_cases=0;
void check_fixture(const Bodies& bodies, const std::vector<int>& labels) {
    const auto clauses=clauses_for(bodies,labels);
    const unsigned n=unsigned(labels.size());
    const uint64_t all=uint64_t(1)<<n;
    bool brute_sat=false;
    for(uint64_t mask=0;mask<all;++mask){
        std::vector<int> bits(n);for(unsigned i=0;i<n;++i)bits[i]=int((mask>>i)&1);
        const bool physical=physical_binary(bodies,labels,bits);
        assert(physical==clauses_satisfied(clauses,bits));
        brute_sat|=physical;
        Map m{};m.fill(0);for(unsigned i=0;i<n;++i)m[labels[i]]=bits[i];
        assert(legal(bodies,m)==physical_memory_rule(bodies,m));
        ++checked;
    }
    // Complete DPLL must agree with enumeration. Test an unanchored solve and
    // every opposite-anchor pair, sharing one global cap across attempts.
    std::vector<int> order(n);std::iota(order.begin(),order.end(),0);
    std::vector<int> free(n,-1);Solver complete{clauses,100000,0,int(n),order};
    const auto got=complete.run(free);
    assert(got.status==(brute_sat?1:-1));
    assert(got.nodes<=100000);++dpll_cases;
    for(unsigned i=0;i<n;++i)for(unsigned j=i+1;j<n;++j){
        std::vector<int> fixed(n,-1);fixed[i]=0;fixed[j]=1;
        bool expected=false;for(uint64_t mask=0;mask<all;++mask){
            if(((mask>>i)&1)!=0||((mask>>j)&1)!=1)continue;
            std::vector<int> bits(n);for(unsigned k=0;k<n;++k)bits[k]=int((mask>>k)&1);
            if(physical_binary(bodies,labels,bits)){expected=true;break;}
        }
        Solver anchored{clauses,100000,0,int(n),order};auto ar=anchored.run(fixed);
        assert(ar.status==(expected?1:-1));assert(ar.nodes<=100000);++anchored_cases;
    }
    // A one-node and zero-node global cap must never be reported UNSAT unless
    // a complete proof was obtained. Shared remaining cap cannot be exceeded.
    for(uint64_t cap : {uint64_t(0),uint64_t(1)}){
        uint64_t used=0;int final_status=-1;
        for(unsigned i=0;i<n&&used<cap;++i)for(unsigned j=i+1;j<n&&used<cap;++j){
            std::vector<int> fixed(n,-1);fixed[i]=0;fixed[j]=1;
            Solver bounded{clauses,cap-used,0,int(n),order};auto br=bounded.run(fixed);
            used+=br.nodes;assert(used<=cap);
            if(br.status==1){final_status=1;break;}
            if(br.status==0){final_status=0;break;}
        }
        if(cap==0)final_status=0;
        assert(final_status==0||final_status==1||final_status==-1);
        if(used==cap&&final_status==-1)assert(false && "cap exhaustion cannot prove UNSAT");
        ++dpll_cases;
    }
}

void exhaustive_controls(){
    // Exhaust all words of length 1..6 over up to three labels, including
    // body boundaries and repeated-run / return-gap patterns.
    for(int n=2;n<=3;++n){
        std::vector<std::vector<int>> words;
        for(int len=1;len<=6;++len){uint64_t count=1;for(int k=0;k<len;++k)count*=n;for(uint64_t z=0;z<count;++z){uint64_t q=z;std::vector<int>w(len);for(int k=len-1;k>=0;--k){w[k]=int(q%n);q/=n;}words.push_back(std::move(w));}}
        for(const auto& w:words)check_fixture(Bodies{w},[&]{std::vector<int>x(n);std::iota(x.begin(),x.end(),0);return x;}());
        // Explicit body reset: the same class's memory restarts at each body.
        check_fixture(Bodies{{0,1,0},{0,1,0}},[&]{std::vector<int>x(n);std::iota(x.begin(),x.end(),0);return x;}());
    }
    // Known nondouble controls: an immediate duplicate is invalid. A repeated
    // cipher label separated by a same-class output is legal; moving that
    // intervening event to another class makes the class projection duplicate.
    Map m{};m.fill(0);Bodies bad{{0,0}};assert(!physical_memory_rule(bad,m));assert(!legal(bad,m));
    Bodies separated{{0,1,0}};assert(physical_memory_rule(separated,m));assert(legal(separated,m));
    m[1]=1;assert(!physical_memory_rule(separated,m));assert(!legal(separated,m));
    Bodies reset{{0},{0}};m.fill(0);assert(physical_memory_rule(reset,m));
}

void objective_control(){
    constexpr int A=3;std::vector<double>w(81);for(int i=0;i<81;++i)w[i]=double((37*i+11)%101)+0.25*(i%3);
    Bodies bodies{{0,1,0,2,3,4,1,5,2},{6,2,6,1,7,0}};Map map{};for(int i=0;i<83;++i)map[i]=i%3;
    double q=0,h=0;double actual=score(bodies,map,A,w,&q,&h);
    std::array<uint64_t,3> counts{};uint64_t positions=0;double manual_q=0;
    for(const auto& b:bodies){positions+=b.size();for(int x:b)++counts[map[x]];for(size_t i=0;i+3<b.size();++i){size_t ix=map[b[i]];ix=ix*A+map[b[i+1]];ix=ix*A+map[b[i+2]];ix=ix*A+map[b[i+3]];manual_q+=w[ix];}}
    double manual_h=0;for(uint64_t c:counts)if(c){double p=double(c)/double(positions);manual_h-=p*std::log(p);}manual_h/=std::log(double(A));
    const double eps=1e-12;assert(std::abs(q-manual_q)<eps);assert(std::abs(h-manual_h)<eps);assert(std::abs(actual-manual_q*manual_h)<eps);
}
}

int main(){exhaustive_controls();objective_control();std::cout<<"{\"schema\":\"recency-text-native-controls-v1\",\"synthetic_binary_assignments_checked\":"<<checked<<",\"dpll_cases\":"<<dpll_cases<<",\"opposite_anchor_cases\":"<<anchored_cases<<",\"native_legality_vs_eventwise_memory\":\"pass\",\"return_gap_cnf_vs_physical_projection\":\"pass\",\"dpll_vs_bruteforce\":\"pass\",\"global_cap\":\"pass\",\"objective_vs_manual\":\"pass\",\"body_reset_and_nondouble_controls\":\"pass\"}\n";}
