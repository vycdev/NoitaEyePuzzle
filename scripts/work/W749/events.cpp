// II. No word rows or normalized space. Keep the actual space coordinate and absolute positions.
#include "audit.hpp"
#ifdef W749_PHYSICAL
static U checked=0;
#endif
static Answer events(const Packet& r, const Key& k, int space, Answer caps){
    unsigned char seen[82]={};
    int j=0, s=r.stop, pos=0, size=0, fault=PASS;
    Answer ret={-1,-1,-1};
    for(int panel=0;panel<r.n;panel++){
        const Panel &b=r.p[panel];
        j=0; s=r.stop;
        for(int i=0;i<b.n;++i,++pos){
            int u=U(16807)*s%P;
            int shift=(U(2*(r.m-1))*u+P)/(2ULL*P);
            int x=b.y[i]-shift-k[j];
            if(x<0)x+=r.m;
            if(x<0)x+=r.m;
#ifdef W749_PHYSICAL
            int previous=i?b.g[i-1]:r.prev;
            int y=(x+shift+k[j])%r.m;
            assert(r.deck[y+(r.index[previous]<=y)]==b.g[i]);
            checked++;
#endif
            if(x==space){
                if(j==0){fault=EMPTY;goto done;}
                s=r.stop; j=0;
                continue;
            }
            if(++j>r.w){fault=LONGWORD;goto done;}
            s=(r.mul? U(u)*b.z[i] : U(u)+b.z[i])%P;
            if(!s){fault=ZERO;goto done;}
            if(!seen[x]){
                seen[x]=1;
                size++;
                if(size>caps[0]){
                    for(int t=0;t<3;t++)
                        if(ret[t]<0 && size>caps[t])ret[t]=pos*8+EXCESS;
                    if(ret[2]>=0)return ret;
                }
            }
        }
    }
done:
    for(int &v:ret)if(v<0)v=pos*8+fault;
    return ret;
}
static constexpr Answer caps={26,29,36};
template<int D>
static void periodic(int ci, const Packet& r){
    Audit totals;
    Key k{};
    // Any reference space is equivalent with the inverse translation of the b's.
    int space=(ci*27+51)%82;
    for(int q=0;q<(D==4?1:82);q++){
        for(int b3=0;b3<(D==4?82:1);b3++)
        for(int b2=0;b2<(D>=3?82:1);b2++)
        for(int b1=0;b1<(D>=2?82:1);b1++)
        for(int b0=0;b0<82;b0++){
            const int b[]={b0,b1,b2,b3};
            U id=q;
            for(int j=D-1;j>=0;j--)id=82*id+b[j];
#ifdef W749_PHYSICAL
            space=(ci+id)%82;
#endif
            for(int j=0;j<=32;j++)k[j]=(82-space+b[j%D]+q*(j/D))%82;
            totals.record(id,events(r,k,space,caps));
        }
    }
    totals.write(ci,D);
}
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Packet r;
    int cells;cin>>cells;
    if(argc==2 && string(argv[1])=="check"){
        for(int i=0;i<cells;i++){
            r.read(); int n; Answer sizes;cin>>n;
            for(auto&v:sizes)cin>>v;
            for(int m=0;m<n;m++){
                Key k{};
                int space=(i+m)%r.m;
                for(int j=0;j<=r.w;j++){
                    int h; cin>>h;k[j]=(h-space+r.m)%r.m;
                }
                auto v=events(r,k,space,sizes);
                cout<<v[0]<<' '<<v[1]<<' '<<v[2]<<'\n';
            }
        }
    } else {
        int n;cin>>n;
        vector<Key> words(n);
        for(Key &k:words){
            int len;cin>>len;
            for(int j=0;j<len;j++){
                int v;cin>>v;if(j<=32)k[j]=v%82;
            }
            for(int j=len;j<33;j++)k[j]=k[j-len];
        }
        for(int ci=0;ci<cells;ci++){
            r.read(); assert(r.m==82 && r.w==32);
            Audit a;
            for(int sp=0;sp<82;sp++)
                for(int w=0;w<n;w++)
                    a.record(82*w+sp, events(r,words[w],sp,caps));
            a.write(ci,0);
            periodic<1>(ci,r);periodic<2>(ci,r);periodic<3>(ci,r);periodic<4>(ci,r);
        }
    }
    assert(cin);
#ifdef W749_PHYSICAL
    cout<<"["<<checked<<","<<elapsed()<<"]"<<endl;
#endif
}
