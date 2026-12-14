// Reverse projection recurrence in the two decoded trial letters.
// No parameterization of the free component is used in this filter.
#include <iostream>
#include <cassert>
#include <vector>
#include <ctime>
#include <array>
using namespace std;
int m(int x){return (x%82+82)%82;}
struct Best{
    long long grids=0,hits=0,trails=0;
    int longest=19;
    array<int,8> witness{};
} sums[4];
struct Step{
    int a,b;
    array<int,2> previous(int r,int s,int x,int y){
        return {m((1+a*b)*r-a*s-x),m(s-b*r-y)};
    }
    array<int,2> next(int u,int v,int x,int y){
        return {m(x+u+a*(y+v)),m(b*(x+u)+(1+a*b)*(y+v))};
    }
};
void verify(Best& dest,int id,const vector<int>& t,int end,Step enc,Step alt,int r,int s){
    int i=end;
    array<int,2> state={r,s};
    while(i>=0){
        auto prev=enc.previous(state[0],state[1],t[i],t[i+1]);
        auto other=alt.previous(state[0],state[1],prev[0],prev[1]);
        if(other[0]>=29 || other[1]>=29) break;
        state=prev;
        i-=2;
    }
    if(end-i<30) return;
    int j=end+2;
    array<int,2> cur={r,s};
    while(j+1<(int)t.size()){
        auto z=enc.next(cur[0],cur[1],t[j],t[j+1]);
        auto other=alt.previous(z[0],z[1],cur[0],cur[1]);
        if(other[0]>=29 || other[1]>=29) break;
        j+=2;
        cur=z;
    }
    int length=(j-i-2)/2;
    if(length<20) return;
    dest.trails++;
    array<int,8> w={id,i+2,enc.a,enc.b,alt.a,alt.b,state[0],state[1]};
    if(length>dest.longest || (length==dest.longest && w<dest.witness)){
        dest.longest=length;
        dest.witness=w;
    }
}
struct Reverse{
    int a,b,rail,d,c;
    int alpha[15]={1,0},beta[15]={0,1};
    unsigned ok[15][82]{};
    Reverse(int a,int b,int rail,int d):a(a),b(b),rail(rail),d(d),c(2+a*b){
        for(int i=2;i<15;i++){
            alpha[i]=m(c*alpha[i-1]-alpha[i-2]);
            beta[i]=m(c*beta[i-1]-beta[i-2]);
            for(int j=0;j<82;j++)for(int q=0;q<29;q++)
                if((j+beta[i]*q)%82<29) ok[i][j]|=1u<<q;
        }
    }
    void reconstruct(Best& dest,int id,const vector<int>& t,int j,int p,int q){
        Step enc{a,b};
        for(int r=0;r<82;r++)for(int s=0;s<82;s++){
            if(m(t[j+rail]+d*(rail?r:s-b*r))!=p) continue;
            auto prev=enc.previous(r,s,t[j],t[j+1]);
            if(m(t[j-2+rail]+d*(rail?prev[0]:prev[1]-b*prev[0]))!=q) continue;
            if(rail){
                for(int l=1;l<=8;l++) verify(dest,id,t,j,enc,{l,b-d},r,s);
            }else verify(dest,id,t,j,enc,{a-d,b},r,s);
        }
    }
    void go(Best& dest,int id,const vector<int>& t){
        for(int parity=0;parity<=1;parity++)for(int end=(int)t.size()-2-parity;end>=28;end-=12){
            dest.grids++;
            int offset[15]={0,0};
            for(int k=2;k<15;k++){
                const int* z=t.data()+end-2*(k-2);
                // z is the later pair. A residual two steps earlier is
                // trace times the middle residual minus the later one
                // plus the forcing from the two source pairs.
                int term=rail ? z[0]-z[-2]+a*z[1] : z[1]-z[-1]+b*z[-2];
                offset[k]=m(z[rail-4]+c*(offset[k-1]-z[rail-2])-(offset[k-2]-z[rail])+d*term);
            }
            for(int p=0;p<29;p++){
                unsigned candidates=(1u<<29)-1;
                for(int i=2;i<15 && candidates;i++)
                    candidates&=ok[i][(offset[i]+p*alpha[i])%82];
                while(candidates){
                    dest.hits++;
                    int q=__builtin_ctz(candidates);
                    candidates&=candidates-1;
                    reconstruct(dest,id,t,end,p,q);
                }
            }
        }
    }
};
int main(){
    int band,id,n;
    while(cin>>band>>id>>n){
        vector<int> t(n);
        for(auto& x:t) cin>>x;
        for(int a=1;a<=8;a++)for(int b=1;b<=8;b++){
            for(int i=1;i<=8;i++){
                if(i!=a) Reverse(a,b,0,a-i).go(sums[band],id,t);
                if(i!=b) Reverse(a,b,1,b-i).go(sums[band],id,t);
            }
            if(clock()>1200.0*CLOCKS_PER_SEC) return 2;
        }
        cerr<<band<<" "<<id<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    for(auto& s:sums){
        cout<<s.grids<<" "<<s.hits<<" "<<s.trails<<" "<<s.longest;
        for(auto x:s.witness) cout<<" "<<x;
        cout<<"\n";
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<endl;
}
