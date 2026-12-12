// Sweep all alignments including diagonals that begin or end inside a panel.
#include <algorithm>
#include <vector>
#include <cstdint>
using B=unsigned char;
using U=uint64_t;
extern "C" void trim(const B *text,const int *ends,int nr,const B *y,int w,int *result){
    int prev[256],last[83];
    std::fill(last,last+83,-1);
    for(int i=0;i<w;i++){
        prev[i]=last[y[i]];
        last[y[i]]=i;
    }
    for(int r=0,base=0;r<nr;base=ends[r++]){
        for(int d=base-w+1;d<ends[r];d++){
            int left=std::max(0,base-d),right=std::min(w,ends[r]-d);
            int pure=left,alt=left,a=-1,b=-1;
            for(int j=left;j<right;j++){
                int k=prev[j];
                if(k>=pure && text[d+k]!=text[d+j]) pure=k+1;
                if(text[d+j]){
                    if(b>=alt && y[b]==y[j]) alt=b+1;
                    if(a>=alt && y[a]!=y[j]) alt=a+1;
                    a=b;b=j;
                }
                alt=std::max(alt,pure);
                result[pure]=std::max(result[pure],j+1);
                result[w+alt]=std::max(result[w+alt],j+1);
            }
        }
    }
    for(int i=1;i<w;i++){
        result[i]=std::max(result[i-1],result[i]);
        result[w+i]=std::max(result[w+i-1],result[w+i]);
    }
}

// Independent offset-bitset existence test at each frontier and its successor.
// Uses every pair of equal signs, and checks alternation on survivors alone.
extern "C" int exists_at(const B *text,const int *ends,int nr,const B *y,int w,int alt) {
    std::vector<std::pair<int,int>> eq;
    for(int i=0;i<w;i++) for(int j=0;j<i;j++) if(y[i]==y[j]) eq.emplace_back(i,j);
    for(int r=0,start=0;r<nr;start=ends[r++]){
        int n=ends[r]-start;
        if(n<w) continue;
        std::vector<U> cells(n);
        U bits=0;
        for(int j=n-1;j>=0;j--) cells[j]=bits=bits*2+text[start+j];
        for(int s=0;s+w<=n;s+=64){
            U ok=~U(0)>>(64-std::min(64,n-s-w+1));
            for(auto p:eq){
                ok&=~(cells[s+p.first]^cells[s+p.second]);
                if(!ok) break;
            }
            if(!alt && ok) return 1;
            while(ok){
                int t=start+s+__builtin_ctzll(ok);
                ok&=ok-1;
                int phase[2]={-1,-1},q=0;
                bool success=true;
                for(int i=0;i<w;i++) if(text[t+i]){
                    int &v=phase[q%2];
                    if(v<0) v=y[i];
                    if(y[i]!=v || phase[0]==phase[1]) {success=false;break;}
                    q++;
                }
                if(success) return 1;
            }
        }
    }
    return 0;
}
