#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
using Wide=__int128;
using Hist=array<long long,83>;
using Block=array<int,3>;
struct Arm{int op;string words[3];};
Arm arms[18];
int len[9];

void write(Wide x){
    if(x>=10) write(x/10);
    cout<<int(x%10);
}
Block enc(Block x,int n,int t,const Arm& arm){
    for(int i=0;i<n;i++){
        auto& w=arm.words[i];
        x[i]+=w[t%w.size()]-'A';
    }
    if(arm.op==0){
        if(n>1) x[1]+=x[0];
        if(n>2){x[2]+=x[1];x[0]+=x[2];}
    }
    if(arm.op==1){
        if(n>2){x[0]+=x[2];x[2]+=x[1];}
        if(n>1) x[1]+=x[0];
    }
    for(auto& u:x) u%=83;
    return x;
}

void exact(const Arm& arm){
    // Histograms of independent neighbors. The units are per-cycle counts.
    long long internal[3]={},seam[3]={};
    for(int t=0;t<210;t++){
        Hist last{};
        for(int x=0;x<30;x++) for(int y=0;y<30;y++) for(int z=0;z<30;z++){
            auto a=enc({x,y,z},3,t,arm);
            internal[0]+=a[0]==a[1];
            internal[1]+=a[1]==a[2];
            last[a[2]]++;
        }
        for(int x=0;x<30;x++){
            seam[0]+=last[enc({x,0,0},1,t+1,arm)[0]];
            for(int y=0;y<30;y++){
                auto two=enc({x,y,0},2,t+1,arm);
                seam[1]+=last[two[0]];
                internal[2]+=two[0]==two[1];
                for(int z=0;z<30;z++) seam[2]+=last[enc({x,y,z},3,t+1,arm)[0]];
            }
        }
    }
    for(auto v:internal) cout<<v<<" ";
    for(auto v:seam) cout<<v<<" ";
    cout<<"\n";
}

void solve(const vector<int>& s){
    int n=s.size();
    constexpr int full=(1<<18)-1;
    vector<vector<int>> flags(9);
    for(int i=0;i<9;i++) flags[i].resize(n-len[i]+1);
    // Each shorter payload shares the intact groups, but has its own tail.
    for(int j=0;j<=n-*min_element(len,len+9);j++) for(int m=0;m<18;m++){
        int prev[64];
        prev[0]=-1;
        int valid=0;
        while(valid<45 && j+3*valid+2<n){
            int i=j+3*valid;
            auto x=enc({s[i],s[i+1],s[i+2]},3,valid,arms[m]);
            if(x[0]==prev[valid] || x[0]==x[1] || x[1]==x[2]) break;
            prev[++valid]=x[2];
        }
        for(int i=0;i<9;i++){
            int t=len[i]/3,w=len[i]%3;
            if(j+len[i]>n || t>valid) continue;
            if(w){
                int pos=j+3*t;
                auto q=enc({s[pos],w==2?s[pos+1]:0,0},w,t,arms[m]);
                if(prev[t]==q[0] || (w==2 && q[0]==q[1])) continue;
            }
            flags[i][j]|=1<<m;
        }
    }
    // Zeta transform gives #windows surviving every arm in each subset.
    vector<Wide> products(full+1,1);
    for(auto& f:flags){
        vector<int> freq(full+1);
        for(int value:f) freq[value]++;
        for(int step=1;step<=full;step*=2)
            for(int j=0;j<=full;j+=2*step)
                for(int z=j;z<j+step;z++) freq[z]+=freq[z+step];
        for(int j=0;j<=full;j++) products[j]*=freq[j];
    }
    Wide total=0;
    for(int j=1;j<=full;j++)
        total+=__builtin_parity(j)?products[j]:-products[j];
    assert(total>=0 && total<=products[0]);
    write(total);cout<<" ";write(products[0]);
    for(int m=0;m<18;m++){cout<<" ";write(products[1<<m]);}
    cout<<"\n";
    for(auto& f:flags){
        map<int,int> counts;
        for(int value:f) counts[value]++;
        for(auto p:counts) cout<<p.first<<" "<<p.second<<" ";
        cout<<"\n";
    }
    cout.flush();
}
int main(){
    for(auto& arm:arms) cin>>arm.op>>arm.words[0]>>arm.words[1]>>arm.words[2];
    for(auto& l:len) {cin>>l;assert(l>0 && l<=135);}
    for(auto& arm:arms) exact(arm);
    int n;
    while(cin>>n){
        assert(n>135 && n<=3654);
        vector<int> s(n);
        for(auto& x:s) cin>>x;
        solve(s);
    }
}
