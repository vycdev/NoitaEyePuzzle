// Verify window projections via minimal unions, then impose local consistency.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using Sets=vector<unsigned>;
using Packet=vector<vector<int>>;

void include_mask(Sets& dest,unsigned y){
    for(auto x:dest) if((x&y)==x) return;
    dest.erase(remove_if(dest.begin(),dest.end(),[y](unsigned x){return (x&y)==y;}),dest.end());
    dest.push_back(y);
}

// Empty mask in antichain means every palette is sufficient for this panel.
Sets minimal(const vector<int>& row,int w,int start,int B,int law){
    const int n=row.size();
    w=min(n,w);
    const int q=n/w;
    // At a given number of remaining columns, index by prefix length.
    array<Sets,136> dp, next;
    dp[n]={0};
    for(int left=w-1;left>=0;--left){
        int lo=max(q*left,n-(q+1)*(w-left));
        int hi=min((q+1)*left,n-q*(w-left));
        for(int p=lo;p<=hi;++p){
            auto& out=next[p];
            out.clear();
            for(int h=q;h<=q+1;++h){
                int t=p+h;
                if(t>n || t<n-(q+1)*(w-left-1) || t>n-q*(w-left-1)) continue;
                unsigned H=0,C=0;
                for(int i=p;i<t;++i){
                    int a=(row[i]+249-start-h)%83;
                    int c=(row[i]+249-start-t)%83;
                    if(a<B) H|=1u<<a;
                    if(c<B) C|=1u<<c;
                }
                for(unsigned suffix:dp[t]){
                    if(law!=1) include_mask(out,suffix|H);
                    if(law!=0) include_mask(out,suffix|C);
                }
                if(out.front()==0) break;
            }
        }
        for(int p=lo;p<=hi;++p) dp[p].swap(next[p]);
    }
    return dp[0];
}

using Flags=vector<unsigned char>;
int chain(const vector<Flags>& ok,int B){
    int S=1<<(B-1), best=0;
    Flags a(S),b(S);
    for(int cut=0;cut<83;cut++){
        for(int j=0;j<S;j++) a[j]=__builtin_popcount(j);
        // Bit zero is the rank leaving the window.
        for(int i=0;i<=83-B;++i){
            auto& f=ok[(cut+i)%83];
            for(int j=0;j<S;++j){
                int x=f[2*j] ? a[(2*j)%S] : 100;
                int y=f[2*j+1] ? a[(2*j+1)%S] : 100;
                b[j]=min(x,y)+(j>=S/2);
            }
            swap(a,b);
        }
        best=max(best,(int)*min_element(a.begin(),a.end()));
    }
    return best;
}
int main(int argc,char** argv){
    const int B=stoi(argv[1]);
    Packet rows(9);
    for(auto& row:rows){
        int n; cin>>n;
        row.resize(n);
        for(auto& x:row) cin>>x;
    }
    int w,law;
    while(cin>>w>>law){
        auto start=chrono::steady_clock::now();
        vector<Flags> ok(83,Flags(1<<B,1));
        int total=0;
        for(int j=0;j<83;++j){
            auto& f=ok[j];
            for(auto& row:rows){
                Sets mins=minimal(row,w,j,B,law);
                assert(!mins.empty());
                if(!mins[0]) continue;
                for(unsigned x=0;x<f.size();++x){
                    if(!f[x]) continue;
                    f[x]=0;
                    for(auto m:mins) if((m&x)==m){f[x]=1;break;}
                }
            }
            int v=B;
            for(unsigned x=0;x<f.size();x++) if(f[x]) v=min(v,__builtin_popcount(x));
            if(B==12){int expected;cin>>expected;assert(expected==v);}
            total+=v;
        }
        int overlap=chain(ok,B);
        cout<<w<<" "<<law<<" "<<total<<" "<<overlap<<" "
            <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
}
