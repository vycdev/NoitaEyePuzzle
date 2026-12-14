// Follow-up C. Enumerate pairs of subpaths with the same initial and final
// d-grams. Only turns at joins can change a four-gram count when d=2.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>

using namespace std;
using Wide = unsigned __int128;
using Cuts = array<int,4>;
constexpr int G = 26*26*26;
int den[G], num[G*26];

int code(const char* x,int d){
    int a=0;
    for(int i=0;i<d;++i) a=a*26+(x[i]-'A');
    return a;
}

vector<int> next_equal(const string &x,int d){
    int n = int(x.size());
    vector<int> next(n,n), last(G,n);
    for(int i=n-d;i>=0;--i){
        int a=code(x.data()+i,d);
        next[i]=last[a];
        last[a]=i;
    }
    return next;
}

// A turn from edge a to edge b spells the trigram at a and the last
// symbol of the trigram at b. The middle two letters must overlap.
int quad(const char *x,int a,int b){
    assert(x[a+1]==x[b] && x[a+2]==x[b+1]);
    return code(x+a,3)*26+(x[b+2]-'A');
}

int comparison(const char *x,int m,int i,int j,int k,int l,bool &same){
    int oldq[4]={},newq[4]={},h=0;
    if(i>0){
        oldq[h]=quad(x,i-1,i);
        newq[h++]=quad(x,i-1,k);
    }
    if(j<k){
        oldq[h]=quad(x,j-1,j);
        newq[h++]=quad(x,l-1,j);
    }
    oldq[h]=quad(x,k-1,k);
    newq[h++]=quad(x,j==k ? l-1 : k-1,i);
    if(l<m){
        oldq[h]=quad(x,l-1,l);
        newq[h++]=quad(x,j-1,l);
    }
    Wide a=1,b=1;
    for(int r=0;r<h;++r){
        a*=num[newq[r]];
        a*=den[oldq[r]/26];
        b*=num[oldq[r]];
        b*=den[newq[r]/26];
    }
    same=false;
    if(a==b){
        sort(oldq,oldq+h);
        sort(newq,newq+h);
        same=equal(oldq,oldq+h,newq);
    }
    return (a>b)-(a<b);
}

int mismatches(const char* a,const char* b,int len){
    int d=0;
    for(int i=0;i<len;++i) d+=a[i]!=b[i];
    return d;
}

template<int D>
int scan(const char *x,int n,const int *next,int base,Cuts *w){
    // q indexes vertices 0 through m. The final vertex has no exit.
    int m=n-D;
    int mask=0;
    for(int i=0;i<m;++i){
        for(int k=next[i]-base;k<m;k=next[k]-base){
            // For an unrestricted existence witness we can take the
            // first differing successor at i.
            if(D==3 && x[i+D]==x[k+D]) continue;
            for(int j=i+1;j<=k;++j){
                int l=next[j]-base;
                while(l<=k) l=next[l]-base;
                for(;l<=m;l=next[l]-base){
                    if(D==3){
                        w[5]={i,j,k,l};
                        return 32;
                    }
                    const char *y=x+D;
                    int d=mismatches(y+i,y+k,l-k)
                         +mismatches(y+i+l-k,y+j,k-j)
                         +mismatches(y+i+l-j,y+i,j-i);
                    if(!d) continue;
                    int flag=1;
                    if(4*d>=n){
                        bool same;
                        int delta=comparison(x,m,i,j,k,l,same);
                        flag|=2 | (same?4:0) | (delta==0?8:0) | (delta>0?16:0);
                    }
                    for(int t=0;t<5;++t)
                        if((flag&~mask)&(1<<t)) w[t]={i,j,k,l};
                    mask|=flag;
                    if(mask==31) return mask;
                }
            }
        }
    }
    return mask;
}

int main(int argc,char **argv){
    assert(argc==2);
    int n=stoi(argv[1]);
    auto start=clock();
    string s;
    fill_n(num,G*26,1); fill_n(den,G,26);
    for(int i=1;i<=16;++i){
        cin>>s;
        for(int j=3;j<int(s.size());++j){
            int a=code(s.data()+j-3,4);
            ++num[a]; ++den[a/26];
        }
    }
    // Products have at most eight factors each, all strictly under 2^16.
    assert(*max_element(num,num+G*26)<65536 && *max_element(den,den+G)<65536);
    int rid=16;
    while(cin>>s){
        ++rid;
        auto pair_next=next_equal(s,2), tri_next=next_equal(s,3);
        int seen=0;
        string flags;
        for(int b=0;b+n<=int(s.size());++b){
            Cuts witness[6];
            int a=scan<2>(s.data()+b,n,pair_next.data()+b,b,witness);
            int c=scan<3>(s.data()+b,n,tri_next.data()+b,b,witness);
            assert(!c || a);
            assert(!(a&4) || c);
            int mask=a|c;
            for(int t=0;t<6;++t) if((mask&~seen)&(1<<t)){
                cout<<"w "<<rid<<" "<<b<<" "<<t;
                for(int q:witness[t]) cout<<" "<<q;
                cout<<"\n";
            }
            flags.push_back('!'+mask);
            seen|=mask;
        }
        cout<<"f "<<rid<<" "<<flags<<"\n";
        if(double(clock()-start)/CLOCKS_PER_SEC>=1200.) return 2;
    }
    assert(rid==50);
    cerr<<"exchange "<<n<<" CPU "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
