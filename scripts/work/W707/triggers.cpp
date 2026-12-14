// Named-stop compatibility for one extra call after each trigger label.
// A code z is bijective in the label. Enumerate prefix-only and fork-only
// assignments separately under each fixed setting of the shared bits.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <set>
using namespace std;
using I=int64_t;
struct Event {I z,bit;};
struct Affine {I a,b;};
I inv(I x,I p) {return x==1?1:p-p/x*inv(p%x,p)%p;}
template<I M> void trial(I prime,I g,I stop,int h,int fork,int tail,int f) {
    const I p=M?M:prime;
    I ig=inv(g,p);
    // Normalise addG by division by g everywhere.
    if(f) stop=stop*ig%p;
    vector<Event> pre(h),left(fork),right(fork),post(tail);
    set<I> A,B,C;
    auto read=[&](auto &seq,set<I> &keys) {
        for(auto &e:seq) { cin>>e.z; assert(0<e.z && e.z<p); keys.insert(e.z); }
    };
    read(pre,A); read(left,B); read(right,B); read(post,C);
    if(!post.empty() && !A.count(post.back().z) && !B.count(post.back().z)
       && count_if(post.begin(),post.end(),[&](Event e){return e.z==post.back().z;})==1)
        C.erase(post.back().z);
    I bits[84]={};
    int pos=0;
    for(I z:A) if(B.count(z)) bits[z]=1LL<<pos++;
    int common=pos;
    for(I z:A) if(!bits[z]) bits[z]=1LL<<pos++;
    int open=pos-common;
    for(I z:B) if(!bits[z]) bits[z]=1LL<<pos++;
    int split=pos-common-open;
    for(I z:C) if(!bits[z]) bits[z]=1LL<<pos++;
    int more=pos-common-open-split;
    assert(pos<60);
    for(auto line:{&pre,&left,&right,&post}) for(auto &e:*line) e.bit=bits[e.z];
    auto walk=[&](const vector<Event>& line,I mask,I s) {
        for(auto e:line) {
            s=(s*g+e.z)%p;
            if(!s) return I(0);
            if(mask&e.bit) s=s*g%p;
        }
        return s;
    };
    auto forward=[&](const vector<Event>& line,I mask) {
        I a=1,b=0;
        for(auto e:line) {
            a=a*g%p; b=(b*g+e.z)%p;
            if(mask&e.bit) { a=a*g%p; b=b*g%p; }
        }
        return Affine{a,b};
    };
    auto reverse=[&](const vector<Event>& line,I mask) {
        I a=1,b=0;
        for(auto it=line.rbegin();it!=line.rend();++it) {
            if(it->bit&mask) { a=a*ig%p; b=b*ig%p; }
            b=(b+p-it->z)*ig%p;
            a=a*ig%p;
        }
        return Affine{a,b};
    };
    auto rewind_state=[&](const vector<Event>& line,I mask,I x) {
        for(auto it=line.rbegin();it!=line.rend();++it) {
            if(it->bit&mask) x=x*ig%p;
            x=(x+p-it->z)*ig%p;
            assert(x);
        }
        return x;
    };
    vector<I> hits(pos+1);
    I tested=0,bad_prefix=0,all_roots=0;
    for(I shared=0;shared<(1LL<<common);shared++) {
        vector<pair<I,I>> table;
        for(I i=0;i<(1LL<<open);i++) {
            I mask=shared|(i<<common);
            I s=walk(pre,mask,stop);
            if(!s) { ++bad_prefix; continue; }
            assert(rewind_state(pre,mask,s)==stop);
            table.emplace_back(s,mask);
        }
        sort(table.begin(),table.end());
        for(I j=0;j<(1LL<<split);j++) {
            I mask=shared|(j<<(common+open));
            ++tested;
            Affine x=forward(left,mask),y=forward(right,mask);
            Affine a=reverse(left,mask),b=reverse(right,mask);
            assert(a.a*x.a%p==1 && b.a*y.a%p==1);
            assert((a.a*x.b+a.b)%p==0 && (b.a*y.b+b.b)%p==0);
            auto it=table.begin(),end=table.end();
            if(x.a==y.a) {
                assert(a.a==b.a && ((a.b==b.b)==(x.b==y.b)));
                if(x.b!=y.b) continue;
                ++all_roots;
            } else {
                // Both directions induce a unique join key. Never emit it.
                I v=(y.b+p-x.b)*inv((x.a+p-y.a)%p,p)%p;
                I w=(b.b+p-a.b)*inv((a.a+p-b.a)%p,p)%p;
                assert((a.a*w+a.b)%p==v && (b.a*w+b.b)%p==v);
                it=lower_bound(table.begin(),table.end(),make_pair(v,I(0)));
                if(it==end || it->first!=v) continue;
                end=upper_bound(it,table.end(),make_pair(v,1LL<<pos),
                        [](auto x,auto y){return x.first<y.first;});
            }
            for(;it!=end;it++) {
                I full=it->second|mask;
                I s=it->first;
                I l=walk(left,full,s),r=walk(right,full,s);
                if(!l || !r) continue;
                assert(l==r && rewind_state(left,full,l)==s && rewind_state(right,full,r)==s);
                for(I k=0;k<(1LL<<more);k++) {
                    I complete=full|(k<<(pos-more));
                    I finish=walk(post,complete,l);
                    if(!finish) continue;
                    assert(rewind_state(post,complete,finish)==l);
                    hits[__builtin_popcountll(complete)]++;
                }
            }
        }
    }
    cout<<pos<<' '<<common<<' '<<tested<<' '<<bad_prefix<<' '<<all_roots<<' ';
    for(auto n:hits) cout<<n<<' ';
    cout<<'\n';
}
int main() {
    I p,g,s;
    int a,b,c,f;
    while(cin>>p>>g>>s>>a>>b>>c>>f) {
        if(p==2147483647) trial<2147483647>(p,g,s,a,b,c,f);
        else trial<0>(p,g,s,a,b,c,f);
    }
}
