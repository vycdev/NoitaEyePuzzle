// Primary and independent replay. All exported buffers use contiguous rows.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstring>

using u8 = uint8_t;
using Bits = unsigned __int128;
constexpr int N=82, L=140;
static Bits bit(int v) { return Bits(1)<<v; }
static int pop(Bits v) { return __builtin_popcountll(v)+__builtin_popcountll(v>>64); }

// Direct character scan, direct inverse table, byte flags for distinct codes.
// Check the entire expected separator vector, if supplied, on both traversals.
extern "C" int check(int m, int h, int panels, const u8* len, const u8* y,
                     const u8* forward, const u8* inverse, int nk, const u8* keys,
                     int capacity, int planted, const u8* truth, int* result) {
    assert(m<=N && h<=L && panels<=9);
    struct Record { Bits before; int next; };
    Record table[L][N];
    for(int k=0;k<nk;k++){
        const u8* key=keys+k*h;
        Bits verify[N]={};
        int first[N]={}, total=0;
        for(int s=0;s<m;s++){
            bool seen[N]={};
            seen[s]=true;
            int n=1, fail=0, pos=0;
            for(int p=0;p<panels;p++){
                int b=0;
                for(int t=0;t<len[p];t++){
                    int x=inverse[b*m+y[p*h+t]]-key[t-b];
                    if(x<0) x+=m;
                    pos++;
                    if(s==planted && (x==s)!=bool(truth[p*h+t])) return 1;
                    if(x==s) b=t+1;
                    else if(!seen[x]){
                        seen[x]=true;
                        if(++n==capacity+1) fail=pos;
                    }
                }
            }
            result[2*s]=n;
            result[2*s+1]=fail;
        }
        // Independent segment scan. Invert forward maps by indexing by output.
        // Store the union *before* each first hit, and next word offset or end.
        Bits letters[L];
        u8 at[L][L];
        for(int p=0;p<panels;p++){
            int size=len[p];
            for(int b=0;b<size;b++){
                int z[N];
                for(int i=0;i<m;i++) z[forward[b*m+i]]=i+m;
                Bits mask=0;
                for(int j=0;j<size-b;j++){
                    int r=(z[y[p*h+b+j]]-key[j])%m;
                    at[b][j]=r;
                    if(!(mask&bit(r))){
                        table[b][r]={mask,b+j+1};
                        mask |= bit(r);
                    }
                }
                letters[b]=mask;
                for(int s=0;s<m;s++) if(!(mask&bit(s))) table[b][s]={mask,size};
            }
            for(int s=0;s<m;s++){
                for(int b=0;b<size;){
                    auto w=table[b][s];
                    bool hit=(letters[b]&bit(s))!=0;
                    if(s==planted){
                        int e=b;
                        while(e<size && !truth[p*h+e]) ++e;
                        if((e<size)!=hit || std::min(e+1,size)!=w.next) return 2;
                    }
                    Bits next=verify[s]|w.before;
                    if(!first[s] && pop(next)>=capacity){
                        // Recover the first contradiction by scanning only the crossing segment.
                        for(int t=b;t<w.next-int(hit);t++){
                            verify[s]|=bit(at[b][t-b]);
                            if(pop(verify[s])>=capacity){first[s]=total+t+1;break;}
                        }
                    }
                    verify[s]=next;
                    b=w.next;
                }
            }
            total+=size;
        }
        for(int s=0;s<m;s++){
            if((verify[s]&bit(s)) || pop(verify[s])+1!=result[2*s] || first[s]!=result[2*s+1]) return 4;
        }
        result+=2*m;
    }
    return 0;
}

// X4 simulation. Moving deck is a top card and circular tail, never physically rotated.
extern "C" void forks(int n, int reader, int c3, const u8* deck, const u8* maps,
                      const u8* texts, const u8* chart, const u8* digits, u8* out){
    int slot[83];
    for(int i=0;i<83;i++) slot[deck[i]]=i;
    for(int i=0;i<n;i++){
        for(int q=0;q<2;q++){
            const u8* text=texts+(2*i+q)*80;
            u8* row=out+(2*i+q)*80;
            u8 tail[82];
            memcpy(tail,deck+1,82);
            int top=deck[0], offset=0;
            if(c3 && top!=5){
                tail[slot[5]-1]=top;
                top=5;
            }
            int b=0;
            for(int t=0;t<80;t++){
                int y=maps[82*b+(chart[31*i+text[t]]+digits[80*i+t-b])%82];
                if(text[t]==30) b=t+1;
                if(reader==0) top=deck[y+(slot[top]<=y)];
                else {
                    int r=(offset+y)%82;
                    int old=top;
                    top=tail[r];
                    tail[r]=old;
                    if(reader==2) offset=(r+1)%82;
                }
                row[t]=top;
            }
        }
    }
}
