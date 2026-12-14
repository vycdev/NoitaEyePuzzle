// Projected likelihood certificate, forward SIMD traversal on Apple Silicon.
#include <arm_neon.h>
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
using V=uint8x16_t;
using B=unsigned char;
constexpr int sizes[7]={36,38,44,46,47,49,55};
constexpr int caps[7]={11,11,15,15,15,15,19};
int mod(int x){return (x%82+82)%82;}
struct Song{int band,id;vector<int> t;};
struct Record{
    int best[7]={11,11,15,15,15,15,19};
    long long picked=0;
    int example[4]={};
};
struct Scan{
    int a,b,d,rail,period=0,groups;
    alignas(16) B diff[120][6724+12];
    Record stats[4];
    int form(int r,int w){
#ifdef REDUCED
        return rail ? w+d*r : r+d*w;
#else
        return d*(rail?r:w);
#endif
    }
    Scan(int a,int b,int rail,int d):a(a),b(b),d(d),rail(rail){
        bool seen[82][82]={};
        int n=0;
        for(int r=0;r<82;r++)for(int w=0;w<82;w++){
            int h=r,l=w;
            int first=mod(form(r,w)), second=mod(form(r+a*(w+b*r),w+b*r));
            if(seen[first][second]) continue;
            seen[first][second]=true;
            int t=0;
            do{
                assert(t<120);
                diff[t++][n]=mod(form(h,l));
                l=(l+b*h)%82; h=(h+a*l)%82;
            }while(h!=r || l!=w);
            period=max(period,t);
            n++;
        }
        // Repeat short orbits, with a second pass for the zero orbit.
        n=0;
        for(int r=0;r<82;r++)for(int w=0;w<82;w++){
            int h=r,l=w;
            int first=mod(form(r,w)), second=mod(form(r+a*(w+b*r),w+b*r));
            if(!seen[first][second]) continue;
            seen[first][second]=false;
            for(int t=0;t<period;t++){
                diff[t][n]=mod(form(h,l));
                l=(l+b*h)%82; h=(h+a*l)%82;
            }
            assert(h==r && l==w);
            n++;
        }
        groups=(n+15)/16;
        for(int i=0;i<period;i++) fill(diff[i]+n,diff[i]+16*groups,diff[i][0]);
    }
    void candidate(Record& rec,int song,int parity,const vector<int>& z,int lane,int anchor,int stage){
        ++rec.picked;
        int left=max(anchor-7,0),right=min(int(z.size()),anchor+sizes[stage==0?1:stage==1?5:6]);
        int count[64]={},last=0;
        for(int j=left;j<right;j++){
            int bad=(z[j]+diff[j%period][lane])%82>=29;
            count[j-left+1]=count[j-left]+(bad|last);
            last=bad;
        }
        for(int k=stage==0?0:stage==1?2:6;k<(stage==0?2:stage==1?6:7);k++){
            for(int st=left;st<=anchor && st+sizes[k]<=right;st++){
                int v=count[st-left+sizes[k]]-count[st-left+1];
                if(v<rec.best[k]){
                    rec.best[k]=v;
                    rec.example[0]=song; rec.example[1]=parity+2*st;
                    rec.example[2]=diff[st%period][lane];
                    rec.example[3]=diff[(st+1)%period][lane];
                }
            }
        }
    }
    void run(const Song& song,int parity){
        Record& rec=stats[song.band];
        vector<int> z;
        int r=0,w=0;
        for(int i=parity;i+1<(int)song.t.size();i+=2){
            w=(w+b*r+song.t[i+1])%82;
            r=(r+a*w+song.t[i])%82;
#ifdef REDUCED
            z.push_back(mod(form(r,w)));
#else
            z.push_back(mod(song.t[i+rail]+form(r,w)));
#endif
        }
        int n=z.size();
        V prev[421],price[421]={},history[6][421]={};
        auto bad=[](V x){return vandq_u8(vcgeq_u8(x,vdupq_n_u8(29)),
                    vcgeq_u8(vsubq_u8(x,vdupq_n_u8(82)),vdupq_n_u8(29)));};
        for(int l=0;l<groups;l++)
            prev[l]=bad(vaddq_u8(vld1q_u8(diff[0]+16*l),vdupq_n_u8(z[0])));
        for(int i=0;i+4<n;i+=8){
            int slot=(i/8)%6;
            for(int l=0;l<groups;l++) history[slot][l]=price[l];
            for(int s=1;s<=8 && i+s<n;s++){
                V extra=vdupq_n_u8(z[i+s]);
                B* row=diff[(i+s)%period];
                for(int l=0;l<groups;l++){
                    V curr=bad(vaddq_u8(vld1q_u8(row+16*l),extra));
                    price[l]=vsubq_u8(price[l],vorrq_u8(curr,prev[l]));
                    prev[l]=curr;
                }
                if(s==4 && i>=24){
                    for(int j=0;j<=2 && i>=24+8*j;j++){
                        int anchor=i-24-8*j;
                        V* old=history[(slot+3-j)%6];
                        int threshold=11+4*j;
                        for(int l=0;l<groups;l++){
                            V test=vsubq_u8(price[l],old[l]);
                            if(vminvq_u8(test)<threshold){
                                for(int m=0;m<16;m++) if(test[m]<threshold)
                                    candidate(rec,song.id,parity,z,16*l+m,anchor,j);
                            }
                        }
                    }
                }
            }
        }
    }
};
int main(){
    vector<Song> all;
    int band,id,n;
    while(cin>>band>>id>>n){
        all.push_back({band,id,vector<int>(n)});
        for(int& x:all.back().t) cin>>x;
    }
    for(int a=1;a<=8;a++)for(int b=1;b<=8;b++){
        for(int rail=0;rail<=1;rail++)for(int alt=1;alt<=8;alt++){
            int d=(rail?b:a)-alt;
#ifdef REDUCED
            if(!rail) d=-alt;
#else
            if(!d) continue;
#endif
            Scan scan(a,b,rail,d);
            for(auto& song:all)for(int parity=0;parity<2;parity++) scan.run(song,parity);
            for(auto& s:scan.stats){
                for(auto x:s.best) cout<<x<<" ";
                for(auto x:s.example) cout<<x<<" ";
                cout<<s.picked<<"\n";
            }
            if(clock()>1800.0*CLOCKS_PER_SEC) return 2;
        }
        cerr<<a<<" "<<b<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<endl;
}
