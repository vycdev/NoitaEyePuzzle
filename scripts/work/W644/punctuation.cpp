#define ARCS_LIBRARY
#include "arcs.cpp"
#include <bitset>
#include <set>
using Bits=bitset<83>;
Bits ok[83];
int palette[41], masks[4][83][83];
bool allowed[83];
void prepare(){
    for(int& v:palette){cin>>v;assert(!allowed[v]);allowed[v]=true;}
    for(int d=0;d<83;d++)for(int x:palette)if(allowed[mod(x+d)])ok[d].set(x);
    for(int a:palette){
        int i=a>=30;
        masks[1][0][0]|=1<<i;
        for(int b:palette){
            int j=i+2*(b>=30);
            masks[2][mod(b-a)][0]|=1<<j;
            for(int c:palette)masks[3][mod(b-a)][mod(c-a)]|=1<<(j+4*(c>=30));
        }
    }
    for(int n=1;n<=3;n++)for(int j=0;j<(n>=2?83:1);j++)for(int k=0;k<(n==3?83:1);k++){
        int out=0;
        for(int z=0;z<83;z++){
            if(!ok[j][z] || !ok[k][z])continue;
            int bits=z>=30;
            if(n>=2 && (z+j)%83>=30)bits|=2;
            if(n==3 && (z+k)%83>=30)bits|=4;
            out|=1<<bits;
        }
        assert(out==masks[n][j][k]);
    }
}
using Triple=array<int,3>;
bool fits(const Triple& limit,const vector<int>& columns){
    // Bitset count states, coordinate three packed into a 32-bit word.
    unsigned dp[14][14]{};
    dp[0][0]=1;
    for(int mask:columns){
        if(mask&1)continue;
        for(int a=limit[0];a>=0;--a)for(int b=limit[1];b>=0;--b){
            unsigned bits=0;
            for(int i=1;i<8;i++)if(mask>>i&1){
                int x=a-(i&1),y=b-((i>>1)&1);
                if(x>=0 && y>=0)bits|=dp[x][y]<<(i>>2);
            }
            dp[a][b]=bits&((1u<<(limit[2]+1))-1);
        }
    }
    for(auto& row:dp)for(unsigned v:row)if(v)return true;
    return false;
}
bool pareto(const Triple& limit,const vector<int>& columns){
    vector<Triple> front{{0,0,0}};
    for(auto it=columns.rbegin();it!=columns.rend();it++){
        if(*it&1)continue;
        set<Triple> cand;
        for(auto p:front)for(int j=0;j<8;j++)if(*it&(1<<j)){
            Triple q=p;
            bool valid=true;
            for(int k=0;k<3;k++){
                q[k]+=(j>>k)&1;
                if(q[k]>limit[k])valid=false;
            }
            if(valid)cand.insert(q);
        }
        front.clear();
        for(auto p:cand){
            bool dominated=false;
            for(auto q:front)if(q[1]<=p[1] && q[2]<=p[2]){dominated=true;break;}
            if(!dominated)front.push_back(p);
        }
    }
    return !front.empty();
}
struct Totals {
    int all=0,passed=0,valid=0,pooled=0,per=0;
    int schedules=0,groups=0;
    void run(Rule r,bool plain){
        all++;
        auto record=pairs(r,plain);
        Diff z[9];
        for(int i=0;i<9;i++)z[i].run(i,longest,r,plain);
        bool works=true;
        for(int t=0;t<panels[longest].n;t++){
            Bits positions=ok[0];
            int anchor=-1;
            for(int i=0;i<9;i++)if(t<panels[i].n){
                positions&=ok[z[i].d[t]];
                if(anchor<0)anchor=i;
            }
            // Independently anchor the first live panel, visit others backwards.
            bool any=false;
            for(int p:palette){
                bool match=true;
                for(int i=8;i>anchor;i--)if(t<panels[i].n){
                    if(!allowed[mod(p+z[i].d[t]-z[anchor].d[t])]){match=false;break;}
                }
                if(match){any=true;break;}
            }
            assert(any==positions.any());
            if(!any){works=false;break;}
        }
        passed+=works;
        bool atLeast=false;
        int idx=0;
        for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int k=j+1;k<9;k++){
            int len=panels[i].n+panels[j].n+panels[k].n;
            if(record.tri[idx++]*10>len)continue;
            valid++;
            vector<int> columns;
            int need=0;
            for(int t=0;t<panels[longest].n;t++){
                int live[3],n=0;
                for(int a=0;a<3;a++)if(t<panels[Triple{i,j,k}[a]].n)live[n++]=a;
                if(n==0)continue;
                int v[3]{};
                for(int a=0;a<n;a++)v[a]=z[Triple{i,j,k}[live[a]]].d[t];
                int local=masks[n][n>1?mod(v[1]-v[0]):0][n>2?mod(v[2]-v[0]):0];
                int mask=0,best=999;
                for(int b=0;b<(1<<n);b++)if(local>>b&1){
                    int global=0;
                    for(int a=0;a<n;a++)global|=((b>>a)&1)<<live[a];
                    mask|=1<<global;
                    best=min(best,__builtin_popcount(b));
                }
                need+=best;
                columns.push_back(mask);
            }
            groups+=need<999;
            pooled+=need*10<=len;
            Triple limit={panels[i].n/10,panels[j].n/10,panels[k].n/10};
            bool yes=fits(limit,columns);
            assert(yes==pareto(limit,columns) && (!yes || need*10<=len));
            per+=yes;
            atLeast|=yes;
        }
        schedules+=atLeast;
    }
    void show(){
        cout<<all<<" "<<passed<<" "<<valid<<" "<<groups<<" "<<pooled<<" "<<per<<" "<<schedules<<endl;
    }
};
int main(int argc,char** argv){
    auto start=chrono::steady_clock::now();
    prepare();
    if(argc>1){
        int n;cin>>n;
        for(int i=0;i<n;++i){
            Rule r;int h;
            cin>>h>>r.sign;
            for(auto& x:r.a)cin>>x;
            for(auto& x:r.b)cin>>x;
            readpkt();Totals result;
            result.run(r,h);
            result.show();
        }
        return 0;
    }
    readpkt();
    for(int tonic=0;tonic<12;++tonic){
        Row a={7,3,7,4,9},b={4,0,11,8,5};
        for(auto p:{&a,&b})for(int& z:*p)z=(z+12-tonic)%12;
        Totals st[2];
        for(auto u:variants(a))for(auto v:variants(b))
        for(auto r:{Rule{u,v,1},Rule{u,v,-1},Rule{v,u,-1}})
            for(int h:{0,1})st[h].run(r,h);
        for(auto q:st)q.show();
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" seconds\n";
}
