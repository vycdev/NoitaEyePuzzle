#include "linebanks.hpp"
// Exhaustively list two-block orders. Compute flags and all observable
// equalities directly, independently of the placement construction.
bool literal(const vector<string> &v,int split,const V &y,int s,int d){
    int n=v.size();
    V a(n);iota(a.begin(),a.end(),0);
    do{
        do{
            for(int phases=0;phases<(1<<n);phases++){
                int bank[40],letter[40],parity[40],pos=-s;
                bool ok=true;
                for(int w:a){
                    auto &word=v[w];int f=(phases>>w)&1;
                    for(int i=0;i<int(word.size());i++,pos++){
                        if(i)f=word[i]==word[i-1]?1-f:0;
                        if(pos<0 || pos>=int(y.size()))continue;
                        bank[pos]=d?word.back():word.front();
                        letter[pos]=word[i];parity[pos]=f;
                        for(int j=0;j<pos;j++)if(bank[j]==bank[pos] &&
                            ((letter[j]==letter[pos] && parity[j]==f)!=(y[j]==y[pos]))){ok=false;break;}
                        if(!ok)break;
                    }
                    if(!ok)break;
                }
                if(ok)return true;
            }
        }while(next_permutation(a.begin()+split,a.end()));
    }while(next_permutation(a.begin(),a.begin()+split));
    return false;
}
int main(){
    auto start=Clock::now();
    mt19937 gen(639110);int hits=0,passes=0,forced=0;
    for(int r=0;r<400;r++){
        int split=2+gen()%2,n=split+2+gen()%2;
        vector<string> v(n);
        V full;
        for(int i=0;i<n;i++){
            string &w=v[i];w.resize(2+gen()%5);
            for(char &x:w)x=65+gen()%4;
            int edge=((r/2)%2?w.back():w.front())-65,f=gen()%2;
            for(int j=0;j<int(w.size());j++){
                if(j)f=w[j]==w[j-1]?1-f:0;
                full.push_back(13*edge+2*(w[j]-65)+f);
            }
        }
        int s=gen()%4;
        V y(full.begin()+s,full.end()-gen()%4);
        if(r%2)for(int &x:y)x=gen()%7;
        shuffle(v.begin(),v.begin()+split,gen);shuffle(v.begin()+split,v.end(),gen);
        vector<Word> words;
        for(auto &w:v)words.emplace_back(w,y);
        Line a(0,split,words.data()),b(a.end,n-split,words.data()+split);
        vector<Var> vars;
        bool local=a.domains(s,y,vars) && b.domains(s,y,vars);
        for(int d:{0,1}){
            Solver c(y,vars,d);c.nodes=16;
            bool ok=local && c.solve();
            forced+=c.nodes>16;
            assert(ok==literal(v,split,y,s,d));
            if(r%2==0 && (r/2)%2==d){assert(ok);passes++;}
            hits+=ok;
        }
    }
    cout<<"800 comparisons, "<<forced<<" entered projection, "<<hits<<" compatible, "
        <<passes<<" known injections, "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds\n";
}
