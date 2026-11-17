// Independent full-key enumeration for six-card practice puzzles.
// Decode every initial naming and row pair; do not infer or count completions.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Perm=array<int,6>;
bool legal(const Perm&p,const vector<int>&rs,int letter,int law) {
    for(int r:rs)if((p[r]+1)%6==rs[letter])return false;
    if(law==1) {
        int k=0;for(int i=0;i<6;++i)k+=p[i]!=i;return k<=4;
    }
    int cycles=0;array<bool,6>seen{};
    for(int i=0;i<6;++i)if(!seen[i]) {
        ++cycles;int j=i;while(!seen[j]) {seen[j]=true;j=p[j];}
    }
    return cycles==6||cycles==4;
}
int main(int argc,char**argv) {
    if(argc!=3)return 2;
    auto start=chrono::steady_clock::now();
    ifstream f(argv[1]);ofstream out(argv[2]);int n,a,law,m,choices,nf;
    f>>n>>a>>law>>m>>choices>>nf;if(n!=6||a!=3)return 3;
    vector<int>rs(a),lens(m);for(int&x:rs)f>>x;for(int&x:lens)f>>x;
    vector<vector<vector<int>>>lang(choices,vector<vector<int>>(m));
    for(auto&t:lang)for(int b=0;b<m;++b){t[b].resize(lens[b]);for(int&x:t[b])f>>x;}
    vector<vector<vector<int>>>ct(2,vector<vector<int>>(m));
    for(auto&t:ct)for(int b=0;b<m;++b){t[b].resize(lens[b]);for(int&x:t[b])f>>x;}
    vector<vector<vector<int>>>crib(nf,vector<vector<int>>(m));
    for(auto&t:crib)for(int b=0;b<m;++b){t[b].resize(lens[b]);for(int&x:t[b])f>>x;}
    Perm id; iota(id.begin(),id.end(),0);vector<Perm>r1,r2;
    Perm p=id;
    do{if(legal(p,rs,1,law))r1.push_back(p);if(legal(p,rs,2,law))r2.push_back(p);}
    while(next_permutation(p.begin(),p.end()));
    array<int,6>lookup;lookup.fill(-1);for(int x=0;x<a;++x)lookup[rs[x]]=x;
    vector<vector<unsigned long long>>counts(2,vector<unsigned long long>(nf));
    unsigned long long keys=0;Perm q=id;
    do {
        for(auto&t1:r1)for(auto&t2:r2) {
            ++keys;array<Perm,3>key{id,t1,t2},push;
            for(int x=0;x<a;++x)for(int r=0;r<n;++r)push[x][(key[x][r]+1)%n]=r;
            Perm reset;for(int r=0;r<n;++r)reset[q[r]]=r;
            for(int kind=0;kind<2;++kind) {
                vector<vector<int>>decoded(m);bool ok=true;
                for(int b=0;b<m&&ok;++b) {
                    Perm positions=reset;
                    for(int y:ct[kind][b]) {
                        int x=lookup[positions[y]];if(x<0){ok=false;break;}
                        decoded[b].push_back(x);
                        for(int&v:positions)v=push[x][v];
                    }
                }
                if(!ok||find(lang.begin(),lang.end(),decoded)==lang.end())continue;
                for(int k=0;k<nf;++k) {
                    bool matches=true;
                    for(int b=0;b<m;++b)for(int i=0;i<lens[b];++i)
                        if(crib[k][b][i]>=0&&crib[k][b][i]!=decoded[b][i])matches=false;
                    counts[kind][k]+=matches;
                }
            }
        }
        if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>290)return 4;
    }while(next_permutation(q.begin(),q.end()));
    out<<"{\"all_keys\":"<<keys<<",\"counts\":[";
    for(int kind=0;kind<2;++kind) {
        if(kind)out<<',';out<<'[';
        for(int k=0;k<nf;++k){if(k)out<<',';out<<counts[kind][k];}out<<']';
    }
    out<<"],\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
