#include "stride.cpp"
// One bit per possible space mask. Consecutive appearances at unspaced
// positions i,j,k remain consecutive for that same letter after re-spacing.
using Block=uint64_t;
struct SpaceFilter {
    int m,words;
    vector<vector<Block>> ok;
    vector<array<int,32>> moves;
    vector<int> lengths;
    SpaceFilter(const Wire& w,const uint64_t* variants,int count):
          m(count),words((m+63)/64),ok(32768),moves(m),lengths(m){
        for(int j=0;j<m;j++) for(int t=0;t<32;t++)
            if(!(variants[j]>>t&1)) moves[j][lengths[j]++]=t;
        for(int z=2;z<32;z++) for(int y=1;y<z;y++) for(int x=0;x<y;x++){
            auto& bits=ok[x*1024+y*32+z];
            bits.resize(words);
            for(int j=0;j<m;j++){
                auto& p=moves[j];
                if(z>=lengths[j] || (w.later[p[z]][p[y]]&w.later[p[y]][p[x]]))
                    bits[j/64]|=Block(1)<<(j%64);
            }
        }
    }
};
extern "C" int space_scan(const U* deck,int prev,const U* wire,const U* text,int n,int sep,
                         const uint64_t* variants,int m,int cap,uint64_t* out,int64_t* stats){
    Wire w(N,deck,wire,prev,32);
    SpaceFilter filter(w,variants,m);
    int h=filter.words,hits=0;
    for(int len:filter.lengths) stats[0]+=max(0,n+1-len);
    vector<Block> bits(h);
    for(int i=0;i<n;i++){
        fill(bits.begin(),bits.end(),~Block(0));
        if(m%64) bits.back()=(Block(1)<<(m%64))-1;
        int previous[A],earlier[A];
        fill(previous,previous+A,-1);
        fill(earlier,earlier+A,-1);
        bool any=true;
        for(int j=0;j<32 && i+j<n && any;j++){
            int c=text[i+j];
            if(earlier[c]>=0){
                auto& row=filter.ok[earlier[c]*1024+previous[c]*32+j];
                Block live=0;
                for(int l=0;l<h;l++) live|=(bits[l]&=row[l]);
                any=live!=0;
            }
            earlier[c]=previous[c]; previous[c]=j;
        }
        if(!any) continue;
        for(int l=0;l<h;l++) while(bits[l]){
            int k=64*l+__builtin_ctzll(bits[l]);
            bits[l]&=bits[l]-1;
            if(i+filter.lengths[k]>n) continue;
            stats[1]++;
            uint64_t mask=variants[k];
            State s;
            int t=0,cursor=i;
            for(;t<32;t++){
                int c=(mask>>t&1)?sep:text[cursor++];
                if(s.step(c,t,w)) break;
            }
            if(t==32){
                if(hits>=cap) return -1;
                out[hits++]=(uint64_t(i)<<32)|mask;
            }
        }
    }
    return hits;
}
