// Second scan. Spaces delimit words. Track word ordinals at both token edges.
#include <vector>
#include <algorithm>
using namespace std;
struct Atom {int key, left, right;};
extern "C" void audit(const unsigned char *p,int n,const unsigned char *g,int mode,int *c){
    vector<Atom> a;
    a.reserve(n);
    int w=0;
    for(int k=0;k<n;k++){
        if(p[k]==32){w++;continue;}
        if(mode && !a.empty() && (a.back().key>>16)==p[k]){
            a.back().key++;
            a.back().right=w;
        }else a.push_back({(int(p[k])<<16)+1,w,w});
    }
    int N=a.size();
    vector<unsigned char> whole(N,0);
    for(int i=0;i+9<=N;i++){
        int id=a[i].left;
        whole[i]=a[i+8].right==id && (!i||a[i-1].right<id)
            && (i+9==N||a[i+9].left>id);
    }
    int mask=0, end=0, used=0, stretch=0;
    for(int j=28;j<N;j++){
        bool equal=a[j].key==a[j-28].key;
        mask=((mask<<1)|int(equal))&511;
        stretch=equal?stretch+1:0;
        if(stretch==9)c[17]++;
        c[18]=max(c[18],stretch);
        if(j<36)continue;
        int i=j-36;
        c[0]++;
        bool word=whole[i]&&whole[i+28];
        c[1]+=word;
        if((mask&0b101011011)!=0b101011011) continue;
        if(i>=end)c[15]++;
        if(i>=used){c[16]++; used=i+37;}
        end=i+37;
        bool nine=mask==511;
        c[2]++;c[3]+=nine;c[4]+=word;c[5]+=word&&nine;
        // Predecessors determine compatibility. Pair counts give Hamming loss.
        int loss=0,bound=0,types=0;
        bool ok=true,train=true;
        for(int x=0;x<37;x++){
            int u=-1,v=-1,ps=0,pg=0,both=0;
            bool known=false;
            for(int y=0;y<x;y++){
                bool s=a[i+y].key==a[i+x].key, t=g[y]==g[x];
                if(s){u=y;ps++;known|=y<28;}
                if(t){v=y;pg++;}
                both+=s&&t;
            }
            ok&=u==v;
            if(x==27)train=ok;
            if(x>=28&&known){bound++;types+=u<28;}
            loss+=ps+pg-2*both;
        }
        c[6]+=train;c[7]+=train&&bound>=6;c[8]+=ok&&bound>=6;
        c[9]+=ok&&bound>=6&&word;c[10]+=ok&&bound>=6&&word&&nine;
        c[11]=min(c[11],loss);
        if(word)c[12]=min(c[12],loss);
        if(word&&nine)c[13]=min(c[13],loss);
        c[14]+=ok&&word&&nine&&types>=6;
    }
}
