// Follow-up 7a. Markers need not be the first hit. A marker can also
// be an ordinary letter code under the previous shift.
#include "histories.hpp"
int k,n,a,stage;
long long visits;
int states,maxDepth;
bool word(Pos,int,Bits,int);

inline int value(int panel,int start,int local,int w) {
    int t=start+local;
    int slot=clockLaw==0?t:(clockLaw==1?t-w:local);
    return (*mask)[slot][tr->y[panel][t]];
}
inline bool add(Bits &used,int z,int current) {
    int ordinary=z;
    if(stage) {
        ordinary=(z+n-current)%n;
        if(!ordinary) return false;
    }
    used |= bits[ordinary];
    return weight(used)<=a;
}
void tick() {
    if((++visits&65535)==0 && clock()>1495.*CLOCKS_PER_SEC) throw Cap{};
}

// Form all possible end indices for one panel in increasing order,
// propagating the accumulated support into the next panel.
bool choose(Pos cursor,int i,int w,Bits used,int current,int marker) {
    tick();
    while(i<9 && cursor[i]==tr->len[i]) ++i;
    if(i==9) return word(cursor,w+1,stage?used:0,marker);
    int start=cursor[i];
    int len=tr->len[i]-start;
    for(int j=0;j<len && j<=k;j++) {
        int z=value(i,start,j,w);
        if(j && z==marker) {
            cursor[i]=start+j+1;
            if(choose(cursor,i+1,w,used,current,marker)) return true;
        }
        if(j==k || !add(used,z,current)) return false;
    }
    cursor[i]=tr->len[i];
    return choose(cursor,i+1,w,used,current,marker);
}

// Process each distance into the word in descending panel order, taking
// the letter branch first. Read X(space)=n-1 in the translated model.
bool rounds(Pos pos,int i,int live,int j,int w,Bits old,int current,int marker) {
    tick();
    if(!live) return word(pos,w+1,stage?old:0,marker);
    if(i<0) {i=8;++j;}
    if(j>k) return false;
    if(!(live>>i&1)) return rounds(pos,i-1,live,j,w,old,current,marker);
    int t=pos[i]++;
    int q=clockLaw==2?j:(clockLaw==1?t-w:t);
    int z=(*mask)[q][tr->y[i][t]];
    int code=stage?(z+n-1-current)%n:z;
    int less=live^(1<<i);
    if(j<k && (!stage || code!=n-1) && weight(old|bits[code])<=a) {
        int more=pos[i]<tr->len[i]?live:less;
        if(rounds(pos,i-1,more,j,w,old|bits[code],current,marker)) return true;
    }
    if(j && marker==z)
        return rounds(pos,i-1,less,j,w,old,current,marker);
    return false;
}
bool word(Pos pos,int w,Bits used,int current) {
    if(pos==tr->len) return true;
    if(states>=2000000) throw Cap{};
    ++states;
    maxDepth=max(w,maxDepth);
    if(!replay) {
        Bits legal=(Bits(1)<<n)-1;
        for(int i=0;i<9;i++) if(tr->len[i]-pos[i]>k) {
            Bits can=0;
            for(int j=1;j<=k;j++) can|=bits[value(i,pos[i],j,w)];
            legal&=can;
            if(!legal) return false;
        }
        while(legal) {
            int b=low(legal);
            legal&=legal-1;
            if(choose(pos,0,w,used,current,b)) return true;
        }
    } else {
        int live=0;
        // A delimiter must occur by k in every long remainder, and
        // cannot lie beyond an impossible letter in that panel.
        unsigned char support[82]={};
        int need=0;
        for(int i=8;i>=0;i--) if(pos[i]<tr->len[i]) {
            live|=1<<i;
            Bits prefix=used;
            int len=tr->len[i]-pos[i];
            bool required=len>k;
            Bits choices=0;
            for(int j=0;j<len && j<=k;j++) {
                int t=pos[i]+j;
                int q=clockLaw==2?j:(clockLaw==1?t-w:t);
                int z=(*mask)[q][tr->y[i][t]];
                if(j) choices|=bits[z];
                int x=stage?(z+n-1-current)%n:z;
                prefix|=bits[x];
                if((stage && x==n-1) || weight(prefix)>a) {required=true;break;}
            }
            if(required) {
                ++need;
                while(choices) {
                    int x=low(choices);
                    ++support[x];
                    choices&=choices-1;
                }
            }
        }
        for(int b=n-1;b>=0;--b)
            if(support[b]==need && rounds(pos,8,live,0,w,used,current,b)) return true;
    }
    return false;
}

int solve() {
    states=maxDepth=0;
    visits=0;
    try {
        for(int b=0;b<(stage?n:1);b++)
            if(word({},0,0,b)) return 1;
    } catch(Cap&) {return -1;}
    return 0;
}
int main(int argc,char **argv) {
    assert(argc==2);
    replay=stoi(argv[1]);
    setup();
    Mask identity;
    identity.fill(id);
    int count;
    cin>>count;
    traces.resize(count);
    for(auto &t:traces) {
        cin>>t.lo>>t.hi;
        for(int i=0;i<9;i++) {
            cin>>t.len[i]; assert(t.len[i]<=136);
            for(int j=0;j<t.len[i];j++) {
                int v; cin>>v;
                assert(v>=0 && v<82);
                t.y[i][j]=v;
            }
        }
    }
    int index,s,stride,typ;
    while(cin>>index>>s>>stride>>typ>>clockLaw>>k>>n>>a) {
        if(typ>=0) compose(s,stride);
        mask=typ<0?&identity:&masks[typ];
        tr=&traces[index];
        stage=0;
        int fresh=solve();
        cout<<fresh<<" "<<states<<" "<<maxDepth<<" ";
        int common=fresh;
        stage=1;
        states=maxDepth=0;
        if(fresh==1) common=solve();
        cout<<common<<" "<<states<<" "<<maxDepth<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
        if(clock()>1495.*CLOCKS_PER_SEC) return 2;
    }
}
