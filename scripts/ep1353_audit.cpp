// Independent push-decoding enumerator: explicitly visit every COMPLETE key.
// It does not infer names, factor terminal rows, or share the pull-census code.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using Perm=array<int,6>;
int main(int argc,char**argv) {
    if(argc!=3)return 2;
    auto start=chrono::steady_clock::now();
    ifstream in(argv[1]);ofstream out(argv[2]);int n,a,law,m,b,nf;in>>n>>a>>law>>m>>b>>nf;
    if(n<5||n>6)return 3;
    vector<int>bank(a),lens(m);for(int&x:bank)in>>x;for(int&x:lens)in>>x;
    using Text=vector<vector<int>>;
    vector<Text>lang(b,Text(m)),ct(2,Text(m)),crib(nf,Text(m));
    for(auto*collection:{&lang,&ct,&crib})for(auto&t:*collection)for(int j=0;j<m;++j) {
        t[j].resize(lens[j]);for(int&v:t[j])in>>v;
    }
    Perm id{};iota(id.begin(),id.end(),0);vector<vector<Perm>>opts(a);opts[0].push_back(id);Perm p=id;
    do {
        int support=0,rank=0;array<bool,6>seen{};
        for(int i=0;i<n;++i) {
            support+=p[i]!=i;
            if(!seen[i]){int j=i,size=0;while(!seen[j]){seen[j]=true;++size;j=p[j];}rank+=size-1;}
        }
        bool good=law==0?(rank==0||rank==2):(law==3||support<=(law==1?4:8));
        if(good)for(int x=1;x<a;++x) {
            bool legal=true;for(int r:bank)legal&=(p[r]+1)%n!=bank[x];
            if(legal)opts[x].push_back(p);
        }
    }while(next_permutation(p.begin(),p.begin()+n));
    array<int,6>lookup;lookup.fill(-1);for(int x=0;x<a;++x)lookup[bank[x]]=x;
    vector<vector<unsigned long long>>counts(2,vector<unsigned long long>(nf));
    vector<vector<set<int>>>texts(2,vector<set<int>>(nf));
    vector<Perm>key(a),push(a);unsigned long long keys=0;Perm q=id;
    do {
        Perm reset{};for(int r=0;r<n;++r)reset[q[r]]=r;
        function<void(int)>visit=[&](int x) {
            if(x<a) {
                for(auto&p:opts[x]){key[x]=p;for(int r=0;r<n;++r)push[x][(p[r]+1)%n]=r;visit(x+1);}return;
            }
            ++keys;
            for(int kind=0;kind<2;++kind) {
                unsigned mask=(1u<<b)-1;
                for(int j=0;j<m&&mask;++j) {
                    Perm pos=reset;
                    for(int t=0;t<lens[j]&&mask;++t) {
                        int v=lookup[pos[ct[kind][j][t]]];
                        if(v<0){mask=0;break;}
                        for(int ti=0;ti<b;++ti)if(lang[ti][j][t]!=v)mask&=~(1u<<ti);
                        for(int y=0;y<n;++y)pos[y]=push[v][pos[y]];
                    }
                }
                if(!mask)continue;
                for(int ti=0;ti<b;++ti)if(mask&(1u<<ti))for(int f=0;f<nf;++f) {
                    bool ok=true;for(int j=0;j<m;++j)for(int t=0;t<lens[j];++t)
                        if(crib[f][j][t]>=0&&crib[f][j][t]!=lang[ti][j][t])ok=false;
                    if(ok){++counts[kind][f];texts[kind][f].insert(ti);}
                }
            }
        };
        visit(0);
        if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>285)return 4;
    }while(next_permutation(q.begin(),q.begin()+n));
    out<<"{\"all_keys\":"<<keys<<",\"counts\":[";
    for(int kind=0;kind<2;++kind) {
        if(kind)out<<',';out<<'[';for(int f=0;f<nf;++f) {
            if(f)out<<',';out<<"{\"keys\":"<<counts[kind][f]<<",\"texts\":"<<texts[kind][f].size()<<",\"text_ids\":[";
            bool comma=false;for(int ti:texts[kind][f]){if(comma)out<<',';comma=true;out<<ti;}out<<"]}";
        }out<<']';
    }
    out<<"],\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
