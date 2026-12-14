// Primary: advance one event at a time, retaining global signed differences.
#include "search.hpp"
struct Event: Search{
    Mask full;
    Packet pos;
    struct State{
        Mask T=0, diff=0, speeds=0, blocked=0;
    };
    void prepare() override {
        full=bit(n)-1;
        Panel q(n);
        for(int i=0;i<n;i++)q[deck[i]]=i;
        pos=packets;
        for(auto &p:pos)for(int &x:p)x=q[x];
    }
    Mask shift(Mask x,int d)const{
        return ((x<<d)&full)|(x>>(n-d));
    }
    bool force(State &z,int r){
        if(z.T&bit(r))return true;
        if((z.blocked&bit(r)) || countbits(z.T)==A)return false;
        z.T |= bit(r);
        Mask forward=shift(z.T,n-r);
        z.diff |= forward;
        for(Mask m=forward&~Mask(1);m;m&=m-1) z.diff|=bit(n-first(m));
        z.blocked |= shift(z.speeds,r);
        return true;
    }
    bool enough(Mask free,Mask speeds,int need){
        if(countbits(free)<need)return false;
        if(need<=1)return true;
        // Keep one undirected speed at a time. Every residual run is a path.
        for(Mask ds=speeds & (bit(n/2+1)-1);ds;ds&=ds-1){
            int d=first(ds), upper=0;
            Mask live=free;
            while(live && upper<need){
                Mask starts=live&~shift(live,d);
                if(!starts){upper+=countbits(live)/2;break;}
                upper+=countbits(starts);
                live &= ~(starts|shift(starts,d));
            }
            if(upper<need)return false;
        }
        return true;
    }
    bool finish(Mask T, Mask free, Mask speeds){
        tick(true);
        int need=A-countbits(T);
        if(!need){verify(T);return true;}
        if(!enough(free,speeds,need))return false;
        // Minimum residual degree. Degree <=1 admits inclusion by exchange.
        int degree=n,x=-1;
        for(Mask m=free;m;m&=m-1){
            int v=first(m), deg=countbits(free & shift(speeds,v));
            if(deg<degree){degree=deg;x=v;if(degree<=1)break;}
        }
        free^=bit(x);
        if(finish(T|bit(x),free&~shift(speeds,x),speeds))return true;
        return degree>1 && finish(T,free,speeds);
    }
    bool branch(int j,int t,int u,State z){
        int p=group[j];
        const auto &q=pos[p];
        // At reset, or just after reading h with current rotation u.
        if(t==0 && (q[0]==h || !force(z,q[0])))return false;
        if(again(j,t,z.T,z.speeds))return false;
#ifdef AHEAD
        if(!ahead(j,z.T,z.blocked,z.speeds,z.diff))return false;
#endif
        int prefer=guide(p,t);
        for(Mask choices=full & ~z.diff;choices;){
            int d=choices&bit(prefer)?prefer:first(choices);
            choices^=bit(d);
            tick();
            State y=z;
            if(!(y.speeds&bit(d))){
                y.speeds|=bit(d)|bit(n-d);
                y.blocked|=shift(y.T,d)|shift(y.T,n-d);
            }
            if(!enough(full&~(y.T|y.blocked),y.speeds,A-countbits(y.T))){
                s.bound++; continue;
            }
            int v=u;
            if(t){
                steps[p][t-1]=d;
                v=(v+d)%n;
            }
            for(int i=t;i<int(q.size());i++){
                int r=(q[i]-v+n)%n;
                if((i==t && r==h) || !force(y,r)){s.fail++;break;}
                steps[p][i]=d;
                s.depth=max(s.depth,i+1);
                if(i+1==int(q.size())){
                    if(j+1<int(group.size())){
                        if(branch(j+1,0,0,y))return true;
                    }else{
                        s.leaves++;
                        if(finish(y.T,full&~(y.T|y.blocked),y.speeds))return true;
                    }
                    break;
                }
                if(r==h){
                    if(branch(j,i+1,v,y))return true;
                    break;
                }
                v=(v+d)%n;
            }
        }
        return false;
    }
    bool solve()override{
        seen.clear();
        State z;
        force(z,h);
#ifndef ORIGINAL
        for(int p:group)if(pos[p][0]==h || !force(z,pos[p][0]))return false;
#endif
        return branch(0,0,0,z);
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Event search;
    while(search.run()){}
}
