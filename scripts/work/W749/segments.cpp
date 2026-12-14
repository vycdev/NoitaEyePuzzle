// I. W739 tables. Follow the first zero on each word's row and restart on the next row.
#include "audit.hpp"
using Mask = __uint128_t;
static Answer segments(const Packet &r, const Key &h, const Answer &caps){
    Answer out{};
    int k=0, t=0, used=0;
    Mask letters=0;
    auto stop=[&](int why){
        while(k<3)out[k++]=t*8+why;
        return out;
    };
    for(int i=0;i<r.n;i++){
        const Panel &p=r.p[i];
        for(int q=0;q<p.n;){
            const int *row=p.table[q];
            int len=min(p.n-q, r.w+1);
            for(int j=0;j<len;j++){
                int a=row[j]<0?~row[j]:row[j];
                int v=a-h[j];
                if(v==0){
                    if(!j)return stop(EMPTY);
                    q+=j+1; t++;
                    break;
                }
                if(j==r.w)return stop(LONGWORD);
                if(row[j]<0)return stop(ZERO);
                if(v<0)v+=r.m;
                Mask bit=Mask(1)<<v;
                if(!(letters&bit)){
                    letters|=bit; used++;
                    while(used>caps[k]){
                        out[k++]=t*8+EXCESS;
                        if(k==3)return out;
                    }
                }
                t++;
                if(j+1==len)q+=len;
            }
        }
    }
    return stop(PASS);
}
static const Answer sizes={26,29,36};
static void enumerate(int ci, const Packet &r, const vector<Key>& registry){
    Key h{};
    Audit a;
    U id=0;
    for(const Key &key:registry)
        for(int x=0;x<82;x++){
            for(int j=0;j<33;j++)h[j]=(key[j]+x)%82;
            a.record(id++,segments(r,h,sizes));
        }
    a.write(ci,0);
    for(int d=1;d<=4;d++){
        Audit b;
        U stop=1;
        for(int j=0;j<d+(d<4);j++)stop*=82;
        for(id=0;id<stop;id++){
            U z=id;
            for(int j=0;j<d;j++){h[j]=z%82; z/=82;}
            int q=int(z);
            for(int j=d;j<=32;j++)h[j]=(h[j-d]+q)%82;
            b.record(id,segments(r,h,sizes));
        }
        b.write(ci,d);
    }
}
int main(int argc,char** argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Packet r;
    int n; cin >> n;
    if(argc==2 && string(argv[1])=="check"){
        for(int i=0;i<n;i++){
            r.read();
            int cnt; Answer caps; cin>>cnt;
            for(int& v:caps)cin>>v;
            for(int j=0;j<cnt;j++){
                Key k{};
                for(int p=0;p<=r.w;p++)cin>>k[p];
                for(int c:segments(r,k,caps))cout<<c<<' ';
                cout<<'\n';
            }
        }
    } else {
        int nw; cin>>nw;
        vector<Key> words(nw);
        for(auto& k:words){
            int m; cin >>m; vector<int>x(m); for(auto&v:x)cin>>v;
            for(int j=0;j<33;j++)k[j]=x[j%m]%82;
        }
        for(int i=0;i<n;i++){r.read();enumerate(i,r,words);}
    }
    assert(cin);
}
