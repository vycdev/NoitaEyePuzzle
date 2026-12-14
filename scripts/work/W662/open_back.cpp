// Reverse traversal. Count invalid boundaries on 64 trajectories simultaneously
// using binary bit planes. Alignment is measured from the opposite end.
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <ctime>
#include <cassert>
#include <cstdint>
using namespace std;
using U=uint64_t;
struct Song {int band,id; vector<int> t;};
int mod(int v){return (v%82+82)%82;}
struct Planes{
    U v[6]{};
    void add(U flag){
        for(int i=0;i<6;i++){
            U carry=flag&v[i];
            v[i]^=flag;
            flag=carry;
        }
    }
    U below(const Planes& old,int limit)const{
        U borrow=0,less=0;
        for(int bit=0;bit<6;bit++){
            U left=v[bit], right=old.v[bit];
            U delta=left^right^borrow;
            borrow=(~left&right)|(~(left^right)&borrow);
            less=(limit>>bit)&1 ? (~delta|less) : (~delta&less);
        }
        return less;
    }
};
struct Min{
    long long pass=0;
    int value[7]={11,11,15,15,15,15,19};
};
// valid[phase][base][word] is a set of trajectories.
U valid[120][82][106];
struct Solve{
    int a,b,d,rail,period=0,words;
    Min output[4];
    int project(int r,int s){
#ifdef REDUCED
        return rail ? mod(s-(b-d)*r) : mod((1-b*d)*r+d*s);
#else
        return mod(d*(rail?r:s-b*r));
#endif
    }
    Solve(int a,int b,int rail,int d):a(a),b(b),d(d),rail(rail){
        vector<array<int,2>> orbits;
        bool seen[82][82]={};
        for(int s=0;s<82;s++)for(int r=0;r<82;r++){
            int t=project(r,s);
            int next=project(mod((1+a*b)*r-a*s),mod(s-b*r));
            if(!seen[t][next]){
                orbits.push_back({r,s});
                seen[t][next]=true;
            }
        }
        words=(orbits.size()+63)/64;
        while(orbits.size()%64) orbits.push_back({0,0});
        auto state=orbits;
        do{
            assert(period<120);
            for(int w=0;w<words;w++){
                U where[82]={};
                for(int bit=0;bit<64;bit++){
                    auto& q=state[64*w+bit];
                    int r=q[0],s=q[1];
                    where[project(r,s)]|=U(1)<<bit;
                    q={mod((1+a*b)*r-a*s),mod(s-b*r)};
                }
                U good=0;
                for(int i=0;i<29;i++) good|=where[i];
                for(int j=0;j<82;j++){
                    valid[period][j][w]=good;
                    good^=where[81-j]^where[(110-j)%82];
                }
            }
            period++;
        }while(state!=orbits);
    }
    void refine(const vector<U*>& legal,int w,int h,int group,int bit,Min& dest){
        dest.pass++;
        constexpr int length[]={36,38,44,46,47,49,55};
        for(int k=0;k<7;k++){
            if((length[k]-36)/8!=group) continue;
            for(int i=max(0,h-7);i<=h && i+length[k]<=(int)legal.size();i++){
                int errors=0;
                for(int j=i+1;j<i+length[k];j++)
                    errors+=1-(((legal[j][w]&legal[j-1][w])>>bit)&1);
                dest.value[k]=min(dest.value[k],errors);
            }
        }
    }
    void run(const Song& song,int parity){
        int r=0,s=0,phase=0;
        vector<U*> legal;
        for(int i=int(song.t.size())-2-parity;i>=0;i-=2){
#ifdef REDUCED
            int base=project(r,s);
#else
            int base=mod(song.t[i+rail]+project(r,s));
#endif
            legal.push_back(valid[phase][base]);
            phase=(phase+1)%period;
            int x=mod((1+a*b)*r-a*s-song.t[i]);
            s=mod(s-b*r-song.t[i+1]);
            r=x;
        }
        int n=legal.size();
        Planes slots[6][106],running[106];
        for(int j=0;j+4<n;j+=4){
            if(j%8==0){
                copy_n(running,words,slots[(j/8)%6]);
            }
            for(int w=0;w<words;w++){
                U x=legal[j][w];
                Planes p=running[w];
                for(int t=1;t<=4;t++){
                    U y=legal[j+t][w];
                    p.add(~(x&y)); x=y;
                }
                running[w]=p;
                if(j%8==0 && j>=24){
                    for(int g=0;g<=2 && j>=24+8*g;g++){
                        int start=j-24-8*g;
                        U mask=p.below(slots[(start/8)%6][w],11+4*g);
                        while(mask){
                            refine(legal,w,start,g,__builtin_ctzll(mask),output[song.band]);
                            mask&=mask-1;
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
        for(int& v:all.back().t) cin>>v;
    }
    for(int a=1;a<=8;a++)for(int b=1;b<=8;b++){
        for(int rail=0;rail<=1;rail++)for(int alt=1;alt<=8;alt++){
            int d=(rail?b:a)-alt;
#ifdef REDUCED
            if(!rail) d=-alt;
#else
            if(!d) continue;
#endif
            Solve task(a,b,rail,d);
            for(auto& song:all)for(int parity=0;parity<2;parity++) task.run(song,parity);
            for(auto& s:task.output){
                for(auto x:s.value) cout<<x<<" ";
                cout<<s.pass<<"\n";
            }
            if(clock()>1800.0*CLOCKS_PER_SEC) return 2;
        }
        cerr<<a<<" "<<b<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<endl;
}
