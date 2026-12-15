// Two-edits and optional-spacing relaxations. Words in the caller's
// table have 30 letters including space. Only unchanged visits constrain.
#include "columns.cpp"
#include <vector>

struct Align {
    int length, size;
    const Byte *book;
    U allow[64],other[64];
    int64_t out[2][4][3]={};
    Match m;

    // Check an accepted assignment, or a deficient set on failure.
    void hit(int method,int mode,U *domains){
        auto &ans=out[method][mode];
        ans[0]++;
        Match h;
        U letters=0;
        for(int j=0;j<A;j++){
            h.dom[j]=domains[j];
            if(domains[j]!=FULL)letters|=1u<<j;
        }
        if(h.test(letters)){
            U used=0;
            for(int j=0;j<A;j++) if(h.holder[j]>=0){
                assert(domains[h.holder[j]] & (1u<<j));
                used|=1u<<h.holder[j];
            }
            assert(letters==used);ans[1]++;
        }else{
            U unioncols=0;
            for(U js=h.reached;js;js&=js-1)unioncols|=domains[low(js)];
            assert(__builtin_popcount(h.reached)>__builtin_popcount(unioncols));
            ans[2]++;
        }
    }

    // Route 1: recursive branch on the next action. When no edits are
    // left, scan the remainder with a local copy of the domains.
    void walk(int off,int t,int used){
        if(t==length){hit(0,used,m.dom);return;}
        if(off+length-t-(2-used)>size)return;
        if(used==2){
            U d[A];
            std::copy(m.dom,m.dom+A,d);
            for(;t<length;t++)if(!(d[book[off++]]&=allow[t]))return;
            hit(0,used,d);return;
        }
        walk(off,t+1,used+1);
        if(off>=size)return;
        walk(off+1,t,used+1);
        walk(off+1,t+1,used+1);
        int a=book[off];
        U old=m.dom[a];
        if((m.dom[a]&=allow[t]))walk(off+1,t+1,used);
        m.dom[a]=old;
    }
    void blanks(int off,int t){
        if(t==length){hit(0,3,m.dom);return;}
        if(off+length-t>size)return;
        int a=book[off];
        if(a==29)blanks(off+1,t);
        U old=m.dom[a];
        if((m.dom[a]&=allow[t]))blanks(off+1,t+1);
        m.dom[a]=old;
    }

    // Route 2: prepare all scripts for the two halves without reading
    // any text. Deletion before clock t belongs to t's half. An edit
    // at the last clock may still consume zero source symbols.
    struct Script { int take; int8_t at[32]; };
    std::vector<Script> scripts[2][3];
    void generate(int h,int n){
        // 0=delete source, 1=skip clock, 2=substitute.
        for(int i=-1;i<3*n;i++)for(int j=-1;j<3*n;j++){
            if(i<0 && j>=0)continue;
            if(j>=0 && j/3<i/3+(i%3!=0))continue;
            Script s{};
            int pos=0;
            for(int t=0;t<n;t++){
                bool miss=false;
                for(int z:{i,j})if(z>=0 && z/3==t){
                    if(z%3!=1)pos++;
                    if(z%3!=0)miss=true;
                }
                s.at[t]=miss?-1:pos++;
            }
            s.take=pos;
            scripts[h][(i>=0)+(j>=0)].push_back(s);
        }
    }
    bool check(U *d,int off,int t,int n,const Script &s){
        if(off+s.take>size)return false;
        for(int j=n-1;j>=0;j--){
            int q=s.at[j];
            if(q>=0 && !(d[book[off+q]]&=other[t+j]))return false;
        }
        return true;
    }
    void halves(int off){
        int l=length/2,r=length-l;
        // First half has zero or one edit.
        for(int k=0;k<=1;k++)for(const auto &a:scripts[0][k]){
            U left[A];
            std::fill(left,left+A,FULL);
            if(!check(left,off,0,l,a))continue;
            for(int q=0;q<=2-k;q++)for(const auto &b:scripts[1][q]){
                U both[A];std::copy(left,left+A,both);
                if(check(both,off+a.take,l,r,b))hit(1,k+q,both);
            }
        }
        // Both edits in the first half require an exact second half.
        for(int c=l-2;c<=l+2;c++){
            U right[A];std::fill(right,right+A,FULL);
            if(!check(right,off+c,l,r,scripts[1][0][0]))continue;
            for(const auto &a:scripts[0][2])if(a.take==c){
                U both[A];std::copy(right,right+A,both);
                if(check(both,off,0,l,a))hit(1,2,both);
            }
        }
    }

    // Independent spacing traversal. Add a word in one step and check
    // the whole retained prefix from right to left at each boundary.
    void words(int off,int t,Byte *prefix){
        while(off<size && t<length && book[off]!=29)prefix[t++]=book[off++];
        U d[A];std::fill(d,d+A,FULL);
        for(int i=t-1;i>=0;i--)if(!(d[prefix[i]]&=other[i]))return;
        if(t==length){hit(1,3,d);return;}
        if(off==size)return;
        words(off+1,t,prefix);
        prefix[t]=29;
        words(off+1,t+1,prefix);
    }
};
extern "C" void alignments(int n,int size,const Byte *text,int k,const int *offsets,
                           const Byte *y,const int8_t *D,const Byte *Q,const Byte *C,
                           int64_t *result){
    Align a{};
    assert(n>=6 && n<=64);
    a.length=n; a.size=size; a.book=text;
    for(int t=0;t<n;t++){
        for(int r=0;r<=A;r++){
            int v=D[82*r+y[t]];
            if(v>=0)a.allow[t]|=1u<<v;
        }
        for(int j=0;j<A;j++)for(int r=0;r<=A;r++)
            if(Q[r*82+C[j]]==y[t])a.other[t]|=1u<<j;
        assert(a.allow[t]==a.other[t]);
    }
    a.generate(0,n/2);
    a.generate(1,n-n/2);
    std::fill(a.m.dom,a.m.dom+A,FULL);
    for(int i=0;i<k;i++){
        int o=offsets[i];
        assert(o>=0 && o<size);
        int64_t before[4];
        for(int q=0;q<4;q++)before[q]=a.out[0][q][1];
        a.walk(o,0,0);
        a.halves(o);
        a.blanks(o,0);
        Byte prefix[64];
        a.words(o,0,prefix);
        for(int q=0;q<4;q++){
            for(int z=0;z<3;z++)assert(a.out[0][q][z]==a.out[1][q][z]);
            if(a.out[0][q][1]>before[q])result[4*q+3]++;
        }
    }
    for(int q=0;q<4;q++)for(int z=0;z<3;z++)result[4*q+z]=a.out[0][q][z];
}
