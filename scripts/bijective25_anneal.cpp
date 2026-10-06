// Blind bijective 25-symbol substitution search. No text, key, or heldout input.
// stdin: seed restarts proposals; 25 unigram counts; 25^4 log weights;
//        body_count; then length and labels for each fitting body.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>

using Key = std::array<int,25>;
using Quad = std::array<int,4>;
struct Gram { Quad labels; int multiplicity; };

int main() {
  try {
    std::uint64_t seed; int restarts, proposals;
    if (!(std::cin >> seed >> restarts >> proposals) || restarts<1 || restarts>128 || proposals<1 || proposals>1000000)
      throw std::runtime_error("invalid search budget");
    std::array<double,25> frequencies;
    for (double& v:frequencies) if (!(std::cin>>v) || !std::isfinite(v) || v<0) throw std::runtime_error("invalid unigram");
    std::vector<double> weights(390625);
    for (double& v:weights) if (!(std::cin>>v) || !std::isfinite(v)) throw std::runtime_error("invalid quadgram");
    int body_count; if (!(std::cin>>body_count)) throw std::runtime_error("missing body count");
    if (body_count<1 || body_count>100) throw std::runtime_error("invalid body count");
    std::map<Quad,int> unique;
    std::array<int,25> counts{};
    for (int b=0;b<body_count;++b) {
      int n; if (!(std::cin>>n)) throw std::runtime_error("missing body length");
      if (n<4 || n>10000) throw std::runtime_error("invalid body length");
      std::vector<int> row(n);
      for (int& x:row) { if (!(std::cin>>x) || x<0 || x>=25) throw std::runtime_error("invalid label"); ++counts[x]; }
      for (int i=0;i+3<n;++i) ++unique[{row[i],row[i+1],row[i+2],row[i+3]}];
    }
    std::vector<Gram> grams;
    std::array<std::vector<int>,25> occurrences;
    for (const auto& item:unique) {
      int index=static_cast<int>(grams.size());
      grams.push_back({item.first,item.second});
      std::array<bool,25> seen{};
      for (int x:item.first) if (!seen[x]) { seen[x]=true; occurrences[x].push_back(index); }
    }
    auto gram_score=[&](int g,const Key& key) {
      const auto& r=grams[g].labels;
      int index=((key[r[0]]*25+key[r[1]])*25+key[r[2]])*25+key[r[3]];
      return weights[index]*grams[g].multiplicity;
    };
    auto full_score=[&](const Key& key) { double sum=0; for (int g=0;g<static_cast<int>(grams.size());++g) sum+=gram_score(g,key); return sum; };
    std::mt19937_64 rng(seed);
    Key frequency_order, label_order, best_key;
    std::iota(frequency_order.begin(),frequency_order.end(),0);
    std::iota(label_order.begin(),label_order.end(),0);
    std::stable_sort(frequency_order.begin(),frequency_order.end(),[&](int a,int b){return frequencies[a]>frequencies[b];});
    std::stable_sort(label_order.begin(),label_order.end(),[&](int a,int b){return counts[a]>counts[b];});
    double global_best=-INFINITY, max_rebase_error=0;
    std::uint64_t differential_checks=0;
    std::vector<int> stamp(grams.size(),0), affected;
    std::vector<double> candidate;
    int epoch=0;
    for (int restart=0;restart<restarts;++restart) {
      Key key;
      if (restart==0) for (int i=0;i<25;++i) key[label_order[i]]=frequency_order[i];
      else {
        std::iota(key.begin(),key.end(),0);
        for (int i=24;i>0;--i) std::swap(key[i],key[rng()%(i+1)]);
      }
      std::vector<double> cached(grams.size());
      for (int g=0;g<static_cast<int>(grams.size());++g) cached[g]=gram_score(g,key);
      double score=std::accumulate(cached.begin(),cached.end(),0.0);
      for (int step=0;step<proposals;++step) {
        int a=rng()%25, b=rng()%24; if (b>=a) ++b;
        affected.clear(); ++epoch;
        for (int x:{a,b}) for (int g:occurrences[x]) if (stamp[g]!=epoch) { stamp[g]=epoch; affected.push_back(g); }
        std::swap(key[a],key[b]);
        double delta=0; candidate.clear();
        for (int g:affected) { double v=gram_score(g,key); candidate.push_back(v); delta+=v-cached[g]; }
        double temperature=20.0*std::pow(0.2/20.0,static_cast<double>(step)/std::max(1,proposals-1));
        double uniform=(rng()>>11)*0x1.0p-53;
        bool accept=delta>=0 || uniform<std::exp(delta/temperature);
        if (accept) {
          score+=delta;
          for (std::size_t i=0;i<affected.size();++i) cached[affected[i]]=candidate[i];
        } else std::swap(key[a],key[b]);
        if (step%4096==0) {
          double exact=full_score(key);
          max_rebase_error=std::max(max_rebase_error,std::abs(exact-score));
          if (std::abs(exact-score)>1e-6) throw std::runtime_error("incremental score drift");
          score=exact; ++differential_checks;
        }
        if (score>global_best+1e-7) {
          double exact=full_score(key);
          if (std::abs(exact-score)>1e-6) throw std::runtime_error("candidate score mismatch");
          score=exact;
          if (exact>global_best) { global_best=exact; best_key=key; }
        }
      }
    }
    std::cout<<std::setprecision(17)<<"{\"status\":\"COMPLETE\",\"key\":[";
    for (int i=0;i<25;++i) std::cout<<(i?",":"")<<best_key[i];
    std::cout<<"],\"score\":"<<full_score(best_key)<<",\"restarts\":"<<restarts
             <<",\"proposals_per_restart\":"<<proposals<<",\"unique_fit_grams\":"<<grams.size()
             <<",\"differential_checks\":"<<differential_checks<<",\"max_rebase_error\":"<<max_rebase_error<<"}\n";
  } catch (const std::exception& e) { std::cerr<<e.what()<<'\n'; return 1; }
}
