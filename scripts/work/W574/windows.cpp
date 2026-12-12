// Independent full scans. Input is a sequence of development runos.
#include <iostream>
#include <vector>
#include <array>
#include <cassert>
#include <algorithm>
using namespace std;
struct Stats {
    long long n12=0,n48=0,amb12=0,amb48=0;
    int longest=0,fewest=49;
    array<int,6> wl{},wf{};
};
int main(){
    int nbooks, size;
    while(cin>>nbooks>>size){
        vector<vector<int>> book(nbooks);
        for(auto& text:book){
            int n; cin>>n; text.resize(n);
            for(auto& x:text) cin>>x;
        }
        for(int lim:{29,size}){
            Stats f,r;
            for(int a=1;a<=8;a++) for(int b=1;b<=8;b++)
            for(int c=1;c<=8;c++) for(int d=1;d<=8;d++){
                if(c==a && d==b) continue;
                bool bad[29][29];
                for(int x=0;x<size;x++)for(int y=0;y<size;y++){
                    int u=(x+a*y)%82,v=(y+b*u)%82;
                    int j=(v+82*8-d*u)%82,i=(u+82*8-c*j)%82;
                    bad[x][y]=i>=lim || j>=lim;
                }
                for(int k=0;k<nbooks;k++){
                    auto& s=book[k];
                    int n=s.size();
                    for(int start:{1,2}){
                        int streak=0,sum=0;
                        for(int i=start;i+1<n;i+=2){
                            int z=bad[s[i]][s[i+1]];
                            streak=z?0:streak+1;
                            if(streak>f.longest){
                                f.longest=streak; f.wl={k,i+2-2*streak,a,b,c,d};
                            }
                            sum+=z;
                            if(i>=start+96)sum-=bad[s[i-96]][s[i-95]];
                            if(i>=start+22){f.n12++;f.amb12+=streak>=12;}
                            if(i>=start+94){
                                f.n48++;f.amb48+=!sum;
                                if(sum<f.fewest){f.fewest=sum; f.wf={k,i-94,a,b,c,d};}
                            }
                        }
                    }
                    // Suffix counts. Matrix M(c,d)^(-1) M(a,b).
                    vector<int> cnt(n+100);
                    int run[2]={};
                    for(int i=n-2;i>0;i--){
                        int x=s[i],y=s[i+1];
                        int X=((1+c*(d-b))*x+(a-c+a*c*(d-b))*y+82000)%82;
                        int Y=((b-d)*x+(1+a*(b-d))*y+82000)%82;
                        bool fail=X>=lim || Y>=lim;
                        cnt[i]=fail+cnt[i+2];
                        int& len=run[i%2];
                        len=fail?0:len+1;
                        r.longest=max(r.longest,len);
                        if(i+24<=n){r.n12++;r.amb12+=cnt[i]==cnt[i+24];}
                        if(i+96<=n){
                            r.n48++;r.amb48+=cnt[i]==cnt[i+96];
                            r.fewest=min(r.fewest,cnt[i]-cnt[i+96]);
                        }
                    }
                }
            }
            assert(f.longest==r.longest && f.fewest==r.fewest && f.n12==r.n12 && f.amb12==r.amb12
                && f.n48==r.n48 && f.amb48==r.amb48);
            cout<<lim<<" "<<f.n12<<" "<<f.amb12<<" "<<f.n48<<" "<<f.amb48<<" "<<f.longest<<" "<<f.fewest;
            for(auto w:{f.wl,f.wf})for(int i:w)cout<<" "<<i;
            cout<<endl;
            if(size==29)break;
        }
    }
}
