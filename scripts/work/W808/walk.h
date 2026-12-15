#pragma once
#define W796_EMBED
#include "../W796/spread.cpp"
using Row = array<uint16_t,6>; // N, H, G, J, H(first), J(first)
using Counts = array<Row,6>;
using Menu4 = array<Counts,4>;
using Signs = array<array<int,N>,4>;

Signs signs(const Bases &base){
    Signs s;
    for(int b=0;b<2;b++) for(int j=0;j<N;j++){
        s[2*b][base[b][j]]=j%2?-1:1;
        s[2*b+1][base[b][j]]=j<41?1:-1;
    }
    return s;
}

Menu4 measure(const Nine& out,const Signs& s){
    Menu4 totals{};
    for(int m=0;m<4;m++){
        auto &v=totals[m];
        for(auto& row:out){
            int h[137]{}, n=int(row.size());
            for(int t=1;t+1<n;t++) h[t+1]=h[t]+s[m][row[t]];
            for(int i=51;i<n;i++){
                bool first=true;
                for(int j=i+2;j<=i+12 && j<n;j+=2){
                    auto &r=v[(j-i)/2-1];
                    bool equal=row[i]==row[j];
                    r[0]++;
                    r[2]+=equal;
                    if(h[j]!=h[i])continue;
                    r[1]++;
                    r[3]+=equal;
                    r[4]+=first;
                    r[5]+=first && equal;
                    first=false;
                }
            }
        }
    }
    return totals;
}

// Walk backward from each right endpoint, counting positive steps.
// A balanced proper suffix exists iff there is an intermediate return.
Menu4 direct(const Nine& out,const Bases& B){
    Menu4 v{};
    for(int b=0;b<2;b++){
        auto pos=inverse(B[b]);
        for(auto& row:out)for(int j=53;j<int(row.size());j++){
            int odd=0,high=0;
            bool seen[2]{};
            for(int i=j-1;i>=max(51,j-12);i--){
                int x=pos[row[i]];
                odd+=x&1;
                high+=x>=41;
                if((j-i)%2) continue;
                for(int k=0;k<2;k++){
                    bool bal=2*(k?high:odd)==j-i, equal=row[i]==row[j];
                    Row add={1,uint16_t(bal),uint16_t(equal),uint16_t(bal&&equal),
                             uint16_t(bal&&!seen[k]),uint16_t(bal&&!seen[k]&&equal)};
                    auto& r=v[2*b+k][(j-i)/2-1];
                    for(int t=0;t<6;t++)r[t]+=add[t];
                    seen[k]|=bal;
                }
            }
        }
    }
    return v;
}

void emit_counts(const Nine& rows,const Bases& B){
    Menu4 v=measure(rows,signs(B));
    assert(v==direct(rows,B));
    static_assert(sizeof(v)==288);
    if(fwrite(&v,sizeof(v),1,stdout)!=1) abort();
}

Nine read_nine(int start){
    Nine rows;
    for(int p=0;p<9;p++){
        rows[p].resize(L[p]+1);
        auto n=rows[p].size()-start;
        if(fread(rows[p].data()+start,1,n,stdin)!=n)abort();
    }
    return rows;
}
