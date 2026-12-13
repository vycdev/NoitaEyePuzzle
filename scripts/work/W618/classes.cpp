#define W618_LIBRARY
#include "split.cpp"
#include <fstream>
#include <cstring>
// For each required pair of equal outputs, record every possible cut and
// direction combination. The partition supporting a bit may vary by pair.
struct ClassLine{
    Row x;int n;Set inventory=0;
    Bits ok[41][41][4]={};
    void mark(int i,int j,int k){
        // Positions of two equal letters in a chosen, forward, size-k rail.
        for(int a=0;a<4;a++){
            int u=(a&1)?k-1-j:i,v=(a&1)?k-1-i:j;
            ok[u][v][a]|=1ull<<k;
            u=(a&2)?n-1-j:n-k+i;v=(a&2)?n-1-i:n-k+j;
            ok[u][v][a]|=1ull<<(n-k);
        }
    }
    ClassLine(Row y):x(y),n(x.size()){
        assert(n<=40);
        for(int v:x)inventory|=1u<<v;
#ifndef ENUMERATE
        for(int p=0;p<n;p++)for(int q=p+1;q<n;q++)if(x[p]==x[q]){
            // Select letter groups for the same rail. Track counts strictly
            // before p, between p and q, and after q. The pivot group is required.
            int freq[32][3]={};
            for(int j=0;j<n;j++)if(j!=p && j!=q)freq[x[j]][(j>p)+(j>q)]++;
            Bits dp[41][41]={};auto h=freq[x[p]];
            dp[h[0]][h[1]]=1ull<<h[2];
            int a=h[0],b=h[1];
            for(Set z=inventory&~(1u<<x[p]);z;z&=z-1){
                auto t=freq[__builtin_ctz(z)];
                for(int i=a;i>=0;i--)for(int j=b;j>=0;j--)
                    dp[i+t[0]][j+t[1]]|=dp[i][j]<<t[2];
                a+=t[0];b+=t[1];
            }
            for(int i=0;i<=a;i++)for(int j=0;j<=b;j++)
                for(Bits z=dp[i][j];z;z&=z-1)
                    mark(i,i+j+1,i+j+2+__builtin_ctzll(z));
        }
#else
        Bits group[32]={};for(int i=0;i<n;i++)group[x[i]]|=1ull<<i;
        vector<Bits> masks{0};
        for(Set z=inventory;z;z&=z-1){
            int m=masks.size();Bits g=group[__builtin_ctz(z)];
            masks.reserve(2*m);
            for(int j=0;j<m;j++)masks.push_back(masks[j]|g);
        }
        for(Bits used:masks){
            int len=__builtin_popcountll(used);
            int last[32]={},link[41],j=0;
            for(Bits z=used;z;z&=z-1){
                int v=x[__builtin_ctzll(z)];
                for(int t=last[v];t;t=link[t-1]){
                    int i=t-1;
                    for(int d=0;d<4;d++){
                        int f=(d&1)?len-j-1:i,g=(d&1)?len-i-1:j;
                        ok[f][g][d]|=1ull<<len;
                        f=(d&2)?n-j-1:n-len+i;g=(d&2)?n-i-1:n-len+j;
                        ok[f][g][d]|=1ull<<(n-len);
                    }
                }
                link[j]=last[v];last[v]=++j;
            }
        }
#endif
    }
};
struct CBook{
    vector<ClassLine> lines;Row ids,cols;
    void add(Row x){
        for(int i=0;i<int(x.size());i++){ids.push_back(lines.size());cols.push_back(i);}
        lines.emplace_back(x);
    }
};
struct Repeat{
    Row x,prev,repeat;int freq[83]={};
    Repeat(Row q):x(q),prev(x.size(),-1){
        int last[83];fill_n(last,83,-1);
        for(int i=0;i<int(q.size());i++){
            int v=q[i];freq[v]++;prev[i]=last[v];last[v]=i;
            if(prev[i]!=-1)repeat.push_back(i);
        }
    }
};
struct Cuts{
    Bits valid[12][4];int base,n;
    bool build(const CBook& b,const Repeat& q,int s){
        base=b.ids[s];n=b.ids[s+q.x.size()-1]-base+1;assert(n<=12);
        for(int j=0;j<n;j++)fill_n(valid[j],4,(1ull<<(b.lines[base+j].n+1))-1);
        for(int i:q.repeat){
            int a=b.ids[s+i];auto& row=b.lines[a];auto v=valid[a-base];
            for(int j=q.prev[i];j>=0 && b.ids[s+j]==a;j=q.prev[j]){
                auto z=row.ok[b.cols[s+j]][b.cols[s+i]];Bits mask=0;
                for(int h=0;h<4;h++)mask|=(v[h]&=z[h]);
                if(!mask)return false;
            }
        }
        return true;
    }
};
#ifndef CUT_LIBRARY
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();vector<Repeat> qs;
    for(int p=0;p<9;p++)qs.emplace_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    for(int r=0;r<100;r++){
        CBook b;int count;cin>>count;b.lines.reserve(count);Row plant;
        while(count--){
            Row x=readrow();b.add(x);
            Row rails[2];for(int v:x)rails[(v*7+count)%5<2].push_back(v);
            for(int a=0;a<2;a++)if(count>>a&1)reverse(rails[a].begin(),rails[a].end());
            for(auto& row:rails)plant.insert(plant.end(),row.begin(),row.end());
        }
        plant.resize(135);Cuts c;assert(c.build(b,Repeat(plant),0));
        for(int p=0;p<9;p++){
            auto& q=qs[p];
            for(int s=0;s+int(q.x.size())<=int(b.ids.size());s++)
                if(c.build(b,q,s))cout<<r<<" "<<p<<" "<<s<<"\n";
        }
        cout<<r<<" -1 -1\n";cout.flush();
    }
    assert(cin);
}
#endif
