#include <algorithm>
#include <numeric>
#include <cassert>
using namespace std;
using B=unsigned char;

// Start with L = marker + x. Advancing its gap swaps two adjacent
// values in F-to-L. Test the orbit from row zero, independent of marker.
extern "C" int inverse(const B* x,int n,int marker,B* gaps){
    int a[256],pos[256],hits=0;
    assert(n>=0 && n<255);
    iota(a,a+n+1,0);
    auto value=[&](int i){return i?int(x[i-1]):marker;};
    stable_sort(a,a+n+1,[&](int i,int j){return value(i)<value(j);});
    for(int i=0;i<=n;i++) pos[a[i]]=i;
    int p=pos[0];
    for(int g=0;g<=n;g++){
        int i=0,len=0;
        do{i=a[i];len++;}while(i);
        if(len==n+1) gaps[hits++]=g;
        if(g<n) swap(a[p],a[pos[g+1]]);
    }
    return hits;
}
