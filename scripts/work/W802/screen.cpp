#include "core.hpp"
struct Null {
    int ge=0,ties=0,bad[K]{},adj[K]{},valid=0;
    vector<Rate> maxima;
    void add(const Scores &obs,const Scores &draw){
        auto v=*max_element(draw.begin(),draw.end());
        auto ref=*max_element(obs.begin(),obs.end());
        ge+=!(v<ref);
        ties+=(ref==v);
        valid+=v.a>=0;
        for(int i=0;i<K;i++){
            bad[i]+=draw[i].a<0;
            adj[i]+=!(v<obs[i]);
        }
        maxima.push_back(v);
    }
    void emit(){
        sort(maxima.begin(),maxima.end());
        cout<<"{\"ge\":"<<ge<<",\"ties\":"<<ties<<",\"valid\":"<<valid<<",\"illegal\":[";
        for(int i=0;i<K;i++) cout<<(i?",":"")<<bad[i];
        cout<<"],\"adjusted\":[";
        for(int i=0;i<K;i++) cout<<(i?",":"")<<adj[i];
        cout<<"],\"quantiles\":[";
        for(int q:{0,50,90,95,99,100}){
            Rate v=maxima[q*(maxima.size()-1)/100];
            cout<<(q?",":"")<<"["<<v.a<<","<<v.b<<"]";
        }
        cout<<"]}";
    }
};
int main(){
    Menu main,other;
    make_menu(main,START);
    for(auto &path:main){
        Steps ref;
        get(ref);
        assert(path.step==ref);
    }
    uint32_t m=0;
    while(fread(&m,sizeof(m),1,stdin)==1){
        assert(m>0 && m<=100000);
        Rows rows;
        Decks B;
        get(rows);get(B);
        Scanner sc(rows);
        Scores obs=sc.score(B,main);
        Null H,S;
        for(unsigned i=0;i<m;i++){
            Perm pi;get(pi);
            Perm test=pi;
            sort(test.begin(),test.begin()+74);
            assert(test==id());
            Decks decks=B;
            for(int j=0;j<2;j++) for(int k=0;k<74;k++) decks[j][k]=B[j][pi[k]];
            H.add(obs,sc.score(decks,main));
        }
        for(unsigned i=0;i<m;i++){
            uint32_t root;get(root);
            assert(root>=1 && root<P);
            make_menu(other,root);
            S.add(obs,sc.score(B,other));
        }
        cout<<"{\"nodes\":["<<sc.pref[0].n<<","<<sc.pref[1].n<<"],\"H\":";
        H.emit();cout<<",\"S\":";S.emit();cout<<",\"cells\":[";
        for(int i=0;i<K;i++) cout<<(i?",":"")<<"["<<obs[i].a<<","<<obs[i].b<<"]";
        cout<<"]}"<<endl;
    }
}
