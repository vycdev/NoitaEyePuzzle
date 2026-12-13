#include <algorithm>
#include <array>
#include <cassert>
#include <vector>
using namespace std;
using Byte=unsigned char;
using Profile=array<Byte,83>;
struct Trial{
    Profile cnt[136]{};
    int n;
    const Byte *wire;
    Trial(int w,const Byte*z):n(w),wire(z){
        for(int i=0;i<n;i++){
            cnt[i+1]=cnt[i];++cnt[i+1][wire[i]];
        }
    }
    int num=0,from[136],size[136],cls[136],groups=0,need[136];
    long long nodes=0;
    bool possible(int *l,int *r){
        nodes++;
        Profile limit[68];
        for(;;){
            for(int j=0;j<groups;j++)limit[j].fill(255);
            for(int i=0;i<num;i++){
                auto &c=limit[cls[i]];
                int x=from[i]+l[i],y=from[i]+size[i]+r[i+1];
                for(int s=0;s<83;s++)c[s]=min<int>(c[s],cnt[y][s]-cnt[x][s]);
            }
            for(int j=0;j<groups;j++){
                int supply=0;
                for(auto x:limit[j])supply+=x;
                if(supply<need[j])return false;
            }
            bool change=false;
            for(int i=0;i<num;i++){
                Profile rem=limit[cls[i]];
                int wanted=size[i];
                int x=from[i]+l[i],end=from[i]+size[i]+r[i+1];
                while(wanted && x<end){
                    int s=wire[x++];
                    if(rem[s]){rem[s]--;wanted--;}
                }
                if(wanted)return false;
                int minimum=x-from[i]-size[i];
                if(l[i+1]<minimum){l[i+1]=minimum;change=true;}
            }
            for(int i=num-1;i>=0;i--){
                Profile rem=limit[cls[i]];
                int wanted=size[i];
                int x=from[i]+l[i],end=from[i]+size[i]+r[i+1];
                while(wanted && end>x){
                    int s=wire[--end];
                    if(rem[s]){rem[s]--;wanted--;}
                }
                if(wanted)return false;
                int maximum=end-from[i];
                if(r[i]>maximum){r[i]=maximum;change=true;}
            }
            if(!change)break;
        }
        // Try the lowest possible value at the first uncertain boundary,
        // then the rest. The two exterior bounds can always be widened.
        for(int i=1;i<num;i++)if(l[i]<r[i]){
            int a[136],b[136];
            copy(l,l+num+1,a);copy(r,r+num+1,b);
            b[i]=l[i];
            if(possible(a,b))return true;
            l[i]++;
            return possible(l,r);
        }
        return true;
    }
};
extern "C" long long verify(int n,const Byte*z,int nr,int *ends,int *lens,int *tags,
                           int last,int hit,long long *tested){
    Trial t(n,z);
    int total=ends[nr-1];
    vector<int> freq(total),id(total);
    *tested=0;
    for(int u=0,lo=0;u<nr;lo=ends[u++]){
        for(int j=lo+1;j<=ends[u];j++){
            int length=0,mass=0,kinds=0,i=j;
            while(i>lo && length+lens[i-1]<=n){
                --i;
                int f=++freq[tags[i]];
                length+=lens[i];
                kinds+=f==2;
                if(f>=2)mass+=lens[i];
                int d=n-length;
                if(d>last || (d==last && hit>=0 && i>hit) || mass<12 || kinds<3)continue;
                t.num=t.groups=0;
                for(int h=i;h<j;h++)id[tags[h]]=-1;
                // Reverse both words and signs.
                int off=0;
                for(int h=j-1;h>=i;--h){
                    int c=tags[h];
                    if(freq[c]>=2){
                        if(id[c]<0)id[c]=t.groups++;
                        t.need[id[c]]=lens[h];
                        t.from[t.num]=off;
                        t.size[t.num]=lens[h];
                        t.cls[t.num++]=id[c];
                    }
                    off+=lens[h];
                }
                int left[136]={},right[136];
                fill(right,right+t.num+1,d);
                ++*tested;
                if(t.possible(left,right)!=(i==hit && d==last))return -1;
            }
            while(i<j)freq[tags[i++]]=0;
        }
    }
    return t.nodes;
}
