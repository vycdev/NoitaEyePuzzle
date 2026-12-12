// Canonical rooted first-visit machines. stdin: panel length then integer labels.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
using Mask=__uint128_t;
int pc(Mask z){return __builtin_popcountll(z)+__builtin_popcountll(z>>64);}
Mask bit(int i){return Mask(1)<<i;}
Mask mirror(Mask x){
    Mask y=0;
    for(int j=0;j<83;++j) if(x&bit(j)) y|=bit(82-j);
    return y;
}
int low(int i){return i&-i;}
int idx(int i){return __builtin_ctz(i);}
struct Event{
    int t, prev;
    vector<int> last;
};
struct Stamp{
    uint64_t a=0,b=0,c=0;
    Stamp operator|(Stamp x) const{return {a|x.a,b|x.b,c|x.c};}
    int count(Stamp x) const{
        return __builtin_popcountll(a&x.a)+__builtin_popcountll(b&x.b)+__builtin_popcountll(c&x.c);
    }
    void add(int i){
        if(i<64)a|=1ull<<i;
        else if(i<128)b|=1ull<<(i-64);
        else c|=1ull<<(i-128);
    }
};
struct Catalogue{
    int m, size, limit, next[12]={}, action[192]={}, n;
    bool reverse;
    vector<Event> hits, fresh;
    vector<int> old;
    long long machines=0, stats[84][84]={};
    map<Mask,string> masks;
    int least=84, ret=84;
    string winner, rwin;
    string code(int w){
        string s;
        for(int j=0;j<2*m;++j){
            s+=char('0'+next[j]);
            s+=(w>>j&1)?'B':'F';
        }
        return s;
    }
    // A bit set in w sends the corresponding transition to the back.
    void check(int w,Mask mask){
        int count=pc(mask);
        if(count<ret){ret=count;rwin=code(w);}
        if(count<=limit && !masks.count(mask)){
            masks.emplace(mask,code(w));
            masks.emplace(mirror(mask),code(w^(size*2-1)));
        }
        if(count>least && count>limit){stats[count][83]+=2;return;}
        vector<pair<int,int>> gaps;
        for(auto &e:fresh){
            int b=0;
            for(int j:e.last)b+=w>>action[j]&1;
            int l=int(e.last.size())-b,h=82-b;
            if(!(mask & (bit(h+1)-bit(l))))gaps.push_back({l,h});
        }
        int full=count;
        if(!reverse){
            sort(gaps.begin(),gaps.end(),[](auto a,auto b){return a.second<b.second;});
            int x=-1;
            for(auto g:gaps) if(x<g.first){++full;x=g.second;}
        }else{
            sort(gaps.rbegin(),gaps.rend());
            int x=83;
            for(auto g:gaps) if(x>g.second){++full;x=g.first;}
        }
        stats[count][full]+=2;
        if(full<least){least=full;winner=code(w);}
    }
    void evaluate(){
        ++machines;
        int s=0;
        for(int t=0;t<n;++t){
            int j=2*s+old[t];action[t]=j;s=next[j];
        }
        if(reverse){
            Stamp stamps[12],out[2048];
            for(int t=0;t<n;++t)stamps[action[t]].add(t);
            vector<pair<Stamp,int>> rows;
            for(auto &e:hits){
                Stamp y;
                for(int j:e.last)y.add(j);
                rows.push_back({y,action[e.prev]});
            }
            for(int w=0;w<size;++w){
                if(w)out[w]=out[w-low(w)]|stamps[idx(w)];
                Mask mask=0;
                for(auto &r:rows){
                    int b=out[w].count(r.first);
                    int rank=(w>>r.second&1)?82-b:r.first.count(r.first)-b;
                    mask|=bit(rank);
                }
                check(w,mask);
            }
        }else{
            Mask masks[2048]={};
            int rank[2048];
            for(auto &e:hits){
                int weight[12]={};
                for(int j:e.last)--weight[action[j]];
                weight[action[e.prev]]+=82-int(e.last.size());
                rank[0]=int(e.last.size());
                masks[0]|=bit(rank[0]);
                for(int w=1;w<size;++w){
                    rank[w]=rank[w-low(w)]+weight[idx(w)];
                    masks[w]|=bit(rank[w]);
                }
            }
            for(int w=0;w<size;++w)check(w,masks[w]);
        }
    }
    void grow(int k,int seen){
        if(seen+2*m-k<m)return;
        if(k==2*m){if(seen==m)evaluate();return;}
        if(k>=2*seen)return;
        int j=k^int(reverse);
        for(int x=0;x<min(m,seen+1);++x){
            next[j]=x;
            grow(k+1,max(seen,x+1));
        }
    }
    void run(){
        cin>>n;assert(n>0&&n<=192);
        vector<int> row(n);
        for(auto &x:row)cin>>x;
        map<int,int> last;
        for(int t=0;t<n;++t){
            int a=-1;
            if(reverse){
                for(int j=t-1;j>=0;--j)if(row[j]==row[t]){a=j;break;}
            }else if(last.count(row[t]))a=last.at(row[t]);
            old.push_back(a>=0);
            Event e{t,a,{}};
            if(reverse){
                map<int,int> used;
                for(int j=t-1;j>a;--j)if(!used[row[j]]++)e.last.push_back(j);
            }else for(auto kv:last)if(kv.second>a)e.last.push_back(kv.second);
            (a<0?fresh:hits).push_back(e);
            last[row[t]]=t;
        }
        size=1<<(2*m-1);
        grow(0,1);
        cout<<machines<<" "<<ret<<" "<<least<<" "<<rwin<<" "<<winner<<" "<<masks.size()<<"\n";
        // Full histograms only for return demand <= limit. Others report returns only.
        for(int a=0;a<84;++a){
            long long total=0;
            for(int b=0;b<84;++b){
                total+=stats[a][b];
                if(a<=limit&&stats[a][b])cout<<"H "<<a<<" "<<b<<" "<<stats[a][b]<<"\n";
            }
            if(a>limit&&total)cout<<"H "<<a<<" -1 "<<total<<"\n";
        }
        for(auto &kv:masks)cout<<"M "<<uint64_t(kv.first>>64)<<" "<<uint64_t(kv.first)<<" "<<kv.second<<"\n";
    }
};
int main(int argc,char**argv){
    assert(argc==4);
    Catalogue c;
    c.m=stoi(argv[1]);c.reverse=stoi(argv[2]);c.limit=stoi(argv[3]);
    assert(c.m>=1&&c.m<=6);
    c.run();
}
