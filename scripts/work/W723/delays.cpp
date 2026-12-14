// Alternate retry schedules on the same bounded stream. Independent routes:
// A. Last reader must be absent earlier. Stop at first encounter.
// B. Forward ordinary collection, with no last-reader shortcut.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
using u8=unsigned char;
using Mask=__uint128_t;
using Schedule=array<u8,82>;
using Found=array<vector<int>,2>;
constexpr int P=2147483647,H=65536;
using Menu=map<Schedule,array<int,4>>;

Menu tables(int c) {
    Menu all;
    auto add=[&](int fam,vector<int> stops) {
        stops.push_back(c);
        Schedule a{};
        for(int i=1;i<=82;i++) a[i-1]=*lower_bound(stops.begin(),stops.end(),i);
        ++all[a][fam];
    };
    add(0,{});
    for(int i=1;i<c;i++) {
        add(0,{i});
        for(int j=i+1;j<c;j++) add(0,{i,j});
    }
    for(int m=1;m<=82;m++) for(int b=1;b<=m;b++) {
        vector<int> v;
        for(int i=b;i<c;i+=m) v.push_back(i);
        add(1,v);
    }
    for(int l=1;l<c;l++) {
        vector<int> v;
        for(int j=l;j<c;j++) {
            v.push_back(j);
            add(2,v);
        }
    }
    for(int k=0;k<c;k++) {
        Schedule a{};
        for(int i=0;i<82;i++) a[i]=min(i+1+k,c);
        ++all[a][3];
    }
    return all;
}

vector<u8> tape_a(int terminal,int n) {
    vector<int> stream(n+1);
    stream[n]=terminal;
    // 1407677000 is the inverse of 16807 mod p.
    assert(1407677000LL*16807%P==1);
    for(int i=n;i>0;i--) stream[i-1]=int(stream[i]*1407677000LL%P);
    vector<u8> r(n+1);
    for(int k=0;k<n;k++) for(int j=1;j<=82 && k+j<=n;j++)
        if((83-j)*int64_t(stream[k+j])<=P/2) {
            r[n-k]=83-j;
            break;
        }
    return r;
}

Found filtered(const vector<u8>& r,int n,int c,const Schedule& s,int target,int full) {
    Found hits;
    int last=r[c];
    if(!last) return hits;
    int skip[83]={};
    for(int i=1;i<=82;i++) skip[i]=s[82-i];
    for(int start=target*c;start<=n;start++) {
        int d=start;
        Mask seen=0;
        int need=target-1;
        while(d>c) {
            int v=r[d];
            if(v==last) break;
            if(v==0) d-=c;
            else {
                Mask b=Mask(1)<<v;
                if(seen&b) d-=skip[v];
                else {
                    seen|=b;
                    need--;
                    d-=c;
                }
            }
        }
        if(d==c) {
            if(need==0) hits[0].push_back(start);
            if(need==target-full) hits[1].push_back(start);
        }
    }
    return hits;
}

// Independent chronological tape, inverse site from card zero's destination.
vector<u8> tape_b(int x,int n,int t) {
    vector<int> past;
    for(int i=0;i<n;i++) {
        x=16807*(x%127773)-2836*(x/127773);
        if(x<=0) x+=P;
        past.push_back(x);
    }
    assert(x==t);
    vector<u8> hit(n+1);
    for(int d=n;d>0;--d) {
        int z=0;
        for(int i=82;i>0 && 83-i<=d;i--) {
            int64_t prod=int64_t(i)*past[n-d+82-i];
            int j=int(prod/P+(2*(prod%P)>P));
            if(z==i) z=j;
            else if(z==j) z=i;
        }
        hit[d]=z;
    }
    return hit;
}

Found march(const vector<u8>& hit,int n,int c,const Schedule& s,int target,int full) {
    Found hits;
    // Seen in this start iff marked by the start distance itself.
    int when[83]={};
    int retry[83]={};
    for(int j=1;j<=82;++j) retry[j]=s[82-j];
    retry[0]=c;
    for(int d=n;d>=target*c;d--) {
        int m=d,k=0;
        while(m>=c) {
            int i=hit[m];
            if(!i || when[i]==d) m-=retry[i];
            else {
                when[i]=d;
                m-=c;
                ++k;
                if(k==target || k==full) {
                    if(!m) hits[k==full].push_back(d);
                    if(k==full) break;
                }
                if(m<(k<target?target-k:full-k)*c) break;
            }
        }
    }
    for(auto &v:hits) reverse(v.begin(),v.end());
    return hits;
}

void short_tapes() {
    // All possible first-hit/no-hit reports by origin for a 4-card deck.
    // Includes nonphysical combinations. Scale the model via sites 1..3
    // and a per-site cost table stored in the last three entries.
    long long positives=0,tests=0;
    for(int x=0;x<(1<<20);x++) {
        vector<u8> r(11);
        for(int j=0;j<10;j++) r[j+1]=(x>>(2*j))&3;
        for(int c:{3,4}) for(int s=0;s<(1<<(c-1));s++) {
            Schedule a{};
            for(int j=1;j<=3;j++) {
                int t=4-j;
                while(t<c && !(s&(1<<(t-1)))) ++t;
                a[82-j]=t;
            }
            auto v=filtered(r,10,c,a,2,3);
            assert(v==march(r,10,c,a,2,3));
            positives+=v[0].size()+v[1].size();
            ++tests;
        }
    }
    cerr<<"tiny "<<tests<<" "<<positives<<endl;
}

int main(int argc,char** argv) {
    assert(argc>=2);
    string mode=argv[1];
    if(mode=="tiny") {short_tapes();return 0;}
    if(mode=="menu") {
        for(int c:{82,83}) {
            int k=0;
            for(auto &kv:tables(c)) {
                cout<<c<<" "<<k++;
                for(auto v:kv.second) cout<<" "<<v;
                for(auto v:kv.first) cout<<" "<<int(v);
                cout<<"\n";
            }
        }
        return 0;
    }
    assert(mode=="A" || mode=="B");
    int t,x;
    cin>>t>>x;
    auto before=chrono::steady_clock::now();
    auto r=mode=="A"?tape_a(t,H):tape_b(x,H,t);
    int c,k;
    long long cases=0,found=0;
    while(cin>>c>>k) {
        Schedule a;
        for(int j=0;j<82;j++) {
            int v;
            cin>>v;
            assert(v>=j+1 && v<=c);
            a[j]=v;
        }
        auto hits=mode=="A"?filtered(r,H,c,a,74,82):march(r,H,c,a,74,82);
        cout<<c<<" "<<k;
        for(auto &v:hits) {
            cout<<" "<<v.size();
            found+=v.size();
            for(auto d:v) cout<<" "<<d;
        }
        cout<<endl;
        if(++cases%500==0)
            cerr<<mode<<" "<<cases<<" "<<found<<" "<<chrono::duration<double>(chrono::steady_clock::now()-before).count()<<endl;
    }
    cerr<<mode<<" done "<<cases<<" "<<found<<" "<<chrono::duration<double>(chrono::steady_clock::now()-before).count()<<endl;
}
