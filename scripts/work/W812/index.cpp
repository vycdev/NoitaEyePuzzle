#include "columns.cpp"
#include <vector>
#include <utility>
#include <numeric>
using namespace std;

using Bits = uint64_t;
struct Item {
    const Byte *x;
    U d[A];
    int weight;
};

using Pool=vector<Item>;
using Pair=pair<int,int>;
struct Table {
    int len;
    U m[64], rows[64][A];
    int col[64][A+1];
    Table(int n, const Byte *y, const int8_t *D, const Byte *Q, const Byte *C, bool replay):len(n){
        for(int t=0;t<n;t++){
            fill(rows[t],rows[t]+A,0u);
            fill(col[t],col[t]+A+1,-1);
            m[t]=0;
            auto put = [&](int v, int r){
                m[t]|=1u<<v;
                rows[t][v]|=1u<<r;
                col[t][r]=v;
            };
            if(!replay){
                for(int r=0;r<A+(!t);r++){
                    int v=D[82*r+y[t]];
                    if(v>=0) put(v,r);
                }
            }else{
                for(int v=0;v<A;v++)
                    for(int r=0;r<=A;r++)
                        if((!t || r!=A) && Q[r*82+C[v]]==y[t]) put(v,r);
            }
        }
    }
    Pool pool(int count, const Byte *text, const int *weights, bool replay){
        Pool p(count);
        for(int i=0;i<count;i++){
            Item &a=p[i];
            a.weight=weights[i];
            a.x=text+i*len;
            fill(a.d,a.d+A,FULL);
            for(int t=0;t<len;t++){
                int k=replay?len-1-t:t;
                a.d[a.x[k]] &= m[k];
                assert(a.d[a.x[k]]);
            }
        }
        return p;
    }
};

// For each letter and possible column, index the whole second pool in
// 64-word blocks. Absent letters accept every column. An equal opening
// requires equal letters through the shared ranks, then different letters.
static vector<Pair> select_pairs(const Pool &left, const Pool &right, int prefix,
                                 int n, bool reverse, int cap){
    vector<Pair> ans;
    size_t blocks=(right.size()+63)/64;
    vector<vector<Bits>> index(A*A,vector<Bits>(blocks));
    vector<vector<Bits>> at(A*n,vector<Bits>(blocks));
    for(size_t j=0;j<right.size();j++){
        Bits flag=Bits(1)<<(j%64);
        const auto &b=right[j];
        for(int t=0;t<n && t<=prefix;t++) at[t*A+b.x[t]][j/64]|=flag;
        for(int h=0;h<A;h++) for(U m=b.d[h];m;m&=m-1)
            index[h*A+low(m)][j/64]|=flag;
    }
    vector<Bits> active(blocks);
    vector<int> live(blocks);
    for(size_t i=0;i<left.size();i++){
        const Item &a=left[i];
        fill(active.begin(),active.end(),~Bits(0));
        if(right.size()%64) active.back()=(Bits(1)<<(right.size()%64))-1;
        for(int t=0;t<n && t<=prefix;t++){
            const auto &s=at[t*A+a.x[t]];
            for(size_t b=0;b<blocks;b++) active[b]&=(t<prefix?s[b]:~s[b]);
        }
        int count=0;
        for(size_t b=0;b<blocks;b++) if(active[b]) live[count++]=b;
        int order[A],k=0;
        for(int j=0;j<A;j++) if(a.d[j]!=FULL) order[k++]=j;
        sort(order,order+k,[&](int j,int h){
            return __builtin_popcount(a.d[j])<__builtin_popcount(a.d[h]);
        });
        for(int l=0;l<k && count;l++){
            int h=order[l], used=0;
            for(int j=0;j<count;j++){
                int b=live[j];
                Bits found=0;
                for(U m=a.d[h];m;m&=m-1) found|=index[h*A+low(m)][b];
                active[b]&=found;
                if(active[b]) live[used++]=b;
            }
            count=used;
        }
        for(int j=0;j<count;j++){
            int b=live[j];
            for(Bits z=active[b];z;z&=z-1){
                int f=b*64+__builtin_ctzll(z);
                ans.emplace_back(reverse?f:int(i),reverse?int(i):f);
                if(int(ans.size())>cap) return ans;
            }
        }
    }
    return ans;
}

