// Build from repository root with clang++ -std=c++17 -O3.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
using V=vector<int>;
using Book=vector<vector<string>>;
const string root="generated/work_W610/";
Book readrun(istream& f){
    int n; f>>n; assert(f&&n>0);
    string s;getline(f,s);
    Book b(n);
    for(auto &l:b){
        getline(f,s);istringstream ss(s);
        while(ss>>s) l.push_back(s);
        assert(!l.empty());
    }
    return b;
}
struct Text{
    V v[3],source;
    Text(const Book& b,int d){
        int l=0,k=0,a=0,last=-1,run=0;
        for(auto &line:b){
            ++l;int j=0;
            for(string w:line){
                ++k;++j;
                bool rev=d && ((d<=2?k:d<=4?j:l)&1)==(d&1);
                if(rev)reverse(w.begin(),w.end());
                int local=0,n=w.size();
                for(int i=0;i<n;++i){
                    int c=w[i]-65;
                    assert(0<=c&&c<32);
                    source.push_back(a+(rev?n-i-1:i));
                    run=last==c?run+1:1;
                    local=last==c?local+1:1;
                    v[0].push_back(c+32*(run%2==0));
                    v[1].push_back(c+32*(local%2==0));
                    v[2].push_back(c);
                    last=c;
                }
                a+=n;
            }
        }
    }
};
// Previous-occurrence distances with 0 for a new class. The first six
// distances form a mixed-radix index, equivalent to a first-occurrence code.
V gaps(const V& x){
    int last[83]={};V g;
    for(int i=0;i<int(x.size());++i){
        int &t=last[x[i]];
        g.push_back(t?i+1-t:0);t=i+1;
    }
    return g;
}
int bucket(const int *g){
    int b=0;
    for(int j=1;j<6;++j)b=b*(j+1)+(g[j]<=j?g[j]:0);
    return b;
}
struct Query{
    int id;
    V y,g;
    vector<pair<int,int>> pairs;
    Query(int idx,string s):id(idx){
        for(char c:s)y.push_back(c-33);
        g=gaps(y);
        for(int j=0;j<int(g.size());++j)if(g[j])pairs.emplace_back(j-g[j],j);
        assert(!pairs.empty());
    }
};
using Hits=array<V,3>;
vector<Hits> scan(const Text& t,const vector<Query>& qs){
    vector<Hits> found(qs.size());
    int n=t.v[2].size();
    vector<int> idx[720];
    for(int p=0;p<int(qs.size());++p)idx[bucket(qs[p].g.data())].push_back(p);
    for(int m=0;m<2;++m){
        V g=gaps(t.v[m]);
        for(int a=0;a+6<=n;++a){
            const int* ptr=&g[a];
            for(int p:idx[bucket(ptr)]){
                auto &want=qs[p].g;
                int len=want.size();
                if(a+len>n)continue;
                int j=6;
                while(j<len&&(ptr[j]<=j?ptr[j]:0)==want[j])++j;
                if(j==len)found[p][m].push_back(a);
            }
        }
    }
    // Five planes encode the source. Align two plane slices and mask
    // starts with any different bit. Stop once the intersection is empty.
    int blocks=(n+63)/64;
    vector<array<U,5>> planes(blocks+1);
    for(int i=0;i<n;++i)
        for(int b=0;b<5;++b)
            planes[i/64][b]|=U((t.v[2][i]>>b)&1)<<(i%64);
    auto slice=[&](int i,int b){
        int s=i%64;
        return s?((planes[i/64][b]>>s)|(planes[i/64+1][b]<<(64-s))):planes[i/64][b];
    };
    for(int p=0;p<int(qs.size());++p){
        auto &q=qs[p];
        int end=n-int(q.y.size())+1;
        for(int a=0;a<end;a+=64){
            U ok=end-a>=64?~U(0):(U(1)<<(end-a))-1;
            for(auto [i,j]:q.pairs){
                for(int b=0;b<5;++b)ok&=~(slice(a+i,b)^slice(a+j,b));
                if(!ok)break;
            }
            while(ok){
                found[p][2].push_back(a+__builtin_ctzll(ok));
                ok&=ok-1;
            }
        }
    }
    return found;
}
struct Best{
    int len=-1,r=-1,a=-1,i=-1;
};
// Independent all-pair replay in increasing later position. No index.
V replay(const V& x,const V& y,bool homo,Best &best,int r){
    vector<pair<int,int>> tests;
    for(int j=1;j<int(y.size());++j)
        for(int i=0;i<j;++i)if(!homo||y[i]==y[j])tests.emplace_back(i,j);
    V hits;
    for(int a=0;a+int(y.size())<=int(x.size());++a){
        int len=y.size(),first=-1;
        for(auto [i,j]:tests)if((x[a+i]==x[a+j])!=(y[i]==y[j])){
            len=j;first=i;break;
        }
        if(first==-1)hits.push_back(a);
        else if(len>best.len)best={len,r,a,first};
    }
    return hits;
}
#ifndef W610_LIBRARY
int main(){
    auto start=chrono::steady_clock::now();
    ifstream packets(root+"packets"),books(root+"books"),alt(root+"alt"),plants(root+"plants");
    vector<Query> queries;
    for(int p=0;p<900;++p){string s; packets>>s;queries.emplace_back(p,s);}
    vector<Book> real;
    for(int r=0;r<100;++r)real.push_back(readrun(books));
    for(int c=0;c<24;++c){
        int h,r,d,m,a,i,j;string y,z;
        plants>>h>>r>>d>>m>>a>>i>>j>>y>>z;assert(plants);
        Text t(real[50*h+r],d);
        vector<Query> qs={Query(0,y),Query(1,z)};
        auto f=scan(t,qs);
        for(int b:{m,2})for(int p:{0,1}){
            Best best;
            assert(replay(t.v[b],qs[p].y,b==2,best,r)==f[p][b]);
            assert(count(f[p][b].begin(),f[p][b].end(),a)==1-p);
        }
        assert(t.v[2][a+i]!=t.v[2][a+j]&&z[i]==z[j]);
    }
    cerr<<"24 plants and collisions passed\n";
    ofstream hits(root+"hits"),miss(root+"miss"),wires(root+"transforms",ios::binary);
    vector<Query> eye(queries.begin(),queries.begin()+9);
    for(int trial=-1;trial<=99;++trial){
        auto &qs=trial==0?queries:eye;
        for(int h=0;h<2;++h){
            Best best[7][9][3];
            for(int r=0;r<50;++r){
                Book b=trial==0?real[50*h+r]:readrun(trial<0?alt:cin);
                for(int d=0;d<=6;++d){
                    Text t(b,d);
                    if(!trial)for(auto &v:t.v)for(int c:v)wires.put(char(c));
                    auto f=scan(t,qs);
                    for(int p=0;p<int(qs.size());++p)for(int m=0;m<3;++m){
                        if(trial<=0&&p<9)
                            assert(replay(t.v[m],qs[p].y,m==2,best[d][p][m],r)==f[p][m]);
                        for(int a:f[p][m])hits<<trial<<' '<<p/9<<' '<<h<<' '<<d<<' '<<m<<' '<<p%9<<' '<<r+1<<' '<<a<<'\n';
                    }
                }
            }
            if(trial<=0)for(int d=0;d<7;++d)for(int p=0;p<9;++p)for(int m=0;m<3;++m){
                Best a=best[d][p][m];
                miss<<trial<<' '<<h<<' '<<d<<' '<<m<<' '<<p<<' '<<a.r+1<<' '<<a.a<<' '<<a.i<<' '<<a.len<<'\n';
            }
        }
        if(trial%10==0||trial<0||trial==99){
            miss.flush();hits.flush();wires.flush();
            cerr<<trial<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"s\n";
        }
    }
}

#endif
