#pragma once
#include "join.hpp"

namespace relabel {
using Word=uint64_t;
struct Best {
    int width=84,changes=31;
    I supported=0,consistent=0;
    void print()const{
        cout<<' '<<(width==84?-1:width)<<' '<<(changes==31?-1:changes)
            <<' '<<consistent<<' '<<supported;
    }
};
struct Digits {
    Word d[7]={};
    void add(Word carry) {
        for(int i=0;carry;++i){
            Word higher=d[i]&carry;
            d[i]^=carry;
            carry=higher;
        }
    }
    Word below(int n,Word live)const{
        Word under=0;
        for(int i=6;i>=0;--i) {
            if(n>>i&1){
                under|=live&~d[i];
                live&=d[i];
            }else live&=~d[i];
        }
        return under;
    }
    int least(Word live)const{
        int value=0;
        for(int i=6;i>=0;--i){
            if(live&~d[i]) live&=~d[i];
            else value|=1<<i;
        }
        return value;
    }
};
// Binary bit slices count union width directly, starting with E4's
// number of slots. Use the same letter/slot/triple incidence as the join.
Best binary(const List &x,const List &y,int alphabet) {
    Directory index(y);
    Best result;
    for(int k=0;k<index.size;++k){
        int n=min(64,int(y.size())-64*k);
        Word full=n==64?~Word(0):(Word(1)<<n)-1;
        Word move1[83]={};
        for(int i=0;i<n;++i) for(int v:y[64*k+i].key)
            if(v%2) move1[v/2]|=Word(1)<<i;
        Digits initial;
        for(int r=1;r<83;++r) initial.add(index.slot[r][k]);
        for(auto &a:x){
            Word good=full;
            Digits width=initial,charge;
            for(int c=0;c<alphabet && good;++c) if(int v=a.key[c]){
                int r=v/2;
                Word used=index.slot[r][k];
                good&=~(v%2?(used^move1[r]):move1[r]);
                width.add(full&~used);
                auto &eq=index.same[c*166+v];
                Word change=(index.letter[c][k]|used)&~(eq.empty()?0:eq[k]);
                charge.add(change);
            }
            if(!good) continue;
            result.consistent+=__builtin_popcountll(good);
            result.width=min(result.width,width.least(good));
            good=width.below(alphabet+1,good);
            if(!good) continue;
            result.supported+=__builtin_popcountll(good);
            result.changes=min(result.changes,charge.least(good));
        }
    }
    return result;
}
// Audit: a different transposition. Count common slots by shifting
// disjoint sets one bin at a time. At each E1 name count whether it can
// stay, using E4's owner at that slot rather than posting triples.
struct Bins {
    Word group[31]={};
    int used=0;
    void inc(Word selected){
        if(!selected) return;
        ++used;
        for(int t=used;t>0;--t){
            group[t]=(group[t]&~selected)|(group[t-1]&selected);
        }
        group[0]&=~selected;
    }
};
Best unary(const List &x,const List &y,int alphabet){
    Best result;
    for(int base=0;base<int(y.size());base+=64) {
        int n=min(64,int(y.size())-base);
        Word width[31]={},owner[83][30]={},act[83][2]={},names[30]={};
        Word full=0;
        for(int j=0;j<n;++j) {
            Word bit=Word(1)<<j;
            full|=bit;
            int w=0;
            for(int c=0;c<alphabet;++c) if(int v=y[base+j].key[c]){
                owner[v/2][c]|=bit;
                act[v/2][v%2]|=bit;
                names[c]|=bit;
                ++w;
            }
            width[w]|=bit;
        }
        for(const auto &row:x){
            Word valid=full;
            int w=0;
            Bins overlap,saved;
            overlap.group[0]=saved.group[0]=full;
            for(int c=0;c<alphabet && valid;++c) if(int v=row.key[c]) {
                int r=v/2; ++w;
                valid&=~act[r][1-v%2];
                Word present=act[r][v%2];
                overlap.inc(present);
                saved.inc(full&(owner[r][c]|(~present&~names[c])));
            }
            if(!valid) continue;
            result.consistent+=__builtin_popcountll(valid);
            Word fits=0;
            for(int t=0;t<=overlap.used;++t) if(Word active=overlap.group[t]&valid){
                for(int u=0;u<=alphabet;++u) if(Word ids=active&width[u]){
                    result.width=min(result.width,u+w-t);
                    if(u+w-t<=alphabet) fits|=ids;
                }
            }
            result.supported+=__builtin_popcountll(fits);
            for(int t=saved.used;t>=0;--t) if(saved.group[t]&fits){
                result.changes=min(result.changes,w-t);
                break;
            }
        }
    }
    return result;
}
}
