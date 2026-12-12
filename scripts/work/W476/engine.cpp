// Precalculate assignment orbits once. Return inclusive counts via indicator vectors.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <map>
#include <vector>
using namespace std;
using P = array<int,9>;
using Row = array<int,3>;
static vector<Row> rows;
static vector<vector<int>> edges;
static vector<int> samples[4];

extern "C" int prepare(const int* frames) {
    P p{0,1,2,3,4,5,6,7,8};
    map<vector<int>,int> lookup;
    do {
        Row ids{};
        for(int d=0;d<3;d++){
            vector<int> e;
            int k=0;
            for(int i=0;i<9;i++) for(int j=i+1;j<9;j++,k++)
                if(frames[3*p[i]+d]==frames[3*p[j]+d]) e.push_back(k);
            auto it=lookup.emplace(e,int(edges.size()));
            if(it.second) edges.push_back(e);
            ids[d]=it.first->second;
        }
        bool side=true, fork=true, blocks=p[8]==8;
        for(int i=0;i<9;i++){
            side &= (i%2==p[i]%2);
            fork &= ((i<3)==(p[i]<3));
            if(i%2) blocks &= p[i]==p[i-1]+1;
        }
        int k=rows.size();
        if(side) samples[1].push_back(k);
        if(side&&fork) samples[2].push_back(k);
        if(side&&blocks) samples[3].push_back(k);
        rows.push_back(ids);
    } while(next_permutation(p.begin(),p.end()));
    if(rows.size()!=362880||samples[1].size()!=2880||samples[2].size()!=72||samples[3].size()!=24) return -1;
    return edges.size();
}

extern "C" void evaluate(const double* ds,int n,double* out,int* tails) {
    vector<double> scores(edges.size(),1e30);
    for(int h=0;h<n;h++) {
        const double* x=ds+36*h;
        double total=0;
        for(int i=0;i<36;i++) total+=x[i];
        for(int i=0;i<int(edges.size());i++) {
            double same=0;
            for(auto k:edges[i]) same+=x[k];
            const double a=edges[i].size();
            scores[i]=min(scores[i],(total-same)/(36-a)-same/a);
        }
    }
    for(int d=0;d<3;d++) out[d]=scores[rows.front()[d]];
    double threshold=max({out[0],out[1],out[2]})-1e-12;
    vector<int> hit;
    for(double x:scores) hit.push_back(x>=threshold);
    auto test=[&](Row r){return hit[r[0]]|hit[r[1]]|hit[r[2]];};
    tails[0]=0;
    for(auto r:rows) tails[0]+=test(r);
    for(int i=1;i<4;i++){
        tails[i]=0;
        for(auto j:samples[i]) tails[i]+=test(rows[j]);
    }
}
