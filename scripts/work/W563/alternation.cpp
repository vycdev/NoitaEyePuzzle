// Unlimited interior omissions. Decisions are made at verse gaps only.
#include <vector>
#include <algorithm>
#include <cstdint>
#include <cassert>
using B=unsigned char;
using U=uint64_t;
struct Match { U lo,hi,bits[3]; };
static std::vector<Match> matches;

struct Walk {
    const B *x,*y;
    int n,w;
    int previous[192],remaining[192];
    int kept[192];
    // Walk the original source. At a gap, try keeping it if its equality
    // history agrees. Continue the loop to drop the gap when legal.
    void visit(int start,int t,int i,int k){
        while(i<w && t+w-i<=n){
            if(x[t]){
                bool fits=k<2 ? previous[i]<0 && remaining[i]>0 : previous[i]==kept[k-2];
                if(fits && (k==0 || y[i]!=y[kept[k-1]])){
                    kept[k]=i;
                    visit(start,t+1,i+1,k+1);
                }
                if(!i) return;
                ++t;
            }else{
                if(k && y[i]==y[kept[0]]) return;
                if(k>=2 && y[i]==y[kept[1]]) return;
                ++t; ++i;
            }
        }
        if(i==w && k>=4){
            Match m{U(start),U(t),{}};
            for(int j=0;j<k;j++) m.bits[kept[j]/64]|=U(1)<<(kept[j]%64);
            matches.push_back(m);
        }
    }
    void run(){
        for(int i=0;i<w;i++){
            previous[i]=-1; remaining[i]=0;
            for(int j=0;j<i;j++) if(y[i]==y[j]) previous[i]=j;
            for(int j=i+1;j<w;j++) remaining[i]+=y[i]==y[j];
        }
        for(int t=0;t+w<=n;t++) visit(t,t,0,0);
    }
};

// Independently index the reversed verse by the number of letters passed.
// Once two boundaries are kept, every further boundary is forced by the
// next equal position two boundaries back. Check its availability by rank.
void backward(const B *x,int n,const B *wire,int w){
    std::vector<int> gaps,letters,at(n+1,-1),rank(n);
    for(int t=0;t<n;t++){
        rank[t]=letters.size();
        if(x[n-1-t]) {at[rank[t]]=t;gaps.push_back(t);}
        else letters.push_back(t);
    }
    int first[192],next[192],seen[83],pos[192];
    std::fill(seen,seen+83,-1);
    for(int i=0;i<w;i++){
        int v=wire[w-1-i];
        first[i]=seen[v]<0;
        if(!first[i]) next[seen[v]]=i;
        seen[v]=i; next[i]=w;
    }
    int g=0;
    for(int t=0;t+w<=n;t++){
        while(g<(int)gaps.size() && gaps[g]<t) g++;
        int base=rank[t];
        for(int a=g;a<(int)gaps.size();a++){
            if(x[n-1-t] && a>g) break;
            int i=rank[gaps[a]]-base;
            if(i>=w-3) break;
            if(!first[i] || next[i]==w) continue;
            for(int b=a+1;b<(int)gaps.size();b++){
                int j=rank[gaps[b]]-base+1;
                if(j>=next[i]) break;
                if(!first[j] || next[j]==w) continue;
                pos[0]=i; pos[1]=j;
                int k=2;
                bool ok=true;
                while(true){
                    int h=next[pos[k-2]];
                    int other=next[pos[k-1]];
                    if(h==w) {ok=other==w;break;}
                    if(other<=h || h<=pos[k-1]+1 || base+h-k>=(int)at.size() || at[base+h-k]<0){
                        ok=false;break;
                    }
                    pos[k++]=h;
                }
                if(!ok || k<4 || base+w-k>(int)letters.size()) continue;
                int end=pos[k-1]==w-1?at[base+w-k]:letters[base+w-k-1];
                Match m{U(n-1-end),U(n-t),{}};
                for(int q=0;q<k;q++){
                    int bit=w-1-pos[q];
                    m.bits[bit/64]|=U(1)<<(bit%64);
                }
                matches.push_back(m);
            }
        }
    }
}
extern "C" int alternate(const B *x,int n,const B *wire,int w,int rev,Match **dst){
    assert(w<192);
    matches.clear();
    if(rev) backward(x,n,wire,w);
    else Walk{x,wire,n,w}.run();
    *dst=matches.data();
    return matches.size();
}
