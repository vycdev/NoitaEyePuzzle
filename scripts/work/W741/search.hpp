// I/O, budget, and independent physical check common to both traversals.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
#include <unordered_set>
#include <bitset>
using namespace std;
using Panel = vector<int>;
using Packet = vector<Panel>;
using Mask = __uint128_t;
inline Mask bit(int i) {return Mask(1)<<i;}
inline int countbits(Mask m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
inline int first(Mask m){assert(m);return uint64_t(m)? __builtin_ctzll(m) : 64+__builtin_ctzll(m>>64);}
struct Cap {};
struct Stats {
    long long nodes=0, ext=0, fail=0, bound=0, leaves=0;
    int passed=0, depth=0;
};
struct Search {
    struct StateKey {
        Mask bank, speeds;
        int j,t;
        bool operator==(const StateKey &v) const {
            return bank==v.bank && speeds==v.speeds && j==v.j && t==v.t;
        }
    };
    struct Hash {
        size_t operator()(const StateKey &v) const{
            uint64_t a=v.bank ^ (v.bank>>48) ^ (v.speeds*0xbadf00d112233445ULL)
                           ^ (v.speeds>>64) ^ (uint64_t(v.j)<<48) ^ (uint64_t(v.t)<<32);
            a=(a^(a>>30))*0xbf58476d1ce4e5b9ULL;
            a=(a^(a>>27))*0x94d049bb133111ebULL;
            return a^(a>>31);
        }
    };
    unordered_set<StateKey,Hash> seen;
    bool again(int j,int t,Mask T,Mask speeds){
#ifdef MEMO
        if(seen.size()>=300000)seen.clear();
        return !seen.insert({T,speeds,j,t}).second;
#else
        (void)j;(void)t;(void)T;(void)speeds;
        return false;
#endif
    }
    Packet hint;
    int guide(int p,int t){return hint.empty()?0:hint[p][t?t-1:0];}
    int n,A,h,permitted;
    long long cap;
    Panel deck;
    Packet packets,steps;
    vector<int> group;
    Stats s;
    long long total=0;
    void tick(bool completion=false){
        if(total>=cap || (!(total&1023) && clock() >= 1500.0*CLOCKS_PER_SEC)) throw Cap();
        total++; s.nodes++; s.ext+=completion;
    }
    void verify(Mask bank){
        assert(countbits(bank)==A && (bank&bit(h)) && !(bank>>n));
        for(int p:group){
            auto live=deck;
            bool sep=true;
            int prev=0;
            for(int t=0;t<int(packets[p].size());t++){
                int r=int(find(live.begin(),live.end(),packets[p][t])-live.begin());
                assert(r<n && (bank&bit(r)));
                int d=steps[p][t];
                assert(d>0 && d<n && (!t || r==h || prev==d));
                assert(!(sep && r==h));
                for(int x=0;x<n;x++) if(bank&bit(x)) assert(!(bank&bit((x+d)%n)));
                rotate(live.begin(),live.begin()+d,live.end());
                prev=d; sep=(r==h);
            }
        }
        s.passed++;
    }
    void report(){
        cout<<"["<<s.passed<<","<<s.nodes<<","<<s.ext<<","<<s.leaves<<","<<s.depth
            <<","<<s.fail<<","<<s.bound<<"]";
        s={};
    }
#ifdef AHEAD
    struct First {
        Mask readers,steps,nearby,differences;
#ifdef PAIRS
        array<Mask,9> support{};
#endif
    };
    vector<vector<First>> options;
    void initial_words(){
        options.assign(packets.size(),{});
        for(int p:group)for(int d=1;d<n;d++){
            auto live=deck;
            First a{bit(h),bit(d)|bit(n-d),0,0};
            bool valid=true;
            for(int c:packets[p]){
                int r=int(find(live.begin(),live.end(),c)-live.begin());
                if(r==h)break;
                if((bit((r+d)%n)|bit((r+n-d)%n))&a.readers){valid=false;break;}
                a.readers|=bit(r);
                rotate(live.begin(),live.begin()+d,live.end());
            }
            if(!valid || countbits(a.readers)>A)continue;
            for(Mask sites=a.readers;sites;sites&=sites-1){
                int r=first(sites);
                a.nearby|=bit((r+n-d)%n)|bit((r+d)%n);
                a.differences|=(a.readers>>r)|((a.readers&(bit(r)-1))<<(n-r));
            }
            options[p].push_back(a);
        }
#ifdef PAIRS
        assert(group.size()<=9);
        for(int p:group)for(auto &a:options[p])for(int q:group)if(q!=p){
            int k=0;
            for(const auto &b:options[q]){
                if(!(a.differences&b.steps) && !(b.differences&a.steps)
                        && !(a.nearby&b.readers) && !(b.nearby&a.readers)
                        && countbits(a.readers|b.readers)<=A)a.support[q]|=bit(k);
                k++;
            }
        }
#endif
    }
    bool ahead(int j,Mask T,Mask bad,Mask ds,Mask banned){
#ifdef PAIRS
        array<Mask,9> choices{};
        for(int i=j+1;i<int(group.size());i++){
            int p=group[i],index=0;
            for(const auto &a:options[p]){
                if(!(a.readers&bad) && !(a.steps&banned) && !(a.nearby&T) &&
                        !(a.differences&ds) && countbits(a.readers|T)<=A)choices[p]|=bit(index);
                index++;
            }
            if(!choices[p])return false;
        }
        bool change=true;
        while(change){
            change=false;
            for(int i=j+1;i<int(group.size());i++){
                int p=group[i];
                for(Mask m=choices[p];m;m&=m-1){
                    int index=first(m);
                    for(int t=j+1;t<int(group.size());t++){
                        int q=group[t];
                        if(p!=q && !(options[p][index].support[q]&choices[q])){
                            choices[p]^=bit(index);
                            if(!choices[p])return false;
                            change=true;
                            break;
                        }
                    }
                }
            }
        }
#else
        for(int i=j+1;i<int(group.size());i++){
            bool viable=false;
            for(const auto &a:options[group[i]]){
                if((a.readers&bad)||(a.steps&banned)||(a.nearby&T)||(a.differences&ds))continue;
                if(countbits(a.readers|T)>A)continue;
                viable=true;break;
            }
            if(!viable)return false;
        }
#endif
        return true;
    }
#endif
    virtual bool solve()=0;
    virtual void prepare()=0;
    bool run(){
        int k;
        if(!(cin>>n>>A>>k>>cap>>permitted)) return false;
        assert(n>2 && n<=83 && 2<=A && A<=n && k>0);
        deck.resize(n);
        for(int &v:deck)cin>>v;
        packets.resize(k);
        for(auto &msg:packets){
            int l;cin>>l;assert(l>0);msg.resize(l);
            for(int &v:msg)cin>>v;
        }
        assert(cin);
        hint.clear();
        if(permitted<-1){
            permitted=-permitted-2;
            hint=packets;
            for(auto &msg:hint)for(int &d:msg)cin>>d;
            assert(cin);
        }
        steps=packets;
        total=0;s={};
        prepare();
        vector<int> possible(n,1),singles(k);
        int joint=0;
        cout<<"[";
        try {
            for(int i=0;i<k;i++){
                group={i};
                for(h=0;h<n;h++) if(permitted==-1 || h==permitted) {
                    bool ok=solve();
                    possible[h]&=ok;
                } else possible[h]=0;
                if(i)cout<<",";
                singles[i]=s.passed;
                report();
            }
            int common=accumulate(possible.begin(),possible.end(),0);
            if(k>1 && common){
                group.resize(k);iota(group.begin(),group.end(),0);
#ifdef AHEAD
                stable_sort(group.begin(),group.end(),[&](int a,int b){
                    if(singles[a]!=singles[b])return singles[a]<singles[b];
                    return packets[a].size()>packets[b].size();
                });
#endif
                for(h=0;h<n;h++)if(possible[h]){
#ifdef AHEAD
                    initial_words();
#endif
                    if(solve())joint++;
                }
            } else if(k==1)joint=common;
            cout<<",";report();
            cout<<","<<common<<","<<joint<<","<<total<<"]\n";
        } catch(Cap&){
            cout<<" ] CAP "<<total<<"\n";
        }
        return true;
    }
};
