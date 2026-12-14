#include "base.hpp"
#include <random>
struct Word {
    int length;
    V t[2],other[2];
    V cost;
    Word(const string &w,const V &y):length(w.size()){
        for(int p=0;p<2;p++){
            int flag=p;
            for(int j=0;j<length;j++){
                if(j)flag=(w[j]==w[j-1])?1-flag:0;
                t[p].push_back((w[j]-65)*2+flag);
                int k=j;
                while(k && w[k-1]==w[j])k--;
                other[p].push_back((w[j]-65)+32*((j-k+(k?0:p))%2));
            }
        }
        // Word begins at signed payload offset i. Empty fragments cost 0.
        for(int i=-length;i<=int(y.size());i++){
            int l=max(0,-i),r=min(length,int(y.size())-i);
            bool pass=false,replay=false;
            for(int p=0;p<2;p++){
                bool ok=true,ok2=true;
                for(int u=l;u<r;u++){
                    for(int v=l;v<u;v++)if((t[p][u]==t[p][v])!=(y[i+u]==y[i+v]))ok=false;
                    auto &s=other[p];
                    if(find(s.begin()+l,s.begin()+u,s[u])-(s.begin()+l)!=
                        find(y.begin()+(i+l),y.begin()+(i+u),y[i+u])-(y.begin()+(i+l)))ok2=false;
                }
                pass|=ok;replay|=ok2;
            }
            assert(pass==replay);
            cost.push_back(!pass);
        }
    }
    int at(int i)const{
        int q=i+length;
        return q<=0 || q>=int(cost.size())?0:cost[q];
    }
};
struct Block {
    const Word *w;
    int k,n,full;
    V width,dp,reverseDP;
    Block(const Word *start,int count):w(start),k(count){
        assert(k>0 && k<=14);
        full=(1<<k)-1;
        width.resize(full+1);dp.resize(full+1);reverseDP.resize(full+1);
        for(int j=1;j<=full;j++)width[j]=width[j&(j-1)]+w[__builtin_ctz(j)].length;
        n=width[full];
    }
    int optimum(int i,bool enumerate){
        int total=0;
        for(int mask=1;mask<=full;mask++){
            int best=k,alt=k;
            for(int m=mask;m;m&=m-1){
                int j=__builtin_ctz(m),rem=mask^(1<<j);
                // Place j last in a prefix or first in a suffix.
                best=min(best,dp[rem]+w[j].at(i+width[rem]));
                alt=min(alt,reverseDP[rem]+w[j].at(i+n-width[mask]));
            }
            dp[mask]=best;reverseDP[mask]=alt;
        }
        total=dp[full];assert(total==reverseDP[full]);
        if(enumerate){
            int best=k;int order[14];iota(order,order+k,0);
            do{
                int pos=i,loss=0;
                for(int j=0;j<k;j++){
                    auto &word=w[order[j]];loss+=word.at(pos);pos+=word.length;
                }
                best=min(best,loss);
            }while(next_permutation(order,order+k));
            assert(total==best);
        }
        return total;
    }
};
void tests(){
    mt19937 gen(63909);
    for(int rep=0;rep<300;rep++){
        vector<string> words(2+gen()%6);
        for(auto &w:words){
            w.resize(4+gen()%7);
            for(char &c:w)c=65+gen()%5;
        }
        V y;
        for(auto &w:words){
            int flag=gen()%2,shift=gen()%83;
            if(!y.empty() && (shift+2*(w[0]-65)+flag)%83==y.back())shift++;
            for(int j=0;j<int(w.size());j++){
                if(j)flag=w[j]==w[j-1]?1-flag:0;
                y.push_back((shift+2*(w[j]-65)+flag)%83);
            }
        }
        y.pop_back();y.erase(y.begin());
        shuffle(words.begin(),words.end(),gen);
        vector<Word> v;
        for(auto &w:words)v.emplace_back(w,y);
        Block b(v.data(),words.size());assert(b.optimum(-1,true)==0);
        V distinct(y.size());iota(distinct.begin(),distinct.end(),0);
        vector<Word> bad;
        for(size_t i=0;i<words.size();i++)bad.emplace_back("ABCDBA",distinct);
        Block z(bad.data(),words.size());
        assert(z.optimum(-1,true)>0);
    }
}
int main(){
    auto start=Clock::now();
    load();tests();auto &book=books[1];assert(book.lang=="FI");
    ifstream in("generated/work_W639/lines");
    vector<V> runs(50);
    for(int r=0;r<50;r++){
        int n;in>>n;runs[r].resize(n);
        for(int &k:runs[r])in>>k;
        assert(in && accumulate(runs[r].begin(),runs[r].end(),0)==int(book.runs[r].size()));
    }
    ofstream out("results/work/W639/reorder.tsv");
    out<<"blocks panel windows hits minimum ties runo start\n";
    for(int mode=0;mode<4;mode++){
        for(int i=0;i<9;i++){
            int best=150,ties=0,r0=-1,s0=-1,hits=0,cnt=0;
            auto &y=panel[i];int n=y.size();
            for(int r=0;r<50;r++){
                vector<Word> v;
                int len=0;
                for(auto &w:book.runs[r]){v.emplace_back(w,y);len+=w.size();}
                auto &lines=runs[r];int p=0,base=0;
                V loss(len-n+1);
                for(int l=0;l<int(lines.size());){
                    int k=lines[l++];
                    if(mode>=2 && (mode==2 || l>1) && l<int(lines.size()))k+=lines[l++];
                    Block b(v.data()+p,k);
                    for(int s=max(0,base-n+1);s<=min(len-n,base+b.n-1);s++){
                        if(!mode){
                            int j=base-s;
                            for(int a=p;a<p+k;a++){loss[s]+=v[a].at(j);j+=v[a].length;}
                        }else loss[s]+=b.optimum(base-s,mode==1);
                    }
                    p+=k;base+=b.n;
                }
                assert(base==len && p==int(v.size()));
                for(int j=0;j<int(loss.size());j++){
                    cnt++;hits+=!loss[j];
                    if(loss[j]<best){best=loss[j];ties=0;r0=r+1;s0=j;}
                    if(loss[j]==best)ties++;
                }
                if(chrono::duration<double>(Clock::now()-start).count()>=900){cerr<<"cap "<<mode<<" "<<i<<" "<<r<<endl;return 2;}
            }
            out<<mode<<" "<<names[i]<<" "<<cnt<<" "<<hits<<" "<<best<<" "<<ties<<" "<<r0<<" "<<s0<<endl;
            cerr<<mode<<" "<<names[i]<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds cumulative\n";
        }
    }
}
