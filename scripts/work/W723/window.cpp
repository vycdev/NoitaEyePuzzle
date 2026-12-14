// Alternate boundary calculation. Forward Schrage steps and ratio cutoffs.
// Start d draws back. The next reader in reverse coordinates lies at r[d].
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using u64=uint64_t;
constexpr int H=65536, P=2147483647, S=234899046;
int advance(int x) {
    int a=16807*(x%127773)-2836*(x/127773);
    return a>0?a:a+P;
}
vector<int> readers(int x,int length) {
    // At draw e (counting backward), j=0 iff i <= floor(p/(2s)).
    // A hit at i belongs to the proposal beginning 83-i ticks back.
    // Write in descending chronological order so first hits overwrite.
    vector<int> t(length),r(length+1);
    for(int e=length-1;e>=0;e--) t[e]=x=advance(x);
    for(int e=0;e<length;e++) {
        int maxI=int(min(82LL,P/(2LL*t[e])));
        for(int i=1;i<=maxI;i++) {
            int d=e+83-i;
            if(d<=length) r[d]=i;
        }
    }
    return r;
}

struct Hit {
    vector<int> all[83];
    int closest[83];
    long long actions=0,zeros=0,dup=0,finals=0;
    int reach[83]={};
    Hit() {fill(closest,closest+83,H+1);}
    void add(int size,int start,int remaining) {
        ++actions;
        ++reach[size];
        if(!remaining) all[size].push_back(start);
        else closest[size]=min(closest[size],remaining);
    }
    void check(Hit& b) {
        assert(actions==b.actions && zeros==b.zeros && dup==b.dup && finals==b.finals);
        for(int i=1;i<=82;i++) {
            sort(b.all[i].begin(),b.all[i].end());
            assert(all[i]==b.all[i] && reach[i]==b.reach[i] && closest[i]==b.closest[i]);
        }
    }
    void show(int c,int t) {
        cout<<"counts "<<t<<" "<<c<<" "<<actions<<" "<<zeros<<" "<<dup<<" "<<finals<<'\n';
        for(int i=1;i<=82;i++) if(t==S || i==74 || i==82) {
            cout<<"cell "<<t<<" "<<c<<" "<<i<<" "<<reach[i]<<" "<<closest[i];
            for(int d:all[i]) cout<<" "<<d;
            cout<<'\n';
        }
    }
};

// Epoch labels avoid resetting the reader array.
Hit singles(const vector<int>& r,int c,int offset) {
    Hit out;
    int stamp[83]={};
    for(int start=1;start<=H;start++) {
        int size=0;
        for(int d=start;d>0 && size<82;) {
            int i=r[d+offset];
            if(stamp[i]==start) {
                d-=83-i;
                if(d>=0) {
                    out.dup++;
                    out.finals+=(i==1);
                }
            } else {
                d-=c;
                if(d<0) break;
                if(i==0) ++out.zeros;
                else {
                    stamp[i]=start;
                    out.add(++size,start,d);
                }
            }
        }
    }
    return out;
}

// At remaining distance d, inject the empty history whose origin is d,
// then split pending histories on whether the reader is already present.
// One active bit per start. A ring of 84 buckets suffices for all jumps.
Hit sweep(const vector<int>& r,int c) {
    Hit out;
    vector<array<u64,1024>> pending(84),used(83);
    vector<int> size(H+1);
    for(int d=H;d>0;d--) {
        auto &current=pending[d%84];
        current[(d-1)/64]|=1ULL<<((d-1)%64);
        int i=r[d];
        for(int j=(d-1)/64;j<1024;j++) if(u64 v=current[j]) {
            current[j]=0;
            u64 abort=v&used[i][j];
            if(abort) {
                assert(i && d>=83-i);
                pending[(d-83+i)%84][j]|=abort;
                out.dup+=__builtin_popcountll(abort);
                if(i==1) out.finals+=__builtin_popcountll(abort);
            }
            if(d<c) continue;
            v^=abort;
            if(i==0) out.zeros+=__builtin_popcountll(v);
            else {
                used[i][j]|=v;
                for(u64 left=v;left;left&=left-1) {
                    int s=64*j+1+__builtin_ctzll(left);
                    out.add(++size[s],s,d-c);
                    if(size[s]==82) v^=left&-left;
                }
            }
            pending[(d-c)%84][j]|=v;
        }
    }
    return out;
}

void calibration(int origin) {
    auto r=readers(origin,2*H);
    vector<int> totals(H);
    for(int c:{82,83}) {
        array<vector<int>,2> counts={vector<int>(H),vector<int>(H)};
        // Origin start d can contribute only at 0<=e<H with d-e<=H.
        int stamp[83]={};
        for(int d=1;d<2*H;d++) {
            int k=0;
            for(int e=d;e>0 && e>d-H && k<82;) {
                int i=r[e];
                if(i && stamp[i]==d) e-=83-i;
                else {
                    e-=c;
                    if(!i) continue;
                    stamp[i]=d;
                    ++k;
                    if((k==74 || k==82) && e>=0 && e<H && d-e<=H)
                        counts[k==82][e]++;
                }
            }
        }
        for(int offset=0;offset<H;offset+=4095) {
            Hit a=singles(r,c,offset);
            for(int j:{0,1}) {
                int n=int(a.all[j?82:74].size());
                assert(counts[j][offset]==n);
                cout<<"spot "<<c<<" "<<(j?82:74)<<" "<<offset<<" "<<n<<'\n';
            }
        }
        for(int j:{0,1}) {
            cout<<"window "<<c<<" "<<(j?82:74);
            for(int e=0;e<H;e++) if(counts[j][e]) {
                totals[e]+=counts[j][e];
                cout<<" "<<e<<" "<<counts[j][e];
            }
            cout<<'\n';
        }
    }
}

int main() {
    int t,x,origin=0;
    while(cin>>t>>x) {
        if(t!=S && !origin) origin=t;
        int check=x;
        for(int k=0;k<H;k++) check=advance(check);
        assert(t==check);
        auto r=readers(x,H);
        for(int c:{82,83}) {
            Hit a=singles(r,c,0);
            if(t==S) {
                Hit b=sweep(r,c);
                a.check(b);
            }
            a.show(c,t);
        }
    }
    calibration(origin);
}
