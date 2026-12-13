// Backwards multiset enumeration without grouping insertion blocks.
// A mask bit marks a pair of b values that still look alike.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
using namespace std;
using mask=unsigned;
constexpr mask ALL=(1u<<28)-1;
int N,D,S[7],size_[7],weights[7][8],word[8],freq[7];
long long totals[2][8],targets,paths;
mask same[7][7][7][7];

int classes(mask m) {
    int k=0,ans=0;
    for(int i=0;i<8;i++){
        ans+=!(m & (((1u<<i)-1)<<k));
        k+=i;
    }
    return ans;
}

mask ties(const int* score) {
    mask v=0;
    int bit=0;
    for(int b=0;b<8;++b)for(int j=0;j<b;++j) {
        v|=mask(score[b]==score[j])<<bit++;
    }
    return v;
}

mask rankeq(int x){
    if(!freq[x]) return ALL;
    int r[8]={};
    for(int y=0;y<D;y++) if(freq[y] && x!=y) {
        for(int b=0;b<8;++b) {
            pair<int,int> a{freq[x]*weights[x][b],-x};
            pair<int,int> c{freq[y]*weights[y][b],-y};
            r[b]+=a<c;
        }
    }
    return ties(r);
}
void test(){
    ++targets;
    mask possible=ALL;
    for(int x=0;x<D;++x) for(int y=x+1;y<D;++y)
        for(int i=1;i<=size_[x];++i) for(int j=1;j<=size_[y];++j)
            possible&=same[x][y][i][j];
    if(possible) return;
    int t=0;
    for(int x=0;x<D;++x) for(int i=0;i<size_[x];++i) word[t++]=x;
    assert(t==6);
    do {
        ++paths;
        mask order=ALL,emit=ALL;
        // Walk backwards. Clear comparison bits belonging to each
        // post-state, then rank at the pre-state of that same emission.
        copy(size_,size_+D,freq);
        for(int i=5;i>=0;--i) {
            int x=word[i];
            for(int y=0;y<D;++y) if(freq[y] && y!=x) {
                int l=min(x,y),h=max(x,y);
                order&=same[l][h][freq[l]][freq[h]];
            }
            --freq[x];
            emit&=rankeq(x);
        }
        if(!order) {
            totals[0][D]++;
            assert(emit);
            copy(size_,size_+D,freq);
            for(int x=0;x<D;++x) if(!(emit&rankeq(x))) totals[1][D]++;
        }
    }while(next_permutation(word,word+6));
}
void compose(int x,int left) {
    if(x==D) {
        if(!left)test();
        return;
    }
    for(int n=1;n<=left-(D-x-1);++n) {
        size_[x]=n;
        compose(x+1,left-n);
    }
}
void subsets(int i,int low) {
    if(i==D) {
        compose(0,6);
        return;
    }
    for(int x=low;x<=N-D+i;++x) {
        for(int b=0;b<8;++b) weights[i][b]=1+(x+b+1)%9;
        for(int y=0;y<i;++y)
            for(int f=1;f<=7-D;++f)for(int g=1;f+g<=8-D;++g) {
                int key[8];
                for(int b=0;b<8;++b) key[b]=f*weights[y][b]>=g*weights[i][b];
                same[y][i][f][g]=ties(key);
            }
        subsets(i+1,x+1);
    }
}
int main(){
    for(int n:{26,29}) {
        N=n;
        for(auto &row:totals)fill(row,row+8,0);
        // d=6 leaves no repeats and at most six distinct cyclic orders.
        for(D=2;D<=5;++D) subsets(0,0);
        for(int m=0;m<2;++m) {
            cout<<N<<" "<<m;
            for(int i=2;i<=5;++i) cout<<" "<<totals[m][i];
            cout<<endl;
        }
    }
    cout<<targets<<" "<<paths<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
