"""Build an independent physical-position consumer for all saved prefix witnesses."""
from gr1029_common import *
base=(ROOT/'scripts/m76_1025_oracle.cpp').read_text().split('int main(')[0]
main=r'''
int main(){double cc;int width,kind;if(!(cin>>n>>a>>m>>cc>>width>>depth>>kind))return 2;
 cipher.resize(m);known.resize(m);for(int j=0;j<m;j++){int ll,cl;cin>>ll>>cl;cipher[j].resize(ll);known[j].resize(cl);for(int&v:cipher[j])cin>>v;for(int&v:known[j])cin>>v;}
 for(int l=0;l<a;l++)readers.push_back(n==83&&a==27?3*l:n*l/a);
 for(int x=0;x<a;x++)for(int k=0;k<a;k++)destinations.push_back(build(x,k));
 vector<pair<int,vector<int>>>ev;for(int p=0;p<depth;p++){vector<vector<int>>groups;for(int j=0;j<m;j++){int g=-1;for(int i=0;i<int(groups.size());i++)if(equal(cipher[j].begin(),cipher[j].begin()+p+1,cipher[groups[i][0]].begin())){g=i;break;}if(g<0)groups.push_back({j});else groups[g].push_back(j);}for(auto v:groups)ev.push_back({p,v});}
 int queries;cin>>queries;long failures=0;for(int qi=0;qi<queries;qi++){string code;int word;cin>>code>>word;if(code=="-")code.clear();vector<vector<int>>crib(m);
 if(code.size()>ev.size()||word<0||word>=a*a)return 3;
 for(size_t z=0;z<code.size();z++)for(int j:ev[z].second)crib[j].push_back(code[z]-97);
 bool ok=legal(crib,word);if(!ok){failures++;cout<<"{\"type\":\"failure\",\"query\":"<<qi<<",\"word\":"<<word<<"}\n";}}
 cout<<"{\"queries\":"<<queries<<",\"failures\":"<<failures<<"}\n";return failures?1:0;}
'''
(G/'replay.cpp').write_text(base+main)
subprocess.run(['clang++','-std=c++17','-O3',str(G/'replay.cpp'),'-o',str(G/'replay')],check=True)
write(R/'REPLAY_BUILD1029.json',dict(source=pin(G/'replay.cpp'),binary=pin(G/'replay'),builder=pin(Path(__file__)),oracle=pin(ROOT/'scripts/m76_1025_oracle.cpp'),scope='Independent origin-to-site actions and complete fixed-point forced propagation for one reported legal keyword per saved prefix. No search/model includes. Tests prefix legality, not full puzzle-key completion.'))
