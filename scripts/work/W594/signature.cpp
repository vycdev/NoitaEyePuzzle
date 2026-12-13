#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <cstring>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int lengths[]={8,16,25,34,64,97,135};
using Byte=unsigned char;
using Line=array<Byte,135>;
struct Count{
    int windows=0,large=1,r=-1,s=-1,i=-1,j=-1;
    long long unique=0,pairs=0,tied=0;
};
Count stats[2][7];
int mult[]={2,3,5,7,9,11,13,17};
int main(){
    clock_t start=clock();
    int r,n;
    Byte jump[64][82];
    for(int k=0;k<64;k++) for(int x=0;x<82;x++) jump[k][x]=(mult[k/8]*x+k%8+1)%82;
    while(cin>>r>>n){
        vector<int> t(n);
        for(auto &x:t) cin>>x;
        for(int s=0;s+8<=n;s++){
            int cap=min(135,n-s);
            Line rows[3][64];
            for(int k=0;k<64;k++){
                Byte a[82],b[82],last[82]={},names[82]={},m=0;
                iota(a,a+82,0);
                for(int x=0;x<82;x++) b[x]=81-x;
                for(int z=0;z<cap;z++){
                    int x=t[s+z];
                    int u=a[x],v=b[x];
                    assert(u+v==81);
                    rows[0][k][z]=u;
                    rows[1][k][z]=last[u]?z+1-last[u]:0;
                    last[u]=z+1;
                    if(!names[v]) names[v]=++m;
                    rows[2][k][z]=names[v];
                    swap(a[x],a[jump[k][x]]);
                    swap(b[x],b[(mult[k/8]*x+1+k%8)%82]);
                }
            }
            int group[7][64];
            for(int mode=0;mode<3;mode++){
                int order[64];
                iota(order,order+64,0);
                auto &w=rows[mode];
                sort(order,order+64,[&](int a,int b){return memcmp(w[a].data(),w[b].data(),cap)<0;});
                int common[65]={};
                for(int k=1;k<64;k++) while(common[k]<cap &&
                        w[order[k]][common[k]]==w[order[k-1]][common[k]]) common[k]++;
                for(int h=0;h<7 && lengths[h]<=cap;h++){
                    auto &st=stats[mode==0?0:1][h];
                    if(mode<2) st.windows++;
                    int first=0;bool tie=false;
                    for(int end=1;end<=64;end++) if(common[end]<lengths[h]){
                        int size=end-first;
#ifdef LIST_TIES
                        if(mode==1 && lengths[h]>=64 && size>1)
                            for(int l=first;l<end;l++) for(int m=first;m<l;m++)
                                cout<<h<<" "<<r<<" "<<s<<" "<<order[l]<<" "<<order[m]<<"\n";
#endif
                        if(mode==0 || mode==1){
                            st.unique+=size==1;
                            st.pairs+=size*(size-1)/2;
                            tie|=size>1;
                            if(size>st.large){
                                st.large=size;st.r=r;st.s=s;st.i=order[first];st.j=order[first+1];
                            }
                        }
                        if(mode){
                            int repr=*min_element(order+first,order+end);
                            for(int z=first;z<end;z++){
                                if(mode==1) group[h][order[z]]=repr;
                                else assert(group[h][order[z]]==repr);
                            }
                        }
                        first=end;
                    }
                    if(mode<2) st.tied+=tie;
                }
            }
        }
        cerr<<r<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
    }
    for(auto &row:stats) for(auto &st:row)
        cout<<st.windows<<" "<<st.unique<<" "<<st.pairs<<" "<<st.tied<<" "<<st.large
            <<" "<<st.r<<" "<<st.s<<" "<<st.i<<" "<<st.j<<"\n";
    cout<<"cpu "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
