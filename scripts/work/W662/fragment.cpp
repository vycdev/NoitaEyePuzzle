// Enumerate long alphabetic coincidences for every carry. Anchor on the
// internal pair (r,w) with w=s-br. Project onto one necessary coordinate.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
using Wide = __uint128_t;
inline int mod(int x){int v=x%82;return v<0?v+82:v;}
struct Maxima {
    long long grids=0,projections=0,passed=0;
    int longest=19;
    array<int,8> best{};
    void take(int n,array<int,8> id){
        if(n<20) return;
        ++passed;
        if(n>longest || (n==longest && id<best)) longest=n,best=id;
    }
} stats[4];
struct Filter {
    int a,b,d,which,coef[16];
    Wide mask[16][82]{};
    vector<int> first[29];
    Filter(int a,int b,int d,int which):a(a),b(b),d(d),which(which){
        for(int i=0;i<29;i++) for(int t=0;t<82;t++)
            if(mod(i+d*t)<29) first[i].push_back(t);
        int r=1,w=0,R=0,W=1;
        for(int k=0;k<16;k++){
            coef[k]=mod(d*(which?r:W));
            int free=mod(d*(which?R:w));
            for(int i=0;i<82;i++) for(int q=0;q<82;q++)
                if((i+free*q)%82<29) mask[k][i]|=Wide(1)<<q;
            w=(w+b*r)%82; r=(r+a*w)%82;
            W=(W+b*R)%82; R=(R+a*W)%82;
        }
    }
    void extend(Maxima& stat,int id,const vector<int>& text,int pos,int r,int w,int c,int e){
        auto legal=[&](int i,int x,int y){
            int h=(b-e)*x;
            return mod(text[i+1]+h)<29 && mod(text[i]+(a-c)*y-c*h)<29;
        };
        int j=pos,u=r,v=w;
        while(j+1<(int)text.size() && legal(j,u,v)){
            j+=2;
            if(j+1<(int)text.size()){
                v=mod(text[j+1]+v+b*u);
                u=mod(text[j]+u+a*v);
            }
        }
        if(j-pos<32) return;
        int i=pos;
        while(i>=2){
            int l=mod(r-a*w-text[i]),m=mod(w-text[i+1]-b*l);
            if(!legal(i-2,l,m)) break;
            r=l; w=m; i-=2;
        }
        stat.take((j-i)/2,{id,i,a,b,c,e,mod(r-a*w-text[i]),mod(w-text[i+1])});
    }
    void search(Maxima& stat,int id,const vector<int>& text){
        for(int pos=0;pos+32<=(int)text.size();pos+=pos%2?9:1){
            ++stat.grids;
            int base[16],r=0,w=0;
            for(int k=1;k<16;k++){
                const int* t=text.data()+pos+2*k;
                w=(t[1]+w+b*r)%82;
                r=(t[0]+r+a*w)%82;
                base[k]=mod(t[which]+d*(which?r:w));
            }
            for(int p:first[text[pos+which]]){
                Wide bits=mask[1][(base[1]+coef[1]*p)%82];
                for(int k=2;bits && k<16;k++)
                    bits &= mask[k][(base[k]+coef[k]*p)%82];
                while(bits){
                    int q=uint64_t(bits)?__builtin_ctzll(uint64_t(bits)):64+__builtin_ctzll(uint64_t(bits>>64));
                    bits&=bits-1;
                    ++stat.projections;
                    if(which){
                        for(int c=1;c<=8;c++) extend(stat,id,text,pos,p,q,c,b-d);
                    }else extend(stat,id,text,pos,q,p,a-d,b);
                }
            }
        }
    }
};
int main(){
    struct Song{int band,id; vector<int> t;};
    vector<Song> all;
    int band,id,n;
    while(cin>>band>>id>>n){
        all.push_back({band,id,vector<int>(n)});
        for(auto& x:all.back().t) cin>>x;
    }
    for(int a=1;a<=8;a++) for(int b=1;b<=8;b++){
        for(int which:{0,1}) for(int alt=1;alt<=8;alt++){
            int d=(which?b:a)-alt;
            if(d){
                Filter test(a,b,d,which);
                for(auto& song:all) test.search(stats[song.band],song.id,song.t);
            }
            if(clock()>1200.0*CLOCKS_PER_SEC) return 2;
        }
        if(b==8) cerr<<a<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    for(auto& t:stats){
        cout<<t.grids<<" "<<t.projections<<" "<<t.passed<<" "<<t.longest;
        for(auto v:t.best) cout<<" "<<v;
        cout<<"\n";
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<endl;
}
