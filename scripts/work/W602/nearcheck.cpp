#include <algorithm>
#include <cassert>
#include <vector>
#include <numeric>
using namespace std;

// A symbol's kth copy in a word receives one vote from that word.
// Collect the votes literally, without a bitset or intersection shortcut.
struct Vote{
    int rank[83][20]{},freq[83]{};
    int eval(int *size,int *ix,int k,int *prev,const unsigned char *z,int *start){
        int l=size[ix[k]],f=0;
        int all[136],num=0;
        for(int p=k;p>=0;p=prev[p]){
            ++f;
            for(int j=start[p];j<start[p]+l;j++){
                int x=z[j],layer=freq[x]++;
                if(rank[x][layer]<0){rank[x][layer]=num;all[num++]=0;}
                all[rank[x][layer]]++;
            }
            for(int j=start[p];j<start[p]+l;j++)freq[z[j]]=0;
        }
        for(int p=k;p>=0;p=prev[p]){
            for(int j=start[p];j<start[p]+l;j++){
                int x=z[j];rank[x][freq[x]++]=-1;
            }
            for(int j=start[p];j<start[p]+l;j++)freq[z[j]]=0;
        }
        sort(all,all+num,greater<int>());
        return f*l-accumulate(all,all+l,0);
    }
    Vote(){for(auto& r:rank)fill(r,r+20,-1);}
};
extern "C" void auditnear(int n,int width,int nz,const unsigned char *wires,int *tag,int *size,
                         int nw,int *windows,int *pr,int *out){
    Vote vote;
    int ix[136],prev[136],start[136],finals[136];
    vector<int> last(n,-1);
    fill(out,out+nz,999);
    for(int q=nw-1;q>=0;q--){
        int lo=windows[2*q],hi=windows[2*q+1],m=hi-lo;
        for(int x=lo;x<hi;x++){
            int t=x-lo;
            if(pr)while(t && pr[ix[t-1]]>pr[x]){ix[t]=ix[t-1];t--;}
            ix[t]=x;
        }
        int len=0,nf=0;
        for(int j=0;j<m;j++){
            start[j]=len;len+=size[ix[j]];
            int x=tag[ix[j]];
            prev[j]=last[x];last[x]=j;
        }
        assert(len==width);
        for(int j=m-1;j>=0;j--){
            int x=tag[ix[j]];
            if(last[x]==j && prev[j]>=0)finals[nf++]=j;
            last[x]=-1;
        }
        for(int i=0;i<nz;i++){
            int s=0;
            for(int h=0;h<nf && s<out[i];h++)s+=vote.eval(size,ix,finals[h],prev,wires+i*width,start);
            out[i]=min(out[i],s);
        }
    }
}
