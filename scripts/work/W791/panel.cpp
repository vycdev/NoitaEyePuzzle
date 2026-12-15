#define W791_LIBRARY
#include "support.cpp"
struct Physical {
    Step step;
    Deck gather[N];
    Physical(vector<pair<int,int>> log):step(log){
        for(int k=0;k<N;k++){
            gather[k]=step.u;
            swap(gather[k][step.x[k]],gather[k][step.y[k]]);
        }
    }
};
struct Proof {
    int t=-1,passes=0,kind=0;
};
Proof propagate(const Packet &p,int f,int h,const Physical &m,int a,int b){
    Mask forced=0;
    int passes=0;
    bool planted=p.known[0]!=0;
    int max_t=-1;
    auto safe=[&](int r,int k){
        Mask required=forced|bit(r);
        bool test=!(required&bit(m.step.pos[k][r]));
        bool alt=true;
        for(Mask v=required;v;v&=v-1)
            if(m.gather[k][low(v)]==r){alt=false;break;}
        assert(test==alt);
        return test;
    };
    for(;;){
        passes++;
        Mask before=forced;
        CardSets d{};
        for(int i=0;i<N;i++) d[i]=bit(p.d[i]);
        vector<Mask> history;
        for(int t=0;t+f<(int)p.w[h].size();t++){
            max_t=max(t,max_t);
            int g=p.w[h][t+f];
            Mask sites=bit(p.where[g]),alt=0;
            for(Mask opts:history){
                Mask next=0;
                for(Mask msk=sites;msk;msk&=msk-1){
                    int j=low(msk);
                    if(opts&~m.step.incident[j]) next|=bit(m.step.pos[0][j]);
                    for(Mask v=opts&m.step.incident[j];v;v&=v-1)
                        next|=bit(m.step.pos[low(v)][j]);
                }
                sites=next;
            }
            for(int j=0;j<N;j++) if(d[j]&bit(g)) alt|=bit(j);
            assert(sites==alt && sites);
            Mask allowed=0,choices=0;
            for(Mask v=sites;v;v&=v-1){
                int r=low(v);
                for(int k:{0,(a*r+b)%N}) if(safe(r,k)){
                    allowed|=bit(r);
                    choices|=bit(k);
                }
            }
            if(planted) assert(allowed&bit(p.truth[h][t]));
            if(!allowed) return {max_t,passes,1};
            if(pop(allowed)==1 && !(forced&allowed)){
                forced|=allowed;
                if(pop(forced)>37) return {max_t,passes,2};
                for(Mask v=forced;v;v&=v-1){
                    int r=low(v);
                    if(!safe(r,0) && !safe(r,(a*r+b)%N)) return {max_t,passes,3};
                }
            }
            // Extra positions from dropped choices only weaken the
            // relaxation. Propagate the union of still legal permutations.
            CardSets next{};
            for(Mask v=choices;v;v&=v-1){
                auto &u=m.gather[low(v)];
                for(int r=0;r<N;r++) next[r]|=d[u[r]];
            }
            d=next;
            history.push_back(choices);
        }
        if(forced==before) return {-1,passes,0};
    }
}
int main(){
    vector<pair<int,int>> log;
    for(int i=N-1;i>0;i--){int j;cin>>j;log.emplace_back(i,j);}
    Physical fwd(log);
    reverse(log.begin(),log.end());
    Physical back(log);
    int size;cin>>size;
    while(size--){
        Packet p;p.read();
        if(p.known[0]){
            for(int h=0;h<9;h++) assert(!propagate(p,p.known[0],h,p.known[1]?back:fwd,
                                                    p.known[2],p.known[3]).kind);
            cout<<"plant "<<p.name<<endl;
            continue;
        }
        for(int h=0;h<9;h++) for(int f:{1,3}) for(int r:{0,1}){
            map<int,int> ts,kinds,passes;
            for(int a:{1,82}) for(int b=0;b<N;b++){
                Proof z=propagate(p,f,h,r?back:fwd,a,b);
                ts[z.t]++;kinds[z.kind]++;passes[z.passes]++;
                if(!z.kind) cout<<"open "<<p.name<<" "<<h<<" "<<f<<" "<<r<<" "<<a<<" "<<b<<endl;
            }
            cout<<"stats "<<p.name<<" "<<h<<" "<<f<<" "<<r;
            hist(ts);hist(kinds);hist(passes);cout<<endl;
            assert(double(clock())/CLOCKS_PER_SEC<1450);
        }
    }
    cout<<"cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
