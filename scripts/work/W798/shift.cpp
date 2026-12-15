// Follow-up 7. A single missing, inserted or transposed letter.
// At an insertion, ignore that read. For each card separately the
// optional pair containing it is the only one which can move it.
#include "reach.cpp"
#include <ctime>

struct Shift : Reach {
    int other[83],rot[64][83];
    Shift(const Byte *spec):Reach(spec) {
        for(int i=0;i<n;++i) other[i]=i;
        for(int j=0;j<a;++j) other[x[j]]=y[j],other[y[j]]=x[j];
        for(int t=0;t<64;++t) for(int i=0;i<n;++i)
            rot[t][i]=step[t+1][other[undo[t+1][i]]];
    }
    Wide wildcard(const Byte *text,int gap,int t,int card) const {
        Wide z=bit(init[card]);
        for(int i=0;i<t;++i) {
            if(i==gap) {
                for(Wide q=z;q;q&=q-1) z|=bit(rot[i][low(q)]);
            } else {
                Wide p=pair[i][text[i]];
                if(z&p) z|=p;
            }
        }
        Wide result=0;
        for(;z;z&=z-1) result|=projected[t][low(z)];
        return result;
    }
    // Literal forward positions. At the erased clock merge both ends
    // of every reachable pair. Later optional moves affect just one pair.
    Wide physical(const Byte *text,int gap,int t,int card) const {
        Wide z=bit(init[card]);
        for(int i=0;i<t;++i) {
            Wide v=0;
            for(;z;z&=z-1) v|=bit(back[low(z)]);
            if(i==gap) {
                z=v;
                for(;v;v&=v-1) z|=bit(other[low(v)]);
            } else {
                Wide p=bit(x[text[i]])|bit(y[text[i]]);
                z=(p&v)?p|v:v;
            }
        }
        return z;
    }
    struct Seen {
        Wide domain[30]{},taken=0,touched=0;
        bool add(int c,Wide d) {
            Wide old=domain[c];
            if(old) d&=old;
            if(!d) return false;
            if(old!=d && !(d&(d-1))) {
                if(taken&d) return false;
                taken|=d;
            }
            domain[c]=d;
            return true;
        }
    };
    template<bool second> Wide get(const Byte *text,int gap,int t,int card,Wide touched) const {
        if(second) return gap<t?physical(text,gap,t,card):paths(text,t,card);
        return gap<t?wildcard(text,gap,t,card):rotating(text,t,card,touched);
    }
    template<bool second> int finish(const Byte *text,int j,int end,int gap,
                                    const Byte *wire,Seen &st) const {
        for(;j<end;++j) if(j!=gap) {
            int c=text[j];
            if(!st.add(c,get<second>(text,gap,j,wire[j],st.touched))) return j;
            st.touched|=pair[j][c];
        }
        return end;
    }
    template<bool second> void scan(const Byte *text,const Byte *wire,Byte *out,bool brute) const {
        Byte changed[64];
        Seen base;
        fill_n(out,7,0);
        out[6]=64;
        memcpy(changed,text,64);
        bool failed=false;
        for(int k=0;k<64;++k) {
            for(int kind=0;kind<3;++kind) {
                if(kind==2 && k==63) break;
                // Kind 0 inserts at k, kind 1 skips k, kind 2 swaps k,k+1.
                if(kind==0) {
                    changed[k]=0; // ignored
                    memcpy(changed+k+1,text+k,63-k);
                } else if(kind==1) memcpy(changed+k,text+k+1,63-k);
                else {
                    memcpy(changed+k,text+k,64-k);
                    swap(changed[k],changed[k+1]);
                }
                Seen st=brute?Seen():base;
                int end=64-(kind==1);
                int depth=finish<second>(changed,brute?0:k,end,kind==0?k:64,wire,st);
                out[kind]+=depth==end;
                out[3+kind]=max<int>(out[3+kind],depth);
            }
            changed[k]=text[k];
            if(!failed && finish<second>(text,k,k+1,64,wire,base)==k) {
                failed=true;
                out[6]=k;
                if(!brute) {
                    // All later edits have this same failed prefix.
                    if(k<63) for(int a=0;a<3;++a)
                        if(k<63-(a==2)) out[3+a]=max<int>(out[3+a],k);
                    break;
                }
            }
        }
    }
};

extern "C" int shift_test(const Byte *spec,const Byte *wire,const Byte *book,
                        const int *offsets,int count,int e,Byte *out,int brute,double cap) {
    auto before=clock();
    Shift r(spec);
    for(int i=0;i<count;++i) {
        if(i%2048==0 && double(clock()-before)/CLOCKS_PER_SEC>=cap) return i;
        if(e) r.scan<true>(book+offsets[i],wire,out+7*i,brute);
        else r.scan<false>(book+offsets[i],wire,out+7*i,brute);
    }
    return count;
}
