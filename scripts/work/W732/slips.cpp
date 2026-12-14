#include "expansion.hpp"
using Wide=__uint128_t;
string decimal(Wide x){
    if(!x) return "0";
    string t;
    while(x){ t+=char('0'+x%10);x/=10; }
    reverse(t.begin(),t.end());
    return t;
}
struct Range {
    int l,r,sign;
    int size()const{return (r-l)*(sign ? 1:2);}
};

// Prefix masks for the primary graph builder. Verification inverts
// a spelling-clock index into possible original panel positions.
struct Builder {
    Rows p;
    int m,a,end;
    Range box[9];
    U nodes=0;
    Wide total=0,covered=0,weak=0;
    bool stopped=false;
    int peak=0;
    int limit;
    void read(int count,int cap,int budget){
        m=count; a=cap; limit=budget; end=0;
        p=read_rows(m);
        total=1;
        for(auto &row:p){
            end=max(end,int(row.size())+1);
            total*=row.size();
        }
        assert(end<192 && m<=9);
    }
    Graph columns(){
        Bits v[192]{};
        Graph g{};
        for(int i=0;i<m;i++){
            auto z=box[i];
            for(int t=0;t<z.l;t++) v[t]|=bit(p[i][t]);
            if(z.sign) for(int t=z.r;t<int(p[i].size());t++) v[t+z.sign]|=bit(p[i][t]);
        }
        for(int t=0;t<end;t++){
            g.live|=v[t];
            for(Bits b=v[t];b;b&=b-1) g.closed[first(b)]|=v[t];
        }
        return g;
    }
    Graph inverse(){
        Graph g{};
        for(int t=0;t<end;t++){
            Bits seen=0;
            int y[9],n=0;
            for(int j=0;j<m;j++){
                auto z=box[j];
                int x=t;
                if(x>=z.l){
                    if(!z.sign) continue;
                    x-=z.sign;
                    if(x<z.r || x>=int(p[j].size())) continue;
                }
                y[n++]=p[j][x];
                seen|=bit(y[n-1]);
            }
            g.live|=seen;
            for(int j=0;j<n;j++) g.closed[y[j]]|=seen;
        }
        return g;
    }
    template<bool Verify>
    bool proof(bool leaf){
        Graph g=Verify ? inverse() : columns();
        // Keep only the 5- and 7-set tests in the interior. Order
        // small neighborhoods first to find insufficient cuts early.
        if(leaf){int kind;return exclude<Verify>(g,a,kind);}
        int n=weight(g.live);
        Bits data[82];
        int i=0;
        for(Bits v=g.live;v;v&=v-1){
            auto r=g.closed[first(v)];
            data[i++]=Verify ? g.live^r : r;
        }
        // Bucket on degree using two cut points.
        auto degree=[n](Bits x){ return Verify?n-weight(x):weight(x); };
        auto cut=partition(data,data+n,[&](Bits x){return degree(x)<=16;});
        partition(cut,data+n,[&](Bits x){return degree(x)<=23;});
        for(int k:{5,7}){
            if(k>n-a) continue;
            bool failed;
            if constexpr(Verify) failed=biclique(data,n,k,n-a-k+1,g.live);
            else failed=small(data,n,k,0,a+k);
            if(!failed) return true;
        }
        return false;
    }
    template<bool Verify>
    void walk(Wide mass,int depth){
        if(stopped) return;
        ++nodes;
        if((nodes&8191)==0 && double(clock())/CLOCKS_PER_SEC>=limit){
            stopped=true;return;
        }
        peak=max(peak,depth);
        if(proof<Verify>(mass==1)){covered+=mass;return;}
        if(mass==1){++weak;return;}
        int pick=0;
        for(int i=1;i<m;i++) if(box[i].size()>box[pick].size()) pick=i;
        auto v=box[pick];
        Wide other=mass/v.size();
        if(!v.sign){
            for(int sign:{-1,1}){
                box[pick].sign=sign;
                walk<Verify>(mass/2,depth+1);
            }
        }else{
            int mid=(v.l+v.r)/2;
            box[pick].r=mid;
            walk<Verify>(other*(mid-v.l),depth+1);
            box[pick]={mid,v.r,v.sign};
            walk<Verify>(other*(v.r-mid),depth+1);
        }
        box[pick]=v;
    }
    template<bool Verify>
    void partition_events(int i,int fixed,Wide mass){
        if(stopped) return;
        if(i==m){walk<Verify>(mass,0);return;}
        int n=p[i].size();
        for(int k=0;k<3;k++){
            int l=k*n/3,r=(k+1)*n/3;
            if(l==r) continue;
            // Last third has no certain suffix. Keep both signs together.
            if(fixed || r==n){
                box[i]={l,r,fixed};
                partition_events<Verify>(i+1,fixed,mass*box[i].size());
            }else{
                for(int s:{-1,1}){
                    box[i]={l,r,s};
                    partition_events<Verify>(i+1,fixed,mass*box[i].size());
                }
            }
        }
    }
    template<bool Verify>
    void run(int fixed){
        if(!fixed) total<<=m;
        if(double(clock())/CLOCKS_PER_SEC>=limit) stopped=true;
        partition_events<Verify>(0,fixed,1);
        assert(stopped || covered+weak==total);
        cout<<decimal(total)<<' '<<decimal(covered)<<' '<<decimal(weak)<<' '<<nodes<<' '<<peak<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    void planted(){
        for(int i=0;i<m;i++){
            int t,s; cin>>t>>s;
            box[i]={t,t+1,s};
        }
        for(int iter=0;iter<3;iter++){
            auto a1=columns(),a2=inverse();
            assert(a1.live==a2.live);
            for(int i=0;i<82;i++) assert(a1.closed[i]==a2.closed[i]);
            assert(!proof<true>(true) && !proof<false>(true));
            for(int i=0;i<m;i++){
                box[i].l/=2;
                box[i].r=(p[i].size()+box[i].r+1)/2;
                if(iter) box[i].sign=0;
            }
        }
        cout<<"ok"<<endl;
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);
    assert(argc==2);
    int m,a,budget,sign;
    while(cin>>m>>a>>budget>>sign){
        Builder x;
        x.read(m,a,budget);
        if(sign==2) x.planted();
        else if(string(argv[1])=="primary") x.run<false>(sign);
        else x.run<true>(sign);
    }
}
