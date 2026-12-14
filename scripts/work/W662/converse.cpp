// Reduced-mask generators, full-chain decoder. The first two natural pairs
// are deliberately dropped to stabilize the image of the carry recurrence.
#include <arm_neon.h>
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
struct Song {int band,id; vector<int> t;};
constexpr int need[7]={34,36,42,44,45,47,53};
struct Costs{
    int low[7]={11,11,15,15,15,15,19};
    int witness[5]{};
    void put(int k,int val,int song,int pos,int carry){
        if(val<low[k]){
            low[k]=val;
            witness[0]=song;witness[1]=pos;witness[2]=carry;
            witness[3]=k;witness[4]=val;
        }
    }
};
int mod(int x){return (x%82+82)%82;}
using U=uint64_t;
struct Model{
    int a,b,mask,trial;
    Costs band[4];
    // trial=1..8: y with b'=trial. trial=9..16: x with b'=b and a'=trial-8.
    void direct(const Song& song,int parity){
        int n=(int(song.t.size())-parity)/2;
        auto& dst=band[song.band];
        for(int init=0;init<(mask?82:1);init++){
            U errors=0;
            int u=mask==1?init:0,v=mask==2?init:0;
            for(int j=0;j<n;j++){
                int i=parity+2*j;
                int w=(song.t[i+1]+(mask==2?v:0))%82;
                int r=(song.t[i]+(mask==1?u:0)+a*w)%82;
                int s=(w+b*r)%82;
                int val=trial<=8?mod(s-trial*r-v):mod(r-(trial-8)*w-u);
                u=r; v=s;
                errors=(errors<<1)|(val>=29);
                if(j<35) continue;
                U touched=errors|(errors>>1);
                // All seven windows end at j. In each cap group a longer
                // window cannot improve on its shorter suffix.
                int count=__builtin_popcountll(touched&((U(1)<<33)-1));
                if(count>=19) continue;
                for(int k=0;k<7 && j>=need[k]+1;k++){
                    if(k && count>=15 && k<6) continue;
                    if(k) count=__builtin_popcountll(touched&((U(1)<<(need[k]-1))-1));
                    if(count>=19) break;
                    dst.put(k,count,song.id,i-2*(need[k]-1),init);
                }
            }
        }
    }
    void backwards(const Song& song,int parity);
};
using V=uint8x16_t;
alignas(16) unsigned char states[82][82][96];
void Model::backwards(const Song& song,int parity){
    // Solve the affine maps on a zero trajectory and its derivative.
    // Read the spectrum right to left with exact cumulative byte costs.
    int n=(int(song.t.size())-parity)/2;
    vector<const unsigned char*> path;
    int r=0,s=0,dr=mask==1,ds=mask==2;
    for(int j=0;j<n;j++){
        int i=parity+2*j;
        int x=song.t[i]+(mask==1?r:0),y=song.t[i+1]+(mask==2?s:0);
        int dx=mask==1?dr:0,dy=mask==2?ds:0;
        int R=mod(x+a*y),S=mod(b*x+(1+a*b)*y);
        int dR=mod(dx+a*dy),dS=mod(b*dx+(1+a*b)*dy);
        int l=trial-8;
        int base=trial>8?mod((1+l*b)*R-l*S-r):mod(S-trial*R-s);
        int coeff=trial>8?mod((1+l*b)*dR-l*dS-dr):mod(dS-trial*dR-ds);
        path.push_back(states[base][coeff]);
        r=R;s=S;dr=dR;ds=dS;
    }
    auto& dst=band[song.band];
    for(int lane=0;lane<(mask?82:1);lane+=16){
        V sums[64]={},last=vld1q_u8(path[n-1]+lane);
        for(int i=n-2;i>=2;i--){
            V curr=vld1q_u8(path[i]+lane);
            V high=vaddq_u8(sums[(i+1)&63],vorrq_u8(curr,last));
            sums[i&63]=high; last=curr;
            for(int k=0;k<7 && i+need[k]<=n;k++){
                V amount=vsubq_u8(high,sums[(i+need[k]-1)&63]);
                int best=vminvq_u8(amount);
                if(best<dst.low[k]){
                    int l=0;
                    while(amount[l]!=best) ++l;
                    dst.put(k,best,song.id,parity+2*i,(lane+l)%82);
                }
            }
        }
    }
}
int main(int argc,char** argv){
    for(int i=0;i<82;i++)for(int j=0;j<82;j++)for(int k=0;k<96;k++)
        states[i][j][k]=(i+j*k)%82>=29;
    vector<Song> all;
    int band,id,n;
    while(cin>>band>>id>>n){
        all.push_back({band,id,vector<int>(n)});
        for(int& v:all.back().t) cin>>v;
    }
    for(int a=1;a<=8;a++)for(int b=1;b<=8;b++){
        for(int mask=0;mask<=2;mask++)for(int trial=1;trial<=(mask==2?16:8);trial++){
            if(mask==2 && trial==b) continue;
            Model m{a,b,mask,trial};
            for(auto& song:all)for(int parity=0;parity<2;parity++){
                if(argc>1) m.backwards(song,parity);
                else m.direct(song,parity);
            }
            for(auto& r:m.band){
                for(auto x:r.low) cout<<x<<" ";
                for(auto x:r.witness) cout<<x<<" ";
                cout<<"\n";
            }
            if(clock()>1800.0*CLOCKS_PER_SEC) return 2;
        }
        cerr<<a<<" "<<b<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<endl;
}
