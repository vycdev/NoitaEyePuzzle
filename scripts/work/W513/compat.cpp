// Count compatibility of sets under rotations, with all witnesses discarded.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using B=unsigned __int128;
using Block=array<B,6>;
using Table=vector<Block>;
using Count=long long;
constexpr B full=(B(1)<<83)-1;
int pop(B x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int low(B x){return (unsigned long long)x?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
B spin(B x,int k){return ((x<<k)&full)|(x>>(83-k));}
B bit(int i){return B(1)<<i;}
B reflect(B x){
    B z=0;
    for(int i=0;i<83;i++) if(bit(i)&x) z|=bit((83-i)%83);
    return z;
}
B add(B x,B y){
    if(!x || !y) return 0;
    if(pop(x)+pop(y)>83) return full;
    if(pop(x)>pop(y)) swap(x,y);
    B z=0;
    while(x && z!=full){
        z|=spin(y,low(x));
        x&=x-1;
    }
    return z;
}
int weight(Block b){
    int w=0;
    for(auto x:b) w+=pop(x);
    return w;
}
Table reduce(Table input){
    sort(input.begin(),input.end(),[](auto &a,auto &b){return weight(a)<weight(b);});
    Table kept;
    for(auto &line:input){
        bool redundant=false;
        for(auto &old:kept){
            int r=0;
            while(r<6 && (line[r]&old[r])==old[r]) r++;
            if(r==6){redundant=true;break;}
        }
        if(!redundant) kept.push_back(line);
    }
    return kept;
}

struct Prefix{
    B masks[6][83][83],stack[6][83],negative[83];
    int n;
    bool stop;
    Count dfs(int r){
        if(r==5){
            B domain=full;
            for(int i=0;i<n && domain;i++) domain &= add(stack[4][i],negative[i]);
            return pop(domain);
        }
        Count count=0;
        for(int k=0;k<83;k++){
            int i=0;
            while(i<n && (stack[r][i]=stack[r-1][i]&masks[r][k][i])) i++;
            if(i==n) count+=dfs(r+1);
            if(stop && count) return 1;
        }
        return count;
    }
    Count operator()(Table t,bool early){
        stop=early;
        auto rows=reduce(t);
        n=rows.size();
        for(int i=0;i<n;i++){
            stack[0][i]=rows[i][0];
            negative[i]=reflect(rows[i][5]);
            if(!negative[i] || !stack[0][i]) return 0;
            for(int r=1;r<5;r++) for(int k=0;k<83;k++)
                masks[r][k][i]=spin(rows[i][r],k);
        }
        return dfs(1);
    }
} prefix;

using Mask=array<B,83>;
vector<Mask> triples(const Table &t,int a,int b,int c,bool reverse){
    vector<Mask> ret;
    for(int j=0;j<83;j++) for(int k=0;k<83;k++){
        Mask row{};
        int i=0;
        for(auto &line:t){
            B x=line[a]&spin(line[b],j)&spin(line[c],k);
            if(!x) break;
            row[i++]=reverse?reflect(x):x;
        }
        if(i==(int)t.size()) ret.push_back(row);
    }
    return ret;
}
Count halves(Table t,bool early){
    sort(t.begin(),t.end()); t.erase(unique(t.begin(),t.end()),t.end());
    sort(t.begin(),t.end(),[](Block &a,Block &b){return weight(a)<weight(b);});
    auto a=triples(t,1,3,5,false);
    if(a.empty()) return 0;
    auto b=triples(t,4,0,2,true);
    Count count=0;
    for(auto &u:a) for(auto &v:b){
        B common=full;
        for(int i=0;common && i<(int)t.size();i++){
            B x=u[i],y=v[i];
            if(pop(x)+pop(y)>83) continue;
            if(pop(x)>pop(y)) swap(x,y);
            B allowed=0;
            while(x && (allowed&common)!=common){
                int j=low(x);
                allowed|=(y>>(83-j))|((y<<j)&full);
                x^=bit(j);
            }
            common &= allowed;
        }
        if(early && common) return 1;
        count+=pop(common);
    }
    return count;
}

Count verify(Table t,bool early){
    Count a=prefix(t,early);
    Count b=halves(t,early);
    assert(a==b);
    return a;
}
#ifndef W513_LIBRARY
int main(){
    Table check(1,Block{full,full,full,full,full,full});
    assert(verify(check,false)==3939040643LL);
    check[0][4]=0;
    assert(verify(check,false)==0);
    check[0].fill(1);
    assert(verify(check,false)==1);
    int packets;
    cin>>packets;
    while(packets--){
        int d,f,k,actual;
        cin>>d>>f>>k>>actual;
        B palette=0;
        for(int i=0;i<k;i++){int v; cin>>v; palette|=bit(v);}
        Table t(83,Block{full,full,full,full,full,full}),audit=t;
        for(int i=0;i<9;i++){
            int n; cin>>n;
            int prev=0;
            for(int j=0;j<n;j++){
                int c; cin>>c;
                int h=(j/6*d+f*prev)%83;
                t[c][j%6]&=spin(palette,h);
                for(int y=0;y<83;y++) if(!(palette&bit((y+83-h)%83)))
                    audit[c][j%6]&=~bit(y);
                prev=c;
            }
        }
        assert(t==audit && cin);
        Count n=verify(t,!actual);
        if(!actual){assert(n);continue;}
        cout<<k<<" "<<d<<" "<<f<<" "<<n;
        if(!n) for(int m:{2,3,4,5,6,8}){
            int loss=0;
            for(int j=0;j<m;j++){
                Table subset;
                for(int i=j;i<83;i+=m) subset.push_back(t[i]);
                loss+=verify(subset,true)==0;
            }
            cout<<" "<<loss;
        }
        cout<<endl;
    }
}
#endif
