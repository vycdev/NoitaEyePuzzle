// W723, first-hit lookup vs direct per-distance generation.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using ll = long long;
using Mask = __uint128_t;
constexpr int P=2147483647, G=16807, S=234899046, H=65536;
int power(int x, int n) {
    ll v=1;
    for(;n;n/=2,x=ll(x)*x%P)
        if(n%2) v=v*x%P;
    return int(v);
}

// tape[k] is the state after consuming draw k (1 based).
vector<unsigned char> hits(const vector<int>& tape,int n,int scale) {
    vector<unsigned char> reader(tape.size());
    for(int k=0;k<int(tape.size())-1;++k)
        for(int i=n-1;i && k+n-i<int(tape.size());--i)
            if(2LL*tape[k+n-i]*i < scale) {
                reader[k]=i;
                break;
            }
    return reader;
}

struct Milestones {
    array<int,83> at{};
    int count=0, aborts=0, zeros=0, last=0;
    void add(int v) { at[++count]=v; }
    void check(const Milestones &b) const {
        assert(count==b.count && aborts==b.aborts && zeros==b.zeros && last==b.last);
        assert(equal(at.begin(),at.begin()+count+1,b.at.begin()));
    }
};

Milestones jump(const vector<unsigned char>& h,int k,int end,int n,int cost) {
    Milestones out;
    Mask seen=0;
    while(k<end && out.count<n-1) {
        int i=h[k];
        Mask bit=Mask(1)<<i;
        if(seen&bit) {
            k+=n-i;
            if(k>end) break;
            ++out.aborts;
            out.last+=i==1;
        } else {
            k+=cost;
            if(k>end) break;
            if(i) {
                seen|=bit;
                out.add(k);
            } else ++out.zeros;
        }
    }
    return out;
}

// No lookup, no inverse-power cut in the chronological direct test.
// Track card zero until the end of each accepted or zero-reader proposal.
struct Generator {
    int x;
    int operator()(int i) {
        int y=16807*(x%127773)-2836*(x/127773);
        x=y<=0? y+P:y;
        ll scaled=ll(x)*i;
        return int(scaled/P + (2*(scaled%P)>P));
    }
};

template<class Draw> Milestones direct(Draw &draw,int k,int end,int n,int cost) {
    Milestones out;
    bool seen[83]={};
    while(k<end && out.count<n-1) {
        int pos=0;
        bool aborted=false;
        for(int i=n-1;i>=n-cost;--i) {
            if(k==end) return out;
            int j=draw(i);
            ++k;
            if(j==pos) {
                pos=i;
                if(seen[pos]) {
                    ++out.aborts;
                    if(i==1) ++out.last;
                    aborted=true;
                    break;
                }
            } else if(i==pos) pos=j;
        }
        if(!aborted) {
            if(pos) {
                seen[pos]=true;
                out.add(k);
            } else ++out.zeros;
        }
    }
    return out;
}

void tiny(int n,int length,vector<int> values,int scale) {
    // All joint rounded-index patterns for each draw, from an interior
    // representative of each interval. Check every nonempty suffix.
    int tapes=power(int(values.size()),length);
    ll cuts=0, last=0, z=0, ends=0;
    for(int v=0;v<tapes;++v) {
        vector<int> t(length+1);
        int a=v;
        for(int j=1;j<=length;j++) {
            t[j]=values[a%values.size()];
            a/=int(values.size());
        }
        auto h=hits(t,n,scale);
        for(int start=0;start<length;start++) for(int c:{n-1,n}) {
            int cursor=start;
            auto draw=[&](int i) {return (i*t[++cursor]+scale/2)/scale;};
            auto b=direct(draw,start,length,n,c);
            auto u=jump(h,start,length,n,c);
            u.check(b);
            ++cuts;
            z+=b.zeros;
            last+=b.last;
            ends+=b.count && b.at[b.count]==length;
        }
    }
    cout<<"tiny "<<n<<" "<<length<<" "<<tapes<<" "<<cuts<<" "<<z<<" "<<last<<" "<<ends<<endl;
    assert(z && last && ends);
}

void scan(int terminal) {
    vector<int> tape(H+1);
    tape[H]=terminal;
    int prev=power(G,P-2);
    for(int j=H;j>0;--j) tape[j-1]=ll(tape[j])*prev%P;
    auto h=hits(tape,83,P);
    for(int c:{82,83}) {
        Generator cut{int(terminal*1LL*power(G,P-1-H)%P)};
        array<vector<int>,2> found;
        ll visits=0,zero=0,last=0,aborts=0,early=0;
        int n74=0,n82=0;
        for(int k=0;k<H;++k) {
            auto a=jump(h,k,H,83,c);
            if(terminal==S) {
                assert(cut.x==tape[k]);
                Generator gen=cut;
                auto b=direct(gen,k,H,83,c);
                a.check(b);
                assert(gen.x==tape[b.count==82?b.at[82]:H]);
                cut(1);
            }
            visits+=a.count;
            zero+=a.zeros;
            last+=a.last;
            aborts+=a.aborts;
            early+=!h[k] && k+c<=H;
            n74+=a.count>=74;
            n82+=a.count==82;
            if(a.at[74]==H) found[0].push_back(H-k);
            if(a.at[82]==H) found[1].push_back(H-k);
        }
        cout<<"scan "<<terminal<<" "<<c<<" "<<visits<<" "<<zero<<" "<<last<<" "<<aborts
            <<" "<<early<<" "<<n74<<" "<<n82;
        for(auto &ds:found) {
            cout<<" "<<ds.size();
            for(auto d:ds) cout<<" "<<d;
        }
        cout<<endl;
    }
}

int main() {
    // Thresholds for i=1,2 are 1/4,1/2,3/4. i=3 adds 1/6 and 5/6.
    tiny(3,9,{1,3,5,7},8);
    tiny(4,8,{1,5,9,15,19,23},24);
    int x;
    while(cin>>x) scan(x);
}
