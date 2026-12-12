// Reverse traversal with suffix sums of valid terms and invalid term counts.
// Every ordered coefficient comparison is evaluated.
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
using namespace std;
using I=long long;
constexpr int lengths[]={98,102,117,101,136,123,118,119,113};
struct Language{
    int n;
    vector<int> table;
    void read(){
        cin>>n;
        table.resize(n*n*n*n);
        for(int& v:table)cin>>v;
    }
    int value(int a,int b,int c,int d)const{
        if(a>=n||b>=n||c>=n||d>=n)return 0;
        return table[d+n*(c+n*(b+n*a))];
    }
};
int main(){
    Language model[2];
    model[0].read(); model[1].read();
    int l,r;
    while(cin>>l>>r){
        array<int,5> target;
        for(auto& q:target)cin>>q;
        I best[9],specific[9],num=-10000000000LL,den=1;
        fill(best,best+9,num);fill(specific,specific+9,num);
        array<int,8> witness{};
        for(int k=0;k<r;k++){
            int n;cin>>n;
            vector<int> x(n),y(n),invalid(n+1);
            vector<I> truth(n+1),total(n+1);
            for(auto& v:x)cin>>v;
            for(int i=n-4;i>=0;i--)
                truth[i]=truth[i+1]+model[l].value(x[i],x[i+1],x[i+2],x[i+3]);
            for(int a=8;a>0;a--) for(int b=8;b>0;b--)
            for(int c=8;c>0;c--) for(int d=8;d>0;d--){
                if(a==c && b==d)continue;
                for(int end:{n-1,n-2}){
                    for(int j=end;j>=2;j-=2){
                        int u=(x[j-1]+a*x[j])%82,v=(x[j]+b*u)%82;
                        y[j]=(v+656-d*u)%82;
                        y[j-1]=(u+656-c*y[j])%82;
                    }
                    for(int m=0;m<2;m++){
                        bool match=target==array<int,5>{a,b,c,d,m};
                        const auto& score=model[m];
                        total[end-2]=invalid[end-2]=0;
                        for(int j=end-3;j>=1;j--){
                            int val=score.value(y[j],y[j+1],y[j+2],y[j+3]);
                            invalid[j]=invalid[j+1]+(val==0);
                            total[j]=total[j+1]+val;
                        }
                        for(int z=0;z<9;z++){
                            int length=lengths[z],tail=(length%2==0);
                            for(int last=end;last+1>=length-tail;last-=2){
                                if(last+tail>=n)continue;
                                int i=last+1+tail-length;
                                I gain=(total[i+1]-total[last-2])-(truth[i]-truth[i+length-3]);
                                int q=invalid[i+1]-invalid[last-2];
                                if(tail){
                                    int extra=score.value(y[last-2],y[last-1],y[last],x[last+1]);
                                    gain+=extra;
                                    q+=extra==0;
                                }
                                assert(q>0);
                                if(gain*den>num*q){
                                    num=gain;den=q;witness={a,b,c,d,m,k,i,length};
                                }
                                I v=gain-q*20723266LL;
                                best[z]=max(best[z],v);
                                if(match)specific[z]=max(specific[z],v);
                            }
                        }
                    }
                }
            }
        }
        cout<<num<<" "<<den;
        for(int v:witness)cout<<" "<<v;
        for(I v:best)cout<<" "<<v;
        for(I v:specific)cout<<" "<<v;
        cout<<endl;
    }
}
