#include <algorithm>
#include <vector>
extern "C" int codec720(int n,int A,int d,int kind,int guard,int spare,const int* deck,const int* read,const int* shuffle,const int* actions,const int* seq,int size,int decode,int* output,int* g,int* selected) {
 std::vector<int> pos(n),si(n),inv(A*n),q(d,-1),history; for(int i=0;i<n;i++){pos[deck[i]]=i;si[shuffle[i]]=i;}
 for(int a=0;a<A;a++)for(int i=0;i<n;i++)inv[a*n+actions[a*n+i]]=i;
 int last=-1;*g=0;*selected=0;
 for(int z=0;z<size;z++){
  int shift=0;if(kind==1){for(int x:history)shift+=x;}else if(kind!=0){for(int x:q)if(x>=0)shift+=x+1;}
  std::vector<int> mapping(A);
  for(int a=0;a<A;a++){int site;if(kind==2)site=2*((a+shift)%(n/2));else{int v=kind==1?shift-a:a+shift;v%=A;if(v<0)v+=A;site=read[v];}
   if(guard&&last>=0&&pos[last]==site){site=spare;(*g)++;}mapping[a]=site;}
  int a=-1,c=-1;
  if(decode){c=seq[z];if(c<0||c>=n)return 1;for(int j=0;j<A;j++)if(mapping[j]==pos[c]){a=j;break;}if(a<0)return 2;output[z]=a;}
  else{a=seq[z];if(a<0||a>=A)return 3;for(int j=0;j<n;j++)if(pos[j]==mapping[a]){c=j;break;}if(c<0)return 4;output[z]=c;}
  if(guard&&mapping[a]==spare)(*selected)++;
  int old=a;if(d){old=q[0];for(int j=1;j<d;j++)q[j-1]=q[j];q[d-1]=a;}
  for(int j=0;j<n;j++)pos[j]=old<0?si[pos[j]]:inv[old*n+pos[j]];
  if(kind==1){history.push_back(a);if(history.size()>3)history.erase(history.begin());}last=c;
 }
 return 0;
}
