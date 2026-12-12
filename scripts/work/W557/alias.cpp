#include "hash.hpp"
using Collection=vector<V>;
Collection stream(bool rev,int m){
    Collection runs;
    for(auto &ws:book){
        V z;
        for(auto &w:ws){
            int c=harmony(w),b=0;
            for(int i=0;i<int(w.size());i++){
                int x=w[i],u=0;
                if(x==0||x==3||x==4)b|=1;
                if(x>=5&&x<8)b|=2;
                if(x>=8){
                    if(!rev)u=m==0?c:m==1?0:m==2?b%3:b?c:0;
                    else if(m!=1){
                        bool back=false,front=false;
                        int limit=m==2?i:int(w.size()),first=int(w.size());
                        for(int j=0;j<int(w.size());j++){
                            int mask=0;
                            switch(w[j]){
                                case 0:case 3:case 4:mask=1;break;
                                case 5:case 6:case 7:mask=2;break;
                            }
                            if(mask)first=min(first,j);
                            if(j<limit){back|=mask==1;front|=mask==2;}
                        }
                        if(m!=3||first<i)u=back==front?0:back?1:2;
                    }
                }
                int t=20*u+x;
                if(!rev)z.push_back(t+(z.size()&&z.back()==t?60:0));
                else z.push_back(3*x+u);
            }
        }
        if(rev){
            int last=-1,k=0;
            for(int &x:z){
                k=x==last?1-k:0;last=x;x=2*x+k;
            }
            reverse(z.begin(),z.end());
        }
        runs.push_back(std::move(z));
    }
    return runs;
}
struct Record{int r,a,next,mask;};
using Score=array<int,10>;
Score solve(int n,bool rev){
    auto h=stream(rev,0);
    vector<Record> rec;
    unordered_map<U,int> dict;dict.reserve(450000);
    for(int r=0;r<50;r++){
        Index ix(h[r]);
        ix.roll(n,[&](int a,U key,int){
            int &v=dict[key];
            rec.push_back({r,a,v,0});v=rec.size();
        });
    }
    for(int m=0;m<4;m++){
        auto v=stream(rev,m);
        for(int r=0;r<50;r++){
            Index ix(v[r]);
            ix.roll(n,[&](int a,U key,int){
                auto it=dict.find(key);if(it==dict.end())return;
                auto q=v[r].data()+a;
                for(int l=it->second;l;l=rec[l-1].next){
                    auto &s=rec[l-1];
                    bool same=s.r==r&&a==s.a;
                    if(!m&&same)continue;
                    auto p=h[s.r].data()+s.a;
                    if(rev){
                        if(firsts(p,n)!=firsts(q,n))continue;
                    }else{
                        int x[128]={},y[128]={};
                        for(int i=0;i<n;i++){
                            if(x[p[i]]!=y[q[i]])
                                break;
                            x[p[i]]=y[q[i]]=i+1;
                        }
                        if(x[p[n-1]]!=n)continue;
                    }
                    if(!m){
                        bool letters=true;
                        for(int j=0;j<n;j++)
                            if(rev?p[j]/6!=q[j]/6:p[j]%20!=q[j]%20){letters=false;break;}
                        s.mask|=letters?1:2;
                    }else s.mask|=(1<<(2*m))|(same?1<<(2*m+1):0);
                }
            });
        }
    }
    Score score={};
    for(auto e:rec){
        score[0]++;score[1]+=bool(e.mask&3);
        for(int j=0;j<8;j++)score[2+j]+=(e.mask>>j)&1;
    }
    return score;
}
int main(){
    load();for(int i=1;i<140;i++)power[i]=power[i-1]*B;
    ofstream out(O+"alias.tsv");
    out<<"length n repeat same_letters different_letters blind_any blind_same causal_any causal_same late_any late_same\n";
    for(auto &q:wire[0]){
        auto v=solve(q.size(),false);
        assert(v==solve(q.size(),true));
        out<<q.size();for(int x:v)out<<' '<<x;out<<endl;
    }
    cout<<elapsed()<<endl;
}
