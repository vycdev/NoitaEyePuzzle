"""Copy1079 exact graph machinery, add one paid-free memory predicate."""
from st1081_common import *
def main():
 clock('stage3_build_before');s=(ROOT/'scripts/st1081_fixed.cpp').read_text()
 s=s.replace('int N,A;vector<vector<int>>T,decoder;', 'int N,A;int activeQ=0;vector<vector<int>>T,decoder,D1;')
 marker='int B;cin>>B;'
 s=s.replace(marker,'D1.assign(N,vector<int>(N,-1));for(int x=0;x<N;x++)for(int a=0;a<A;a++){int y;cin>>y;D1[x][y]=a;}\n '+marker)
 s=s.replace('resetTrials++;vector<vector<int>>pt;', 'if((q==0)!=bool(activeQ))return;resetTrials++;vector<vector<int>>pt;')
 s=s.replace('for(auto&r:ct){int s=q;vector<int>row;for(int y:r){int a=decoder[s][pos[y]];if(a<0)return;row.push_back(a);flat.push_back(a);s=pos[y];}', 'for(auto&r:ct){int s=q,prev=q;vector<int>row;for(int y:r){int a=(prev==0?D1:decoder)[s][pos[y]];if(a<0)return;row.push_back(a);flat.push_back(a);prev=s;s=pos[y];}')
 marker='vector<vector<int>>edge(M,vector<int>(M));for(auto&r:ct)for(int t=1;t<(int)r.size();t++)edge[idx[r[t-1]]][idx[r[t]]]=1;'
 repl='vector<int>zeroChoices=labels;if(M<N)zeroChoices.push_back(-1);for(int zero:zeroChoices)for(activeQ=0;activeQ<2&&!expired();activeQ++){\n  vector<vector<int>>edge(M,vector<int>(M));for(auto&r:ct)for(int t=1;t<(int)r.size();t++){int flag=t==1?activeQ:int(r[t-2]==zero);edge[idx[r[t-1]]][idx[r[t]]]|=1<<flag;}'
 assert marker in s;s=s.replace(marker,repl)
 old='(!edge[i][j]||decoder[x][y]>=0)&&(!edge[j][i]||decoder[y][x]>=0)'
 new='(!(edge[i][j]&1)||decoder[x][y]>=0)&&(!(edge[i][j]&2)||D1[x][y]>=0)&&(!(edge[j][i]&1)||decoder[y][x]>=0)&&(!(edge[j][i]&2)||D1[y][x]>=0)'
 assert old in s;s=s.replace(old,new)
 a=s.index('for(int i=0;i<M;i++){if(edge[i][i])possible=false;int out=0');b=s.index('auto pop=',a)
 s=s[:a]+'for(int i=0;i<M;i++){if(edge[i][i])possible=false;if(labels[i]==zero)initial[i]=1;else initial[i]&=~Bits(1);}\n  '+s[b:]
 s=s.replace('if(possible)dfs(initial,0);','if(possible)dfs(initial,0);\n  }')
 p=ROOT/'scripts/st1081_memory.cpp';p.write_text(s);subprocess.run(['clang++','-O3','-std=c++17',str(p),'-o',str(G/'memory_native')],check=True);wrapper=(ROOT/'scripts/st1081_worker.py').read_text().replace("root=Path(__file__).resolve().parents[1]/'generated/st1081'","root=Path(__file__).resolve().parent").replace("root/'fixed_native'","root/'memory_native'");(G/'memory').write_text(wrapper);(G/'memory').chmod(0o755);clock('stage3_build_complete')
if __name__=='__main__':main()