// Propagate common rows at resets and equal predecessors. Different
// predecessor letters cannot use the same row. Only necessary conditions.
static int reduce(const Item &a,const Item &b,const Table &l,const Table &r, bool replay){
    Match m;
    U letters=0;
    for(int h=0;h<A;h++){
        m.dom[h]=a.d[h]&b.d[h];
        assert(m.dom[h]);
        if(m.dom[h]!=FULL) letters|=1u<<h;
    }
    auto hall = [&](){
        if(m.test(letters)) return true;
        U cols=0;
        for(U js=m.reached;js;js&=js-1) cols|=m.dom[low(js)];
        assert(__builtin_popcount(cols)<__builtin_popcount(m.reached));
        return false;
    };
    int n=min(l.len,r.len);
    bool changed=true;
    int pass=0;
    while(changed){
        changed=false;
        for(int z=0;z<n;z++){
            int t=(!replay || z==0)?z:n-z;
            int x=a.x[t],y=b.x[t];
            U d=m.dom[x], e=m.dom[y], dx=0,dy=0;
            bool same=!t || a.x[t-1]==b.x[t-1];
            if(!replay && same){
                for(int row=0;row<A+(!t);row++){
                    int u=l.col[t][row],v=r.col[t][row];
                    if(u<0 || v<0 || (x==y)!=(u==v)) continue;
                    if((d>>u&1) && (e>>v&1)){dx|=1u<<u;dy|=1u<<v;}
                }
            }else{
                for(U us=d;us;us&=us-1) for(U vs=e;vs;vs&=vs-1){
                    int u=low(us),v=low(vs);
                    if((x==y)!=(u==v)) continue;
                    U p=l.rows[t][u], q=r.rows[t][v];
                    bool ok=false;
                    if(replay){
                        for(U f=p;f;f&=f-1){
                            U bit=f&-f;
                            if(q & (same?bit:~bit)){ok=true;break;}
                        }
                    }else ok=p!=q || (p&(p-1));
                    if(ok){dx|=1u<<u;dy|=1u<<v;}
                }
            }
            if(!dx || !dy) return !pass && !t?1:3;
            if(dx!=d || dy!=e) changed=true;
            m.dom[x]=dx;
            m.dom[y]=dy;
            if(!pass && !t && !hall()) return 2;
        }
        U used=0;
        for(U js=letters;js;js&=js-1){
            U bits=m.dom[low(js)];
            if(!(bits&(bits-1))) used|=bits;
        }
        for(U js=letters;js;js&=js-1){
            U &bits=m.dom[low(js)];
            if(bits&(bits-1)){
                U fresh=bits&~used;
                if(!fresh) return 3;
                if(fresh!=bits) changed=true;
                bits=fresh;
            }
        }
        pass++;
    }
    return hall()?0:3;
}

extern "C" int indexed(int n1, int n2, const Byte *y1,const Byte *y2,
                       const int8_t *D,const Byte *Q,const Byte *C,
                       int na,const Byte *a,const int *aw,int nb,const Byte *b,const int *bw,
                       int cap,int *found,int64_t *totals){
    int n=min(n1,n2),prefix=0;
    while(prefix<n && y1[prefix]==y2[prefix]) prefix++;
    Table l(n1,y1,D,Q,C,false),r(n2,y2,D,Q,C,false);
    Table lf(n1,y1,D,Q,C,true),rf(n2,y2,D,Q,C,true);
    auto p=l.pool(na,a,aw,false),q=r.pool(nb,b,bw,false);
    auto pf=lf.pool(na,a,aw,true),qf=rf.pool(nb,b,bw,true);
    auto pairs=select_pairs(p,q,prefix,n,false,cap);
    if(int(pairs.size())>cap) return -1;
    auto back=select_pairs(qf,pf,prefix,n,true,cap);
    sort(back.begin(),back.end());
    assert(back==pairs);
    int k=0;
    for(auto [i,j]:pairs){
        int reason=reduce(p[i],q[j],l,r,false);
        int check=reduce(pf[i],qf[j],lf,rf,true);
        assert(reason==check);
        totals[reason]++;
        totals[4+reason]+=int64_t(aw[i])*bw[j];
        if(!reason){
            found[2*k]=i;
            found[2*k+1]=j;
            k++;
        }
    }
    return k;
}
