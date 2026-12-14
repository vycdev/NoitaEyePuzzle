#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
using M=unsigned __int128;
using T=array<int,9>;
using State=array<M,14>;
#ifdef PACKING
const int maxattempt=20000000;
#else
const int maxattempt=100000000;
#endif
int n[9],c[9][135],h[9],k,profile;
int idx[2][9]={{3,1,7,5,8,0,6,2,4},{1,3,8,5,7,6,0,4,2}};
M allow_[83];
T tuple_,plant;
vector<int> starts[9];
vector<T> okay;
int attempts;
bool seenplant;
void build(int i,bool alt){
    set<int> offsets;
    h[i]=(n[i]+9-profile)/10;
    if(alt){
        int q=n[i]/10,r=n[i]%10;
        int a=r-(profile<r),b=9-a;
        for(int x=0;x<=a;x++)for(int y=0;y<=b;y++)
            offsets.insert(n[i]-h[i]-x*(q+1)-y*q);
    }else{
        for(int s=0;s<1024;s++)if(!(s>>profile&1)){
            int pos=0;
            for(int j=0;j<10;j++)if(s>>j&1)pos+=(n[i]+9-j)/10;
            offsets.insert(pos);
        }
    }
    starts[i].assign(offsets.begin(),offsets.end());
}
bool valid(int last){
    // A smallest containing interval starts on an observed rank.
    for(int d=0;d<14;d++){
        int v[9],m=0;
        for(int z=0;z<=last;z++){
            int i=idx[1][z];
            if(h[i]>d)v[m++]=c[i][tuple_[i]+d];
        }
        if(!m)continue;
        bool any=false;
        for(int x=0;x<m&&!any;x++){
            bool fit=true;
            for(int y=0;y<m;y++)if((v[y]-v[x]+83)%83>=k){fit=false;break;}
            any=fit;
        }
        if(!any)return false;
    }
    return true;
}
bool visit(int a,const State& u,bool alt){
    if(a==9){
        okay.push_back(tuple_);
        if(tuple_==plant)seenplant=true;
        return true;
    }
    int i=idx[alt][a];
    for(int t:starts[i]){
        if(attempts==maxattempt)return false;
        attempts++;
        tuple_[i]=t;
        if(alt){
            if(valid(a)&&!visit(a+1,u,true))return false;
        }else{
            State s=u;
            bool possible=true;
            for(int d=0;d<h[i];d++){
                s[d]&=allow_[c[i][t+d]];
                if(!s[d]){possible=false;break;}
            }
            if(possible&&!visit(a+1,s,false))return false;
        }
    }
    return true;
}
vector<T> options[10];
int nodes;
T placed[10];
int sequence_[10];
int cover(int level){
    if(level==10)return 1;
    if(++nodes>10000000)return -1;
    int j=sequence_[level];
    for(auto& row:options[j]){
        bool good=true;
        for(int l=0;l<level&&good;l++){
            int b=sequence_[l];
            for(int i=0;i<9;i++){
                int a=row[i],z=placed[l][i];
                if(a<z+(n[i]+9-b)/10&&z<a+(n[i]+9-j)/10){good=false;break;}
            }
        }
        if(good){
            placed[level]=row;int r=cover(level+1);if(r)return r;
        }
    }
    return 0;
}
#ifndef PACKING
int main(){
    for(int p=0;p<2;p++){
        T known[10];
        for(int i=0;i<9;i++){
            cin>>n[i];for(int t=0;t<n[i];t++)cin>>c[i][t];
            for(int j=0;j<10;j++)cin>>known[j][i];
        }
        for(k=30;k<=45;k+=15){
            for(int x=0;x<83;x++){
                allow_[x]=0;
                for(int d=0;d<k;d++)allow_[x]|=M(1)<<((x+83-d)%83);
            }
            bool empty=false,capped=false;
            for(profile=0;profile<10;profile++){
                sequence_[profile]=profile;
                if(profile==3||profile==4||profile==9){
                    options[profile]=options[profile-1];
                    continue;
                }
                plant=known[profile];
                long long product=1;
                State root;root.fill((M(1)<<83)-1);
                cout<<p<<" "<<k<<" "<<profile;
                vector<T> saved;
                bool first=false;
                for(int alt=0;alt<2;alt++){
                    for(int i=0;i<9;i++){
                        auto prior=starts[i];
                        build(i,alt);
                        if(alt)assert(prior==starts[i]);else product*=starts[i].size();
                        if(p)assert(binary_search(starts[i].begin(),starts[i].end(),plant[i]));
                    }
                    if(p){
                        tuple_=plant;assert(valid(8));
                        State s=root;
                        for(int i=0;i<9;i++)for(int t=0;t<h[i];t++)
                            assert(s[t]&=allow_[c[i][plant[i]+t]]);
                    }
                    seenplant=false;okay.clear();attempts=0;
                    bool done=visit(0,root,alt);
                    if(p&&done)assert(seenplant);
                    sort(okay.begin(),okay.end());
                    if(!alt){saved=okay;first=done;}
                    if(alt&&first&&done){assert(saved==okay);empty|=okay.empty();}
                    capped|=!done;
                    cout<<" "<<attempts<<" "<<(done?int(okay.size()):-1);
                }
                options[profile]=saved;
                set<int> locations;
                for(auto& row:saved)locations.insert(row[3]);
                cout<<" "<<product<<" "<<locations.size()<<endl;
            }
            int result=-1;nodes=0;
            if(p){
                for(int i=0;i<9;i++){
                    int used[135]={};
                    for(int j=0;j<10;j++){
                        assert(binary_search(options[j].begin(),options[j].end(),known[j]));
                        int t=known[j][i],length=(n[i]+9-j)/10;
                        assert(t>=0&&t+length<=n[i]);
                        for(int d=0;d<length;d++)assert(used[t+d]++==0);
                    }
                    for(int t=0;t<n[i];t++)assert(used[t]==1);
                }
                result=1;
            }
            else if(empty)result=0;
            else if(!capped){
                sort(sequence_,sequence_+10,[](int a,int b){return options[a].size()<options[b].size();});
                result=cover(0);
                if(result==0){
                    reverse(sequence_,sequence_+10);nodes=0;
                    int again=cover(0);
                    if(again<0)result=-1;else assert(!again);
                }
            }
            cout<<p<<" "<<k<<" -1 "<<result<<" "<<nodes<<endl;
        }
    }
}
#endif
