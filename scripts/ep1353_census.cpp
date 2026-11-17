// Exact distinct-text census for finite synthetic card puzzles; one worker.
// Pull encryption with symbolic bijective initial names, no language scoring.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Row=array<int,9>;
int main(int argc,char**argv) {
    if(argc!=3)return 2;
    auto start=chrono::steady_clock::now();
    ifstream in(argv[1]);ofstream out(argv[2]);
    int n,a,law,m,b,nf;in>>n>>a>>law>>m>>b>>nf;
    if(n<5||n>9||a<3||a>4)return 3;
    vector<int>bank(a),lens(m);for(int&v:bank)in>>v;for(int&v:lens)in>>v;
    using Text=vector<vector<int>>;
    vector<Text>lang(b,Text(m)),ct(2,Text(m)),crib(nf,Text(m));
    for(auto*collection:{&lang,&ct,&crib})for(auto&t:*collection)for(int j=0;j<m;++j) {
        t[j].resize(lens[j]);for(int&v:t[j])in>>v;
    }
    if(!in)return 4;
    Row id{};iota(id.begin(),id.end(),0);
    vector<vector<Row>>opts(a);opts[0].push_back(id);
    Row p=id;
    do {
        int moved=0,cycles=0;array<bool,9>seen{};
        for(int i=0;i<n;++i) {
            moved+=p[i]!=i;
            if(!seen[i]) {++cycles;int j=i;do {seen[j]=true;j=p[j];}while(!seen[j]);}
        }
        bool good=law==0?(n-cycles==0||n-cycles==2):(law==3||moved<=(law==1?4:8));
        if(good)for(int x=1;x<a;++x) {
            bool ok=true;for(int r:bank)if((p[r]+1)%n==bank[x])ok=false;
            if(ok)opts[x].push_back(p);
        }
    }while(next_permutation(p.begin(),p.begin()+n));
    unsigned long long fact[10];fact[0]=1;for(int i=1;i<=n;++i)fact[i]=fact[i-1]*i;
    vector<vector<unsigned long long>>counts(2,vector<unsigned long long>(b));
    vector<vector<Row>>wq(2,vector<Row>(b));
    vector<vector<vector<Row>>>wk(2,vector<vector<Row>>(b));
    unsigned long long trials=0,allkeys=fact[n];
    for(auto&v:opts)allkeys*=v.size();
    vector<Row>key(a,id);
    for(int ti=0;ti<b;++ti) {
        vector<bool>active(a,false);
        for(auto&row:lang[ti])for(int t=0;t+1<(int)row.size();++t)active[row[t]]=true;
        unsigned long long multiplier=1;
        for(int x=1;x<a;++x)if(!active[x])multiplier*=opts[x].size();
        function<void(int)>visit=[&](int x) {
            if(x<a) {
                if(x==0||!active[x]) {key[x]=opts[x][0];visit(x+1);}
                else for(auto&r:opts[x]) {key[x]=r;visit(x+1);}
                return;
            }
            ++trials;
            for(int kind=0;kind<2;++kind) {
                Row q,inv;q.fill(-1);inv.fill(-1);int used=0;bool ok=true;
                for(int j=0;j<m&&ok;++j) {
                    Row deck=id;
                    for(int t=0;t<lens[j];++t) {
                        int letter=lang[ti][j][t],pos=deck[bank[letter]],glyph=ct[kind][j][t];
                        if((q[pos]!=-1&&q[pos]!=glyph)||(inv[glyph]!=-1&&inv[glyph]!=pos)) {ok=false;break;}
                        if(q[pos]<0)++used;
                        q[pos]=glyph;inv[glyph]=pos;
                        if(t+1<lens[j]) {
                            Row nd=deck;for(int r=0;r<n;++r)nd[r]=deck[(key[letter][r]+1)%n];deck=nd;
                        }
                    }
                }
                if(!ok)continue;
                if(!counts[kind][ti]) {
                    vector<int>remaining;for(int y=0;y<n;++y)if(inv[y]<0)remaining.push_back(y);
                    int ix=0;for(int r=0;r<n;++r)if(q[r]<0)q[r]=remaining[ix++];
                    wq[kind][ti]=q;wk[kind][ti]=key;
                }
                counts[kind][ti]+=multiplier*fact[n-used];
            }
            if((trials&65535)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>285)throw 5;
        };
        try {visit(0);}catch(int v){return v;}
    }
    out<<"{\"status\":\"COMPLETE\",\"all_keys\":"<<allkeys<<",\"row_options\":[";
    for(int x=0;x<a;++x){if(x)out<<',';out<<opts[x].size();}
    out<<"],\"row_tuple_text_trials\":"<<trials<<",\"counts\":[";
    for(int kind=0;kind<2;++kind) {
        if(kind)out<<',';out<<'[';
        for(int f=0;f<nf;++f) {
            if(f)out<<',';unsigned long long keys=0;vector<int>texts;
            for(int ti=0;ti<b;++ti) {
                bool agrees=true;
                for(int j=0;j<m;++j)for(int t=0;t<lens[j];++t)
                    if(crib[f][j][t]>=0&&crib[f][j][t]!=lang[ti][j][t])agrees=false;
                if(agrees&&counts[kind][ti]) {keys+=counts[kind][ti];texts.push_back(ti);}
            }
            out<<"{\"keys\":"<<keys<<",\"texts\":"<<texts.size()<<",\"text_ids\":[";
            for(size_t i=0;i<texts.size();++i){if(i)out<<',';out<<texts[i];}out<<"]}";
        }
        out<<']';
    }
    out<<"],\"witnesses\":[";
    bool comma=false;
    for(int kind=0;kind<2;++kind)for(int ti=0;ti<b;++ti)if(counts[kind][ti]) {
        if(comma)out<<',';comma=true;
        out<<"{\"kind\":"<<kind<<",\"text_id\":"<<ti<<",\"keys\":"<<counts[kind][ti]<<",\"q\":[";
        for(int r=0;r<n;++r){if(r)out<<',';out<<wq[kind][ti][r];}out<<"],\"key\":[";
        for(int x=0;x<a;++x){if(x)out<<',';out<<'[';for(int r=0;r<n;++r){if(r)out<<',';out<<wk[kind][ti][x][r];}out<<']';}
        out<<"]}";
    }
    out<<"],\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
