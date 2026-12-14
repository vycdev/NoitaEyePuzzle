#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
using Row=vector<int>;
using Packet=vector<Row>;
using Keys=array<array<int,144>,16>;
array<bool,83> ok{};

Keys keys(string v) {
    Keys k;
    string u="BADMGICK";
    for(int id=0;id<16;++id) {
        for(int t=0;t<144;++t) {
            int i=id&4?t/18:t%8;
            int j=id&4?t%18:t/8;
            if (id&8) j=17-j;
            int base=id&2?-32:64;
            int p=(u[i]-base)*(v[j]-base);
            k[id][t]=((id&1?-p:p)%83+83)%83;
        }
    }
    return k;
}

int score(const Packet &rows,const Keys &k,int begin,int end) {
    int best=0;
    for (int j=begin;j<end;++j) for (auto &row:rows) {
        int run=0,prev=66,t=0;
        for (int x:row) {
            int d=(166+x-prev-k[j][t++])%83;
            run=ok[d]?run+1:0;
            best=max(best,run);
            prev=x;
        }
    }
    return best;
}

int main(int argc,char **argv) {
    string v="EFHJLNOPQRSTUVWXYZ";
    Keys k=keys(v);
    if(argc>1 && string(argv[1])=="count") {
        int n;
        Row lens(9);
        for (auto &x:lens) cin>>x;
        while(cin>>n) {
            Row text(n);
            for (auto &x:text) cin>>x;
            for (auto &a:k) {
                int hist[136]={};
                for(int start=0;start<n;++start) {
                    int t=0;
                    while(t<135 && t+start<n && (text[t+start]+a[t])%83) ++t;
                    ++hist[t];
                }
                for (int length:lens)
                    cout<<accumulate(hist+length,hist+136,0)<<' ';
            }
            cout<<'\n';
        }
        return 0;
    }
    int x;
    for(int i=0;i<45;++i) {cin>>x; ok[x]=true;}
    unsigned long long seed;
    while(cin>>seed) {
        mt19937_64 gen(seed);
        Packet rows(9);
        for (auto &row:rows) {
            int length; cin>>length;
            row.resize(length);
            for (int &y:row) cin>>y;
        }
        int f=score(rows,k,0,8),r=score(rows,k,8,16);
        int n=0,s=0,topN=0,topV=0;
        for (int i=0;i<199;++i) {
            Packet sh=rows;
            for (auto &row:sh) {
                do {
                    shuffle(row.begin(),row.end(),gen);
                } while(row[0]==66 || adjacent_find(row.begin(),row.end())!=row.end());
            }
            int u=score(sh,k,0,16);
            string w=v; shuffle(w.begin(),w.end(),gen);
            int b=score(rows,keys(w),0,8);
            n+=u>=max(f,r); s+=b>=f;
            topN=max(topN,u); topV=max(topV,b);
        }
        cout<<f<<' '<<r<<' '<<n<<' '<<s<<' '<<topN<<' '<<topV<<'\n';
    }
}
