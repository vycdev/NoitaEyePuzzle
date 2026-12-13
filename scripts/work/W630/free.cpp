#define SKIP_DRIVER
#include "reach.cpp"
using Clock=chrono::steady_clock;
using Profile=array<int,9>;
using Domains=array<M,83>;
struct Relaxed{
    int n,q;
    vector<int> row;
    bool reverse;
    Relaxed(vector<int> values,int height,bool rev):n(values.size()),q(height),row(values),reverse(rev){
        assert(q>0);
        if(reverse) std::reverse(row.begin(),row.end());
    }
    bool prune(Domains& d,const M* arc,int a,int b,const vector<int>& forced,
               int& split){
        bool from[136]={},to[136]={};
        M alive[136][2]={};
        from[0]=true;
        for(int p=0;p<n;++p) if(from[p]){
            for(int h=q;h<=q+1 && p+h<=n;++h){
                int end=reverse?n-p:p+h;
                M m=arc[(a*h+b*end)%83];
                for(int j=p;j<p+h;++j){
                    int f=forced[reverse?n-1-j:j];
                    if((f && f!=h) || !(m&d[row[j]])){m=0;break;}
                }
                if(m){
                    alive[p][h-q]=m;
                    from[p+h]=true;
                }
            }
        }
        if(!from[n]) return false;
        to[n]=true;
        M allowed[136]={};
        int options[136]={};
        for(int p=n-1;p>=0;--p){
            for(int h=q;h<=q+1 && p+h<=n;++h){
                M m=alive[p][h-q];
                if(m && to[p+h]){
                    to[p]=true;
                    for(int j=p;j<p+h;++j){
                        allowed[j]|=m;
                        options[reverse?n-1-j:j]|=1<<(h-q);
                    }
                }
            }
        }
        assert(to[0]);
        for(int i=0;i<n;++i){
            d[row[i]]&=allowed[i];
            if(!d[row[i]]) return false;
            if(split<0 && options[i]==3) split=i;
        }
        return true;
    }
};
struct Proof{
    vector<Relaxed> graphs;
    Board forced;
    int a,b,nodes=0;
    bool reverse;
    const M* arc;
    Proof(const Board& rows,const Profile& h,bool r,const M* masks):reverse(r),arc(masks){
        for(int i=0;i<9;++i){
            graphs.emplace_back(rows[i],h[i],r);
            forced.emplace_back(rows[i].size());
        }
    }
    int visit(Domains d,int cap){
        if(++nodes>cap) return -1;
        int split[9];
        for(int step=1;step<=150;++step){
            auto original=d;
            fill(split,split+9,-1);
            for(int j=0;j<9;++j){
                int i=reverse?8-j:j;
                if(!graphs[i].prune(d,arc,a,b,forced[i],split[i])) return 1;
            }
            if(check(d)!=3) return 1;
            if(d==original){
                if(cap==1) return 0;
                for(int i=0;i<9;++i) if(split[i]>=0){
                    for(int z=0;z<2;++z){
                        forced[i][split[i]]=graphs[i].q+(reverse?1-z:z);
                        int status=visit(d,cap);
                        forced[i][split[i]]=0;
                        if(status!=1) return status;
                    }
                    return 1;
                }
                return 0;
            }
        }
        return -1;
    }
    int test(int x,int y,int cap){
        a=x;b=y;nodes=0;
        Domains d;
        d.fill(all);
        return visit(d,cap);
    }
};
#ifndef SKIP_FREE_DRIVER
int main(){
    auto start=Clock::now();
    Board rows(9);
    for(auto& row:rows){
        int n;cin>>n;row.resize(n);
        for(int& v:row) cin>>v;
    }
    M arc[83]={};
    for(int z=0;z<83;++z) for(int j=0;j<30;++j) arc[z]|=M(1)<<((z+j)%83);
    int w;
    map<Profile,vector<int>> groups;
    while(cin>>w){
        Profile h;
        for(int i=0;i<9;++i) h[i]=rows[i].size()/w;
        groups[h].push_back(w);
    }
    map<Profile,vector<pair<int,int>>> remaining;
    for(auto [h,ws]:groups){
        if(Clock::now()-start>chrono::seconds(900)) return 0;
        Proof f(rows,h,false,arc),r(rows,h,true,arc);
        for(int a=0;a<83;++a)for(int b=0;b<83;++b){
            int x=f.test(a,b,1),y=r.test(a,b,1);
            if(x!=1 || y!=1) remaining[h].emplace_back(a,b);
        }
        for(int w0:ws){
            Board plant=rows;
            for(auto& row:plant){
                int p=0;
                for(int c=0;c<w0;++c){
                    int ht=row.size()/w0+(c<row.size()%w0),end=p+ht;
                    for(;p<end;++p) row[p]=(7*(p%30+w0*ht+11*end)+2)%83;
                }
            }
            for(bool rev:{false,true}){
                Proof positive(plant,h,rev,arc);
                assert(!positive.test(w0%83,11,1));
            }
        }
        cout<<0<<" "<<ws.front()<<" "<<ws.size()<<" "<<remaining[h].size()<<endl;
    }
    for(auto [h,ws]:groups){
        Proof f(rows,h,false,arc),r(rows,h,true,arc);
        int failed=0,open=0,caps=0;
        long long calls=0;
        for(auto [a,b]:remaining[h]){
            if(Clock::now()-start>chrono::seconds(900)) break;
            int x=f.test(a,b,1000),y=r.test(a,b,1000);
            if(x==1 && y==1) ++failed;
            else if(!x && !y) ++open;
            else ++caps;
            calls+=f.nodes+r.nodes;
        }
        cout<<1<<" "<<ws.front()<<" "<<failed<<" "<<open<<" "<<caps<<" "<<calls<<endl;
    }
}
#endif
