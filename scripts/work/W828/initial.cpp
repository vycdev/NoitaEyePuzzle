// Distinct incoming previous words. Same timing and adaptive continuation.
#define main grid_entry
#include "wide.cpp"
#undef main

struct Option { Bits letters; int pos,sum; };
struct Primers {
    Option table[9][82]{};
    Bits allowed[512]={};
    Search follow;
    int groups;
    uint64_t leaves=0;
    double deadline;
    void setupRoot() {
        for(int i=0;i<9;i++){
            int length=tr->len[i];
            for(int b=0;b<82;b++){
                Bits u=0;
                int t=0,h=0;
                if(!replay) {
                    while(t<length && tr->y[i][t]!=b) {
                        int x=(82+tr->y[i][t]-b)%82;
                        u|=bits[x];h+=x;++t;
                    }
                } else {
                    t=length;
                    for(int j=length-1;j>=0;j--) if(tr->y[i][j]==b)t=j;
                    h=t*(82-b);
                    for(int j=t-1;j>=0;j--) {
                        int x=tr->y[i][j];
                        h+=x;
                        u|=bits[(x+81-b)%82];
                    }
                }
                if(1<=t && t<=32) {
                    allowed[1<<i]|=bits[b];
                    table[i][b]={u,min(length,t+1),h%82};
                }
            }
        }
        allowed[0]=all;
        for(int j=1;j<512;j++) if(j&(j-1))
            allowed[j]=allowed[j&(j-1)] & allowed[j&-j];
    }
    void tick(){
        if(follow.choices>=LIMIT || (follow.choices%1024==0 && elapsed()>deadline)) throw Cap{};
        ++follow.choices;
    }
    bool done(const Pos &at,const Pos &h,Bits u) {
        ++leaves;
        return follow.visit(at,h,1,u,-1);
    }
    bool partitions(int left,int spare,Bits taken,Bits u,Pos &at,Pos &h) {
        if(!left)return done(at,h,u);
        int anchor=left&-left;
        for(int s=left;s;s=spare==1?0:((s-1)&left)){
            if(!(s&anchor))continue;
            Bits legal=allowed[s]&~taken;
            while(legal) {
                int b=low(legal);legal&=legal-1;
                Bits extra=u;
                for(int set=s;set;set&=set-1) {
                    int i=__builtin_ctz(set);
                    const auto &q=table[i][b];
                    extra|=q.letters;
                    at[i]=q.pos;h[i]=q.sum;
                }
                if(weight(extra)>36)continue;
                tick();
                if(partitions(left^s,spare-1,taken|bits[b],extra,at,h))return true;
            }
        }
        return false;
    }
    bool assign(int left,int spare,Bits taken,Bits u,Pos &at,Pos &h) {
        if(!left)return done(at,h,u);
        int next=-1,best=83;
        Bits legal=0;
        for(int j:priority[1]) if((left>>j)&1) {
            Bits permitted=allowed[1<<j] & (spare?all:taken);
            int k=weight(permitted);
            if(!k)return false;
            if(k<best){best=k;next=j;legal=permitted;}
        }
        // When only one new code is available, all panels that must
        // use it need a common candidate.
        if(spare==1){
            Bits must=all;
            for(int s=left;s;s&=s-1)
                if(!(allowed[s&-s]&taken))must&=allowed[s&-s];
            legal&=taken|must;
        }
        while(legal){
            int b=low(legal);legal&=legal-1;
            const auto &q=table[next][b];
            if(weight(u|q.letters)>36)continue;
            tick();
            at[next]=q.pos;h[next]=q.sum;
            if(assign(left^(1<<next),spare-int(!(taken&bits[b])),
                      taken|bits[b],u|q.letters,at,h)) return true;
        }
        return false;
    }
    int solve(){
        Pos at={},h={};
        setupRoot();
        if(elapsed()>=deadline)return -2;
        try {
            return replay?assign(511,groups,0,0,at,h):partitions(511,groups,0,0,at,h);
        } catch(Cap&){return -1;}
    }
};
int main(int argc,char **argv){
    assert(argc==3);
    replay=stoi(argv[1]); clockLaw=0;
    double deadline=stod(argv[2]);
    setup();
    Mask identity;
    identity.fill(id);
    mask=&identity;
    int groups;
    while(cin>>groups) {
        Trace packet{};
        for(int i=0;i<9;i++) {
            cin>>packet.len[i];assert(packet.len[i]>0 && packet.len[i]<=140);
            for(int j=0;j<packet.len[i];j++){
                int x;cin>>x;assert(0<=x && x<82);packet.y[i][j]=x;
            }
        }
        tr=&packet;
        Primers test{};
        test.deadline=deadline;test.groups=groups;
        int ok=test.solve();
        cout<<ok<<" "<<test.follow.choices<<" "<<test.leaves<<" "
            <<test.follow.nodes<<" "<<test.follow.depth<<" "<<elapsed()<<"\n";
    }
}
