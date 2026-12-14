#include "replay.cpp"
// Independent scan. Each wire offset gets its own trial at every character
// offset. No canonical prefix or source-triple shortcut.
extern "C" int audit_inside(const Byte* deck,const Byte* wire,int prev,
                           const Byte* text,int n,int cap,int64_t* out){
    int hits=0;
    for(int s=0;s+24<=64;s++){
        Byte block[32];
        copy(wire+s,wire+s+24,block);
        // Only the first 24 transitions below are queried. Supply distinct
        // dummy successors to the 32-entry table at the terminal edge.
        for(int i=24;i<32;i++) block[i]=(block[i-1]+1)%83;
        Test t(deck,block,s?wire[s-1]:prev);
        for(int i=0;i<=n-24;i++){
            int first[30]; fill(first,first+30,-1);
            Options sets[30];
            unsigned repeat=0;
            bool ok=true;
            for(int j=0;j<24;j++){
                int c=text[i+j];
                if(first[c]<0) first[c]=j;
                else {
                    if(repeat&(1u<<c)) sets[c].advance(t.prev[j],block[j]);
                    else{sets[c]=t.after[first[c]][j];repeat|=1u<<c;}
                    if(!sets[c].count){ok=false;break;}
                }
            }
            if(ok){
                if(hits>=cap) return -1;
                out[hits++]=64*i+s;
            }
        }
    }
    return hits;
}
