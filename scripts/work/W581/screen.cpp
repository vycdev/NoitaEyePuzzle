#include "base.hpp"
using U=uint64_t;
struct Query { V raw,code; int r=-1,p=-1; };
V code(const V &v){
    B first[128]={};
    V a;
    for(int j=0;j<(int)v.size();j++){
        if(!first[v[j]])first[v[j]]=j+1;
        a.push_back(first[v[j]]);
    }
    return a;
}
U index14(const B *v){
    B first[128]={};
    U a=0;
    for(int j=0;j<14;j++){
        if(!first[v[j]])first[v[j]]=j+1;
        a=a*16+first[v[j]];
    }
    return a;
}
bool match(const B *v,const V &c){
    B first[128]={};
    for(int j=0;j<(int)c.size();j++){
        if(!first[v[j]])first[v[j]]=j+1;
        if(first[v[j]]!=c[j])return false;
    }
    return true;
}
bool pairs(const B *v,const V &x){
    for(int j=1;j<(int)x.size();j++)
        for(int i=0;i<j;i++)
            if((x[i]==x[j])!=(v[i]==v[j]))return false;
    return true;
}
int main(){
    ifstream f(D+"queries");
    vector<Query> base;
    for(int i=0;i<9000;i++){auto a=readq(f);base.push_back({a,code(a)});}
    vector<vector<Query>> ctr(5);
    for(auto &b:ctr)for(int i=0;i<24;i++){
        int r,p,n;f>>r>>p>>n;
        for(int z=0;z<2;z++){
            auto a=readq(f,n);b.push_back({a,code(a),r,p});
        }
    }
    ofstream out(O+"screen.tsv");
    out<<"book\tmode\tstarts\tmaxDistinct\tEcounts\tN1hits\tplants\tbroken\n";
    for(int rep=0;rep<40;rep++){
        Book book(rep);
        for(int m=0;m<5;m++){
            vector<Query> q(base.begin(),base.begin()+(rep?9:9000));
            if(!rep)q.insert(q.end(),ctr[m].begin(),ctr[m].end());
            unordered_map<U,vector<int>> buckets;
            for(int i=0;i<(int)q.size();i++)buckets[index14(q[i].raw.data())].push_back(i);
            vector<int> hits(q.size());
            array<int,9> maxima={},recheck={};
            long starts=0;
            for(int r=0;r<50;r++){
                auto &a=book.runs[r][m];
                int n=a.size();
                // Stream all starts through the 14-position first-occurrence
                // index. A bucket match needs exact extension to its full width.
                for(int p=0;p+97<=n;p++){
                    auto it=buckets.find(index14(a.data()+p));
                    if(it==buckets.end())continue;
                    for(int i:it->second){
                        auto &t=q[i];
                        if(p+(int)t.raw.size()>n || !match(a.data()+p,t.code))continue;
                        assert(pairs(a.data()+p,t.raw));
                        if(i<9)cout<<"E hit "<<rep<<" "<<m<<" "<<i<<" "<<r<<" "<<p<<endl;
                        if(i<9000 || (t.r==r && t.p==p))hits[i]++;
                    }
                }
                // Independent sliding class-count obstruction, then all pairs.
                for(int i=0;i<9;i++){
                    int k=q[i].raw.size(),counts[128]={},d=0;
                    bool seen[128]={};int need=0;
                    for(B c:q[i].raw)if(!seen[c]){seen[c]=1;need++;}
                    for(int j=0;j<n;j++){
                        d+=!counts[a[j]]++;
                        if(j>=k)d-=!--counts[a[j-k]];
                        if(j+1<k)continue;
                        starts++;
                        maxima[i]=max(maxima[i],d);
                        if(d==need && pairs(a.data()+j+1-k,q[i].raw))recheck[i]++;
                    }
                }
            }
            int ok=0,bad=0;
            for(int i=9000;i<(int)q.size();i++){
                auto &t=q[i];
                bool pass=pairs(book.runs[t.r][m].data()+t.p,t.raw);
                assert(hits[i]==pass && pass==(i%2==0));
                if(i%2)bad+=hits[i];else ok+=hits[i];
            }
            out<<rep<<'\t'<<m<<'\t'<<starts<<'\t';
            for(int v:maxima)out<<v<<',';
            out<<'\t';
            for(int i=0;i<9;i++){assert(hits[i]==recheck[i]);out<<hits[i]<<',';}
            out<<'\t'<<(rep?-1:accumulate(hits.begin()+9,hits.begin()+9000,0))<<'\t'<<ok<<'\t'<<bad<<endl;
        }
    }
    cout<<"seconds "<<elapsed()<<endl;
}
