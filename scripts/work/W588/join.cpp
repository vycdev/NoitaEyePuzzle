// Independent cross-product replay. Each source multiset is permuted by
// swapping a word into the open slot. Compare to leftmost equal rank.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Hit {
    string text;
    int anchor;
};

struct Solver {
    string x,eye;
    int first[64];
    vector<string> ws;
    vector<Hit> hits;
    string prefix;

    void extend(int depth,int anchor) {
        if(depth==int(ws.size())) {
            hits.push_back({prefix,anchor});
            return;
        }
        int j=prefix.size();
        for(int k=depth;k<int(ws.size());k++) {
            if(find(ws.begin()+depth,ws.begin()+k,ws[k])!=ws.begin()+k) continue;
            prefix+=ws[k];
            bool ok=true;
            for(int i=j;i<int(prefix.size());i++)
                if(prefix[first[i]]!=prefix[i]) {ok=false;break;}
            if(ok) {
                int next=ws[k]==eye? j:anchor;
                swap(ws[depth],ws[k]);
                extend(depth+1,next);
                swap(ws[depth],ws[k]);
            }
            prefix.resize(j);
        }
    }

    vector<Hit> run(string wire) {
        x=wire;
        for(int i=0;i<int(x.size());i++) first[i]=x.find(x[i]);
        hits.clear();
        extend(0,-1);
        return move(hits);
    }
};

struct Totals {
    long long local=0, joint=0, anchored=0;
    void print() {cout<<' '<<local<<' '<<joint<<' '<<anchored;}
};

void cross(string x,string y, const vector<Hit>& a,const vector<Hit>& b,
           int len, Totals& sums) {
    sums.local+=1LL*a.size()*b.size();
    if(a.empty() || b.empty()) return;
    vector<pair<int,int>> tests;
    for(int j=0;j<int(y.size());j++) {
        auto i=x.find(y[j]);
        if(i!=string::npos && y.find(y[j])==size_t(j)) tests.emplace_back(i,j);
    }
    for(auto& u:a) for(auto& v:b) {
        bool ok=true;
        for(auto [i,j]:tests) if(u.text[i]!=v.text[j]) {ok=false;break;}
        if(ok) {
            sums.joint++;
            assert(u.anchor>=0 && v.anchor>=0);
            sums.anchored+=x.compare(u.anchor,len,y,v.anchor,len)==0;
        }
    }
}

int main() {
    string eye;
    while(cin>>eye) {
        Solver f[2];
        int n[2]={}, m;
        for(int k=0;k<2;k++) {
            f[k].eye=eye;
            cin>>m;
            f[k].ws.resize(m);
            for(auto& w:f[k].ws) {cin>>w; n[k]+=w.size();}
        }
        array<string,9> rows;
        for(auto& x:rows) cin>>x;
        vector<vector<Hit>> B[9];
        long long counts[2]={}, positions[2]={};
        Totals pairs,joins;
        for(int i=0;i<9;i++) {
            for(int t=0;t+n[1]<=int(rows[i].size());t++) {
                auto b=f[1].run(rows[i].substr(t,n[1]));
                counts[1]+=b.size();
                positions[1]+=!b.empty();
                B[i].push_back(move(b));
            }
        }
        for(int i=0;i<9;i++) {
            for(int s=0;s+n[0]<=int(rows[i].size());s++) {
                auto x=rows[i].substr(s,n[0]);
                auto a=f[0].run(x);
                counts[0]+=a.size();
                positions[0]+=!a.empty();
                if(i==8 || a.empty()) continue;
                int j=i^1;
                for(int t=0;t<int(B[j].size());t++) {
                    if(!B[j][t].empty())
                        cross(x,rows[j].substr(t,n[1]),a,B[j][t],eye.size(),pairs);
                }
                if(s+n[0]==int(rows[i].size()))
                    cross(x,rows[i+1].substr(0,n[1]),a,B[i+1][0],eye.size(),joins);
            }
        }
        cout<<counts[0]<<' '<<positions[0]<<' '<<counts[1]<<' '<<positions[1];
        pairs.print(); joins.print();
        cout<<endl;
    }
}
