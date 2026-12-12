// Reference differences, explicit scales and rotated translation masks.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <array>
using namespace std;
using bits = unsigned __int128;
using Row = vector<int>;
using Packet = vector<Row>;
const bits full = (bits(1)<<83)-1;
int mod(int x){return (x%83+83)%83;}
bits possible[3][83];

Packet differences(const Packet &x,int mode,int a,int b){
    Packet cols(135);
    for(const auto &row:x){
        Row wire,plain;
        for(int t=0;t<int(row.size());t++){
            wire.push_back(mod(row[t]-x[4][t]));
            int p=wire.back();
            if(t>=4)p-=a*((mode&2)?plain:wire)[t-4];
            if(t>=33)p-=b*((mode&1)?plain:wire)[t-33];
            plain.push_back(mod(p));
            cols[t].push_back(plain.back());
        }
    }
    return cols;
}
bool ok(const Packet &cols,int bank,int scale,int begin,int end){
    for(int t=begin;t<end;t++){
        bits choices=full;
        for(int v:cols[t]) choices &= possible[bank][v*scale%83];
        if(!choices) return false;
    }
    return true;
}
void solve(const Packet &x,int mode){
    int counts[3][2]={};
    for(int a=0;a<83;a++)for(int b=0;b<83;b++){
        auto cols=differences(x,mode,a,b);
        for(int bank=0;bank<3;bank++)for(int scale=1;scale<83;scale++){
            if(!ok(cols,bank,scale,66,135))continue;
            counts[bank][1]++;
            counts[bank][0]+=ok(cols,bank,scale,0,66);
        }
    }
    for(auto &z:counts)cout<<z[0]<<" "<<z[1]<<" ";
    for(int a:{-1,1})for(int b:{-1,1}){
        auto cols=differences(x,mode,a,b);
        for(int bank=0;bank<3;bank++){
            int total=0,late=0;
            for(int t=0;t<135;t++){
                int best=9;
                for(int offset=0;offset<83;offset++){
                    int bad=0;
                    for(int v:cols[t])bad+=!(possible[bank][0]>>(mod(offset+v))&1);
                    best=min(best,bad);
                }
                total+=best;
                if(t>=66)late+=best;
            }
            cout<<total<<" "<<late<<" ";
        }
    }
    cout<<"\n";
}
int main(){
    for(int k=0;k<3;k++){
        int n,v;cin>>n;
        bits m=0;
        while(n--){cin>>v;m|=bits(1)<<v;}
        for(int i=0;i<83;i++)possible[k][i]=((m>>i)|(m<<(83-i)))&full;
    }
    for(int i=0;i<25;i++){
        Packet x(9);
        for(auto &row:x){
            int n;cin>>n;
            row.resize(n);
            for(auto &v:row)cin>>v;
        }
        assert(cin && x[4].size()==135);
        if(i==24){for(int mode=0;mode<4;mode++)solve(x,mode);}
        else{
            int mode,a,b,s;cin>>mode>>a>>b>>s;
            auto cols=differences(x,mode,a,b);
            for(int bank=0;bank<3;bank++)assert(ok(cols,bank,s,0,135));
        }
    }
}
