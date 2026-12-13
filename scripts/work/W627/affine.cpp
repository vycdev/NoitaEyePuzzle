#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Pair=array<int,2>;
using Row=vector<int>;
using Matrix=vector<Row>;
using Bits=__uint128_t;
struct Term{int z,odd;};
using Groups=array<vector<Term>,45>;
struct Prep{Groups init,p;Row delta;};
int mod(int x){return (x+83)%83;}
void take(Pair &a,Pair b){a[0]=min(a[0],b[0]);a[1]=min(a[1],b[1]);}
Pair add(Pair a,Pair b){return {a[0]+b[0],a[1]+b[1]};}
bool good(int x,int b){
    return x<30 || (b && (x<32 || (x>=36 && x<=38) || (x>=41 && x<=43) || x==55 || x==56 || x==60));
}
Bits ok[2][83][2];
void prepare(){
    for(int i=0;i<2;i++)for(int x=0;x<83;x++)for(int odd=0;odd<2;odd++)
        for(int s=0;s<83;s++)if(good(mod(x+(odd?-s:s)),i))ok[i][x][odd]|=Bits(1)<<s;
}
Prep compile(const Matrix& rows,string d){
    Prep w;
    for(auto &row:rows){
        int count[5]={},last[45]={},res[45]={};
        for(int t=0;t<int(row.size());t++){
            int j=d[t%d.size()]%5,r=count[j]++,k=9*j+r%9;
            res[k]=mod(row[t]-res[k]);
            w.p[k].push_back({res[k],r/9%2});
            if(r<9)w.init[k].push_back({row[t],0});
            else w.delta.push_back(mod(row[t]-last[k]));
            last[k]=row[t];
        }
    }
    return w;
}
Pair countGroup(const Groups& g,int a,int b){
    Pair out={};
    for(auto &slot:g)if(!slot.empty()){
        for(int v=0;v<2;v++){
            // best attainable number of successes on 83 seeds at once
            Bits reach[160];reach[0]=(Bits(1)<<83)-1;
            int peak=0;
            for(auto t:slot){
                Bits mask=ok[v][(a*t.z+b*t.odd)%83][t.odd];
                reach[peak+1]=reach[peak]&mask;
                for(int i=peak;i>0;i--)reach[i]|=reach[i-1]&mask;
                peak+=reach[peak+1]!=0;
            }
            out[v]+=int(slot.size())-peak;
        }
    }
    return out;
}
struct Oracle{
    vector<Matrix> groups;
    // A group contains the chronological visits for one slot, per panel.
    Oracle(const Matrix& rows,string d){
        groups.resize(45);
        for(auto &row:rows)for(int j=0;j<5;j++){
            Row visits;
            for(int t=0;t<int(row.size());t++)if(d[t%d.size()]%5==j)visits.push_back(row[t]);
            for(int k=0;k<9;k++){
                Row chain;
                for(int i=k;i<int(visits.size());i+=9)chain.push_back(visits[i]);
                if(chain.size())groups[5*k+j].push_back(chain);
            }
        }
    }
    // Independent scalar recursion for each possible seed. Count both
    // banks via separate byte tables. For C only the first entry varies.
    Pair score(int a,int b,bool plain){
        Pair out={};
        for(auto &g:groups)if(!g.empty()){
            int miss[2][83]={};
            for(auto &chain:g){
                int y[83];
                for(int s=0;s<83;s++)y[s]=s;
                for(int t=0;t<int(chain.size());t++){
                    int x=(a*chain[t]+(t?b:0))%83;
                    if(!plain && t){
                        int z=mod(x-a*chain[t-1]%83);
                        out[0]+=z>=30;
                        out[1]+=z>=30 && string_view("!\"'(),-.:;?").find(char(z+3))==string_view::npos;
                        continue;
                    }
                    for(int s=0;s<83;s++){
                        int z=x-y[s];
                        z+=z<0?83:0;
                        y[s]=z;
                        miss[0][s]+=z>29;
                        miss[1][s]+=z>31 && !(z>=36 && z<=38) && !(z>=41 && z<=43) && !(z==55||z==56||z==60);
                    }
                }
            }
            for(int v=0;v<2;v++)out[v]+=*min_element(miss[v],miss[v]+83);
        }
        return out;
    }
};
Pair fixed(const Row& delta,int a,int b){
    Pair x={};
    for(int z:delta)for(int i=0;i<2;i++)x[i]+=!good((a*z+b)%83,i);
    return x;
}
int main(){
    auto start=chrono::steady_clock::now();
    prepare();
    int r,h;
    string tag,d,f;
    long long num=0;
    while(cin>>tag>>r>>h>>d>>f){
        Matrix rows(r);
        int total=0;
        for(auto &row:rows){int n;cin>>n;row.resize(n);total+=n;for(int &x:row)cin>>x;}
        if(r==1)continue;
        if(!h){
            // y=17*C+58, inverse multiplier 44 since 44*17=1 mod 83.
            for(auto &row:rows)for(auto &x:row)x=(17*x+58)%83;
            int a=44,b=f=="C"?0:mod(-44*58%83);
            auto w=compile(rows,d);
            Pair v=f=="P"?countGroup(w.p,a,b):add(countGroup(w.init,a,b),fixed(w.delta,a,b));
            assert(v[0]==0 && v==Oracle(rows,d).score(a,b,f=="P"));
            continue;
        }
        cout<<tag<<" "<<total;
        for(string driver:{"book_s_a","tripping_extreme"})for(int rev=0;rev<2;rev++){
            auto w=compile(rows,driver);
            Oracle alt(rows,driver);
            Pair C={9999,9999},P=C;
            for(int a=1;a<83;a++){
                auto init=countGroup(w.init,a,0);
                for(int b=0;b<83;b++){
                    auto x=add(init,fixed(w.delta,a,b));
                    auto y=countGroup(w.p,a,b);
                    assert(x==alt.score(a,b,false));
                    assert(y==alt.score(a,b,true));
                    num+=2;
                    take(C,x);take(P,y);
                }
            }
            cout<<" "<<C[0]<<" "<<C[1]<<" "<<P[0]<<" "<<P[1];
            reverse(driver.begin(),driver.end());
        }
        cout<<endl;
    }
    cerr<<num<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
