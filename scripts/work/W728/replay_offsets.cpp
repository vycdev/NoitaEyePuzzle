// Independent screen. For each endpoint letter, traverse its occurrences via
// bit sets and precomputed column masks. Keep short sorted lists of largest weights.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Mask=uint64_t;
struct Top {
    int x[8];
    void insert(int k, int v){
        int j=k-1;
        if(x[j]>=v) return;
        while(j && x[j-1]<v) {
            x[j]=x[j-1];
            --j;
        }
        x[j]=v;
    }
};
struct Column {
    Mask mask[83]{};
    int id[64]{},length;
    Column(int n) : length(n){
        for(int j=0;j<n;j++) {
            cin>>id[j];
            mask[id[j]]|=Mask(1)<<j;
        }
    }
    int penalty(const char* offset,int m) const{
        Mask rows[27]{};
        Top cols[83];
        Mask active=0,seen=0;
        int n=0,idx[64];
        for(int j=0;j<length;j++){
            int r=offset[j*4]-65;
            rows[r]|=Mask(1)<<j;
            active|=Mask(1)<<r;
            int c=id[j];
            if(!(mask[c]&seen)){
                idx[n++]=c;
                cols[c].x[0]=cols[c].x[1]=0;
            }
            seen|=Mask(1)<<j;
        }
        int rowmass=0, extra=0;
        for(;active;active&=active-1) {
            Mask positions=rows[__builtin_ctzll(active)];
            Top weights{};
            while(positions){
                int column=id[__builtin_ctzll(positions)];
                int cnt=__builtin_popcountll(positions&mask[column]);
                positions&=~mask[column];
                weights.insert(4*m,cnt);
                cols[column].insert(m,cnt);
            }
            int gain=0;
            for(int j=0;j<3*m;j++) rowmass+=weights.x[j];
            for(int j=3*m;j<4*m;j++) gain+=weights.x[j];
            extra=max(extra,gain);
        }
        int colmass=0;
        for(int j=0;j<n;j++) for(int k=0;k<m;k++) colmass+=cols[idx[j]].x[k];
        return length-min(rowmass+extra,colmass);
    }
};
int main(){
    ios::sync_with_stdio(false); cin.tie(nullptr);
    string book;
    int jobs;
    cin>>book>>jobs;
    for(int j=0;j<jobs;j++){
        int n,m;
        cin>>n>>m;
        Column first((n+3)/4), fourth(n/4);
        assert(cin);
        string scores(book.size()+1-n,'\0');
        for(int i=0;i<int(scores.size());i++) {
            scores[i]=first.penalty(book.c_str()+i,m)+fourth.penalty(book.c_str()+i+3,m);
            if((i&65535)==0 && clock()>900.0*CLOCKS_PER_SEC) return 2;
        }
        cout.write(scores.data(),scores.size());
    }
    cerr<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
