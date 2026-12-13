// Second implementation: most frequent tokens first, chronological placement
// per class. Bounds on each occurrence from nearest fixed neighbors. No
// precomputed table of legal tuples. Capacity checks for all remaining classes.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
struct Row {
    int n,w[270],next[271][83],count[271][83];
    Bits present[270][270];
    void load(){
        cin>>n;
        for(int i=0;i<n;++i)cin>>w[i];
        for(int z=0;z<83;++z)next[n][z]=n,count[n][z]=0;
        for(int i=n-1;i>=0;--i){
            for(int z=0;z<83;++z)next[i][z]=next[i+1][z],count[i][z]=count[i+1][z];
            ++count[i][w[i]];next[i][w[i]]=i;
            Bits mask=0;
            for(int j=i;j<n;++j)present[i][j]=(mask|=Bits(1)<<w[j]);
        }
    }
} rows[9];
struct Pattern {
    int n,k,rep;
    int pos[44][44],sz[44],order[44];
    void load(string s){
        n=s.size();k=0;
        int idx[128]={};
        for(int i=0;i<n;++i){
            int &v=idx[int(s[i])];
            if(!v){v=++k;sz[v]=0;order[v-1]=v;}
            pos[v][sz[v]++]=i;
        }
        sort(order,order+k,[&](int a,int b){
            if(sz[a]!=sz[b])return sz[a]>sz[b];
            return pos[a][sz[a]-1]-pos[a][0]>pos[b][sz[b]-1]-pos[b][0];
        });
        rep=0;while(rep<k && sz[order[rep]]>1)++rep;
    }
} patterns[100];

struct Engine{
    Pattern *p;
    Row* row[44];
    int lo[44],hi[44],slot[44];
    Bits used;
    int anchor[44];
    static int pop(Bits x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
    static int first(Bits x){
        if((unsigned long long)x)return __builtin_ctzll(x);
        return 64+__builtin_ctzll(x>>64);
    }
    bool single(int depth){
        if(depth==p->k)return true;
        int best=99,which=-1;
        Bits mask=0;
        for(int g=p->rep;g<p->k;++g){
            int i=p->pos[p->order[g]][0];
            if(slot[i]>=0)continue;
            int a=lo[i],b=hi[i];
            for(int j=i-1;j>=0 && row[j]==row[i];--j)if(slot[j]>=0){a=slot[j]+i-j;break;}
            for(int j=i+1;j<p->n && row[j]==row[i];++j)if(slot[j]>=0){b=slot[j]+i-j;break;}
            if(b<a)return false;
            Bits x=row[i]->present[a][b]&~used;
            if(!x)return false;
            if(pop(x)<best){best=pop(x);which=i;mask=x;anchor[i]=a;}
        }
        int i=which;
        // For each eligible rank try every position, as other singletons
        // may be placed on either side.
        int b=hi[i];
        for(int j=i+1;j<p->n && row[j]==row[i];++j)if(slot[j]>=0){b=slot[j]+i-j;break;}
        int start=anchor[i];
        while(mask){
            int z=first(mask);Bits bit=Bits(1)<<z;mask^=bit;
            used|=bit;
            for(int j=row[i]->next[start][z];j<=b;j=row[i]->next[j+1][z]){
                slot[i]=j;
                if(single(depth+1))return true;
            }
            slot[i]=-1;used^=bit;
        }
        return false;
    }
    int lower[44],upper[44];
    bool place(int depth,int g,int r,int z){
        if(r==p->sz[g])return search(depth+1);
        int i=p->pos[g][r];
        int a=lower[i],b=upper[i];
        if(r){
            int h=p->pos[g][r-1];
            if(row[i]==row[h])a=max(a,slot[h]+i-h);
        }
        if(a>b)return false;
        for(int j=row[i]->next[a][z];j<=b;j=row[i]->next[j+1][z]){
            slot[i]=j;
            if(place(depth,g,r+1,z))return true;
        }
        slot[i]=-1;
        return false;
    }
    bool search(int depth){
        if(depth==p->rep)return single(depth);
        int g=p->order[depth];
        Bits x=~used;
        for(int r=0;r<p->sz[g];++r){
            int i=p->pos[g][r];
            int a=lo[i],b=hi[i];
            for(int j=i-1;j>=0&&row[j]==row[i];--j)if(slot[j]>=0){a=slot[j]+i-j;break;}
            for(int j=i+1;j<p->n&&row[j]==row[i];++j)if(slot[j]>=0){b=slot[j]+i-j;break;}
            if(b<a)return false;
            lower[i]=a;upper[i]=b;
            x&=row[i]->present[a][b];
            if(!x)return false;
        }
        int i=p->pos[g][0],j=p->pos[g][p->sz[g]-1];
        while(x){
            int z=first(x);Bits bit=Bits(1)<<z;x^=bit;
            if(row[i]==row[j] && row[i]->count[lower[i]][z]-row[i]->count[upper[j]+1][z]<p->sz[g])continue;
            used|=bit;
            if(place(depth,g,0,z))return true;
            used^=bit;
        }
        return false;
    }
    bool run(Pattern& t,Row& a,Row& b){
        p=&t;
        for(int i=0;i<t.n;++i){
            row[i]=i<11?&a:&b;
            lo[i]=i-((&a!=&b&&i>=11)?11:0);
            hi[i]=lo[i]+row[i]->n-(&a==&b?t.n:(i<11?11:t.n-11));
            if(hi[i]<lo[i])return false;
            slot[i]=-1;
        }
        used=0;return search(0);
    }
};
#ifndef TWO_DROP
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int size,full,nr;
    while(cin>>nr>>size>>full){
        for(int i=0;i<nr;++i)rows[i].load();
        for(int i=0;i<size;++i){string s;cin>>s;patterns[i].load(s);}
        Engine e;int hits=0;
        for(int i=0;i<size && (!hits||full);++i)
            for(int b=0;b<nr && (!hits||full);++b)
                for(int a=0;a<nr && (!hits||full);++a)
                    if(e.run(patterns[i],rows[a],rows[b])){
                        cout<<i<<" "<<a<<" "<<b;
                        for(int j=0;j<patterns[i].n;++j)cout<<" "<<e.slot[j];
                        cout<<'\n';++hits;
                    }
        cout<<"end\n"<<flush;
    }
}
#endif
