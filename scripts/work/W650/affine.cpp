#define AFFINE_COVER
#include "punctcover.cpp"
M allowed_[83];
int altOrder[9]={1,3,7,8,5,0,6,2,4};
M rotateMask(M x,int t){
    return ((x<<t)|(x>>(83-t)))&((M(1)<<83)-1);
}
// Store negative origins in the original wire chart before scaling.
bool backwards(int a,int j,const State& prev){
    if(a==9){
        if(tuples.size()>=2000000)return false;
        T row;copy_n(pos,9,row.begin());tuples.push_back(row);return true;
    }
    int i=altOrder[a];
    for(int t:options[i]){
        if(attempts==100000000||(!(attempts%65536)&&timed()))return false;
        attempts++;
        State x=prev;bool ok_=true;
        for(int d=0;d<h[i][j];d++){
            x[d]&=allowed_[c[i][t+d]];
            if(!x[d]){ok_=false;break;}
        }
        if(ok_){
            pos[i]=t;
            if(!backwards(a+1,j,x))return false;
        }
    }
    return true;
}
#ifndef POSITIVE
int main(){
    int m;cin>>m;
    for(int k=0;k<m;k++){
        int y;cin>>y;
        palette[0].push_back(y);
        for(int x=0;x<83;x++)origins[0][x]|=M(1)<<((x-y+83)%83);
    }
    for(int j:{0,1,2,5,6,7,8})cap_[j]=j==2?3:j==8?2:1;
    int raw[9][135],known[9][10];
    State all;all.fill((M(1)<<83)-1);
    auto sweep=Clock::now();
    for(int plant=1;plant>=0;plant--){
        for(int i=0;i<9;i++){
            cin>>n[i];for(int t=0;t<n[i];t++)cin>>raw[i][t];
            for(int j=0;j<10;j++)h[i][j]=int((n[i]-j+9)/10);
            if(plant)for(int j=0;j<10;j++)cin>>known[i][j];
        }
        for(int a=1;a<83;a++){
            if(plant&&a!=67)continue;
            int inverse=1;while(a*inverse%83!=1)inverse++;
            M base=0;for(int y:palette[0])base|=M(1)<<(inverse*y%83);
            for(int x=0;x<83;x++)allowed_[x]=rotateMask(base,(83-x)%83);
            int prior=-2;
            vector<vector<T>> saved(10);
            vector<int> first;
            for(int alt=0;alt<2;alt++){
                if(chrono::duration<double>(Clock::now()-sweep).count()>900)return 0;
                begin_=Clock::now();
                rows.clear();bool complete=true;long long total=0;
                for(int i=0;i<9;i++)for(int t=0;t<n[i];t++)c[i][t]=raw[i][t]*(alt?1:a)%83;
                for(int j=0;j<10;j++){
                    int b=(j==3||j==4)?2:(j==9?8:j);
                    if(!plant&&b!=j)continue;
                    for(int i=0;i<9;i++){
                        set<int> offsets;
                        if(plant)offsets.insert(known[i][j]);
                        else if(!alt){
                            for(int s=0;s<1024;s++)if(!(s>>j&1)){
                                int t=0;
                                for(int l=0;l<10;l++)if(s>>l&1)t+=h[i][l];
                                offsets.insert(t);
                            }
                        }else{
                            int r=n[i]%10-(j<n[i]%10);
                            for(int x=0;x<=r;x++)for(int y=0;y<=9-r;y++)
                                offsets.insert(n[i]-h[i][j]-x*(n[i]/10+1)-y*(n[i]/10));
                        }
                        options[i].assign(offsets.begin(),offsets.end());
                    }
                    attempts=0;tuples.clear();
                    complete=alt?backwards(0,j,all):enumerate(0,j,all,0);
                    total+=attempts;
                    if(!complete)break;
                    sort(tuples.begin(),tuples.end());
                    if(!alt)saved[j]=tuples;
                    else if(prior>=0)assert(saved[j]==tuples);
                    for(auto& row:tuples)rows.push_back({row,b});
                }
                vector<int> active(rows.size());iota(active.begin(),active.end(),0);
                copy_n(cap_,10,left_);
                nodes=largest=0;
                int value=complete?(alt?frontier(active,0):exact(active,0)):-1;
                if(plant)assert(value==1);
                if(alt&&prior>=0&&value>=0)assert(value==prior);
                vector<int> holes;
                if(complete){
                    int seen[9][136]={};
                    for(auto& r:rows)for(int i=0;i<9;i++){
                        int t=r.start[i];
                        if(!alt){seen[i][t]++;seen[i][t+h[i][r.j]]--;}
                        else for(int d=0;d<h[i][r.j];d++)seen[i][t+d]++;
                    }
                    for(int i=0;i<9;i++)for(int t=0;t<n[i];t++){
                        if(!alt&&t)seen[i][t]+=seen[i][t-1];
                        if(!seen[i][t])holes.push_back(i*1000+t);
                    }
                    if(!alt)first=holes;else if(prior>=0)assert(first==holes);
                }
                cout<<plant<<" "<<a<<" "<<alt<<" "<<total<<" "<<rows.size()<<" "<<value<<" "<<nodes<<" "<<largest<<" "<<holes.size();
                if(!plant&&a==1)for(int x:holes)cout<<" "<<x;
                cout<<endl;
                prior=value;
            }
        }
    }
}
#endif
