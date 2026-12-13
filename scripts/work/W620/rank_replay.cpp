// Second rank count. Assign a multiset to physical sites in lexical order.
// Compute a bitmap of forbidden cells, then dilate it by the window length.
// Direct Cartesian products for all length cases and selected sum partitions.
// The full sum recount uses a different cut and indexes the opposite half.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using U=uint64_t;
struct Cells {U low,mid,high;};
struct Marks {U x[18];};
int n[9],w[9][135],height[9][15],values[15],lengths[15];
Cells bad[9][15][15][16];
U valid[9][2];
alignas(64) U patterns[1152][40];

void setup(int k){
    for(int p=0;p<9;++p){
        int q=n[p]/15;
        for(int s=0;s+k<=n[p];++s)valid[p][s/64]|=U(1)<<(s%64);
        for(int j=0;j<15;++j){
            int h=height[p][j]=q+(j<n[p]%15);
            for(int t=0;t<15;++t)for(int y=0;y<=t && q*t+y+h<=n[p];++y){
                U bits[3]={};
                for(int r=0;r<h;++r){
                    int c=w[p][q*t+y+(r+h*200-values[t])%h];
                    if((c>=lengths[t]+30 && c<lengths[t]+68) || c+83<lengths[t]+68){
                        int pos=15*r+j;
                        bits[pos/64]|=U(1)<<(pos%64);
                    }
                }
                bad[p][j][t][y]={bits[0],bits[1],bits[2]};
            }
        }
    }
}

vector<Marks> list_half(int mask,int first,int last,int k){
    vector<int> sites,weights;
    for(int j=0;j<15;++j)if(mask>>j&1)sites.push_back(j);
    for(int i=first;i<last;++i)weights.push_back(values[i]);
    int index[200]={};
    for(int i=last-1;i>=first;--i)index[values[i]]=i;
    int previous[9]={};
    if(first)for(int p=0;p<9;++p)
        for(int j=0;j<n[p]%15;++j)previous[p]+=!(mask>>j&1);
    vector<Marks> out;
    out.reserve(20160);
    do{
        int order[15],num[15]={};
        for(int j=0;j<int(weights.size());++j){
            int base=index[weights[j]];
            order[base+num[base]++]=sites[j];
        }
        Marks b{};
        for(int p=0;p<9;++p){
            int y=previous[p];
            U lo=0,mi=0,hi=0;
            for(int t=first;t<last;++t){
                int j=order[t];
                auto z=bad[p][j][t][y];
                lo|=z.low;mi|=z.mid;hi|=z.high;
                y+=j<n[p]%15;
            }
            // After 1,2,4 shifts each bit covers the next eight cells.
            for(int d:{1,2,4,k-8}){
                lo|=(lo>>d)|(mi<<(64-d));
                mi|=(mi>>d)|(hi<<(64-d));
                hi|=hi>>d;
            }
            b.x[p*2]=valid[p][0]&~lo;
            b.x[p*2+1]=valid[p][1]&~mi;
        }
        out.push_back(b);
    }while(next_permutation(weights.begin(),weights.end()));
    return out;
}

U direct(const vector<Marks>& a,const vector<Marks>& b){
    U count=0;
    for(auto& u:a)for(auto& v:b){
        U x=0;
        for(int i=0;i<18;++i)x|=u.x[i]&v.x[i];
        count+=x!=0;
    }
    return count;
}

U indexed(const vector<Marks>& a,const vector<Marks>& b){
    assert(b.size()==2520);
    for(auto& row:patterns)fill(row,row+40,0);
    for(int j=0;j<int(b.size());++j)
        for(int i=0;i<18;++i)for(U x=b[j].x[i];x;x&=x-1)
            patterns[i*64+__builtin_ctzll(x)][j>>6]|=U(1)<<(j%64);
    U count=0;
    for(auto& m:a){
        alignas(64) U seen[40]={};
        for(int i=0;i<18;++i)for(U x=m.x[i];x;x&=x-1){
            auto& row=patterns[i*64+__builtin_ctzll(x)];
            for(int j=0;j<40;++j)seen[j]|=row[j];
        }
        for(U x:seen)count+=__builtin_popcountll(x);
    }
    return count;
}

#ifndef INTERSECTION
int main(){
    int width,k,cut,selected;
    cin>>width>>k>>cut>>selected;
    assert(width==15 && k>=9 && k<=12);
    for(int i=0;i<15;++i)cin>>values[i]>>lengths[i];
    for(int p=0;p<9;++p){
        cin>>n[p];
        for(int i=0;i<n[p];++i)cin>>w[p][i];
    }
    setup(k);
    int parts=0;
    U total=0,hits=0;
    for(int s=1;s<32767;++s)if(__builtin_popcount(s)==cut && (selected<0 || selected==s)){
        ++parts;
        auto a=list_half(s,0,cut,k);
        auto b=list_half(s^32767,cut,15,k);
        total+=a.size()*b.size();
        hits+=(selected>=0 || cut==9)?direct(a,b):indexed(a,b);
        if(parts%1000==0)cerr<<"audit "<<k<<" "<<parts<<endl;
    }
    cout<<parts<<" "<<total<<" "<<hits<<endl;
}
#endif
