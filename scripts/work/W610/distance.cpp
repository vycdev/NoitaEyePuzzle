// Anonymous necessary erasures. Two independent computations over every placement.
#include <bitset>
#include <map>
#include <random>
#define W610_LIBRARY
#include "scan.cpp"
using Mask=uint32_t;
using Sets=vector<Mask>;
using Groups=vector<V>;
Groups groups(const V& y){
    map<int,V> index;
    for(int j=0;j<int(y.size());++j)index[y[j]].push_back(j);
    Groups result;
    for(auto &p:index)if(p.second.size()>1)result.push_back(p.second);
    return result;
}
int required(const Mask* s,const Groups& g){
    int total=0;
    for(auto &a:g){
        if(a.size()==2){total+=!(s[a[0]]&s[a[1]]);continue;}
        // m[b] marks letters available at least b+1 times so far.
        Mask m[6]={};
        int k=0;
        for(int i:a){
            assert(k<6);
            Mask add=s[i];
            for(int j=k;j>0;--j)m[j]|=m[j-1]&add;
            m[0]|=add;++k;
        }
        while(!m[k-1]){--k;++total;}
    }
    return total;
}
// Replay by exhaustive deletions, in increasing order of size.
int erase_count(const Mask* s,const Groups& g){
    int count=0;
    for(auto& a:g){
        int n=a.size();
        for(int e=0;e<n;++e){
            bool ok=false;
            for(int b=0;b<(1<<n);++b){
                if(__builtin_popcount(b)!=e)continue;
                Mask shared=~Mask(0);
                for(int j=0;j<n;++j)if(!(b>>j&1))shared&=s[a[j]];
                if(shared){ok=true;break;}
            }
            if(ok){count+=e;break;}
        }
    }
    return count;
}
int frequency(const Mask* s,const Groups& g){
    int total=0;
    for(auto &a:g){
        int cnt[32]={},top=0;
        for(int i:a)
            for(Mask set=s[i];set;set&=set-1)
                top=max(top,++cnt[__builtin_ctz(set)]);
        total+=int(a.size())-top;
    }
    return total;
}
struct Record{
    int best=999,r=0,a=0;
    long long n=0,hits=0;
    void add(int v,int run,int off){
        ++n;
        if(v<best){best=v;r=run;a=off;hits=0;}
        hits+=v==best;
    }
};
#ifndef W610_DISTANCE_LIBRARY
int main(){
    auto start=chrono::steady_clock::now();
    ifstream packets(root+"packets"),books(root+"books");
    vector<Query> queries;
    for(int p=0;p<9;++p){string s; packets>>s;queries.emplace_back(p,s);}
    mt19937 gen(610);
    for(int i=0;i<10000;++i){
        Sets x;V y;
        for(int j=0;j<12;++j){
            x.push_back(1+gen()%31);
            y.push_back(j<6?gen()%3:3+gen()%3);
        }
        auto g=groups(y);
        assert(required(x.data(),g)==erase_count(x.data(),g));
        assert(required(x.data(),g)==frequency(x.data(),g));
    }
    ofstream out("results/work/W610/distance.tsv");
    out<<"lang\tdirection\tpanel\twindows\tmin\tties\truno\tstart\n";
    for(int h=0;h<2;++h){
        Record rec[9][9];
        for(int r=1;r<=50;++r){
            Book b=readrun(books);
            Sets mirror,bag;
            for(auto& l:b)for(auto& w:l){
                Mask all=0;
                for(char c:w)all|=1u<<(c-65);
                for(int i=0;i<int(w.size());++i){
                    mirror.push_back((1u<<(w[i]-65))|(1u<<(w[w.size()-1-i]-65)));
                    bag.push_back(all);
                }
            }
            for(int d=0;d<9;++d){
                Sets s;
                if(d<7){
                    Text t(b,d);
                    for(int c:t.v[2])s.push_back(1u<<c);
                }else s=d==7?mirror:bag;
                for(int p=0;p<9;++p){
                    auto &q=queries[p];auto g=groups(q.y);
                    for(int a=0;a+q.y.size()<=s.size();++a){
                        int v=required(&s[a],g);
                        assert(v==frequency(&s[a],g));
                        rec[d][p].add(v,r,a);
                    }
                }
            }
        }
        for(int d=0;d<9;++d)for(int p=0;p<9;++p){
            auto u=rec[d][p];
            out<<h<<'\t'<<d<<'\t'<<p<<'\t'<<u.n<<'\t'<<u.best<<'\t'<<u.hits<<'\t'<<u.r<<'\t'<<u.a<<'\n';
        }
        cerr<<"distance "<<h<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"s\n";
    }
}

#endif
