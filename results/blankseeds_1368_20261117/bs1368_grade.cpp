// Independent exhaustive witness replay for locally generated practice messages.
// Answers are evaluator-only inputs; the refill never opens them.
#define BS1368_GRADE
#include "bs1368_refill.cpp"
#include <map>
int main(int argc,char**argv){
 if(argc<5)return 2;
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 try{
 Solver s;s.start=chrono::steady_clock::now();s.out=argv[3];s.read(argv[1]);
 ifstream ans(argv[2]);int total=0;for(auto& row:ct)total+=row.size();
 vector<int> truth(total,-1);for(int&x:truth)if(!(ans>>x))return 3;
 int unknown=0;for(auto& row:crib)for(int x:row)unknown+=x<0;
 set<string> texts,neighborhoods;map<int,int> hist;uint64_t visits=0;
 int accepted=0,best=-1,accepted_correct=-1;bool true_seen=false;double minmean=1e300,maxmean=-1e300;
 ofstream rows(string(argv[3])+".csv");rows.precision(17);rows<<"file,rank,seconds,correct,total,suffix_mean,accepted,neighborhood\n";
 map<string,int> groupids;
 for(int fi=4;fi<argc;++fi){ifstream f(argv[fi],ios::binary);if(!f)return 4;uint64_t rank=0;
  while(true){double when;uint64_t keyvisit;f.read((char*)&when,8);if(f.eof())break;if(!f)return 5;f.read((char*)&keyvisit,8);
   Key k;k.q.resize(n);k.t.assign(a,vector<int>(n));for(int&x:k.q)f.read((char*)&x,4);for(auto&row:k.t)for(int&x:row)f.read((char*)&x,4);
   vector<vector<int>> text(ct.size());string code,wrong((total+7)/8,0);int offset=0,correct=0;double suffix=0;
   for(size_t b=0;b<ct.size();++b){auto&row=text[b];row.resize(ct[b].size());for(int&x:row)f.read((char*)&x,4);}
   if(!f)return 6;++rank;++visits;
   vector<int> identity(n);iota(identity.begin(),identity.end(),0);auto q=k.q;sort(q.begin(),q.end());if(q!=identity)return 7;
   for(int x=0;x<a;++x){auto row=k.t[x];sort(row.begin(),row.end());if(row!=identity)return 8;int support=0;for(int r=0;r<n;++r)support+=k.t[x][r]!=r;
    if((x==0&&support)||!(support==0||support==3||support==4))return 9;
    if(support==4)for(int r=0;r<n;++r)if(k.t[x][k.t[x][r]]!=r)return 10;
    for(int r:rs)if((k.t[x][r]+1)%n==rs[x])return 11;
   }
   for(size_t b=0;b<text.size();++b){vector<int> deck=k.q,next(n),body;
    for(size_t t=0;t<text[b].size();++t){int x=text[b][t];if(x<0||x>=a)return 12;
     if(deck[rs[x]]!=ct[b][t]||(crib[b][t]>=0&&crib[b][t]!=x))return 13;
     if(crib[b][t]<0)suffix+=letterlp(body,x);body.push_back(x);code.push_back(char(x));
     if(x==truth[offset])++correct;else wrong[offset/8]|=char(1<<(offset%8));++offset;
     for(int r=0;r<n;++r)next[r]=deck[(k.t[x][r]+1)%n];deck.swap(next);
    }
   }
   if(!texts.insert(code).second)continue;
   neighborhoods.insert(wrong);if(!groupids.count(wrong))groupids[wrong]=groupids.size()+1;
   double mean=suffix/max(1,unknown);bool accept=mean>=-2.46;
   ++hist[correct];best=max(best,correct);true_seen|=correct==total;minmean=min(minmean,mean);maxmean=max(maxmean,mean);
   if(accept){++accepted;accepted_correct=correct;}
   rows<<fi-4<<','<<rank<<','<<when<<','<<correct<<','<<total<<','<<mean<<','<<accept<<','<<groupids[wrong]<<'\n';
  }
 }
 ofstream o(argv[3]);o.precision(17);o<<"{\"status\":\"PASS\",\"all_witnesses_exact_reencrypt\":true,\"record_visits\":"<<visits<<",\"distinct_texts\":"<<texts.size()<<",\"distinct_neighborhoods\":"<<neighborhoods.size()<<",\"best_correct\":"<<best<<",\"total\":"<<total<<",\"true_text_seen\":"<<(true_seen?"true":"false")<<",\"accepted_texts\":"<<accepted<<",\"decoder_outcome\":\""<<(accepted==1?"accepted":accepted>1?"abstain":"none")<<"\",\"decoder_correct\":"<<(accepted==1?accepted_correct:-1)<<",\"suffix_mean_min\":"<<(texts.empty()?0:minmean)<<",\"suffix_mean_max\":"<<(texts.empty()?0:maxmean)<<",\"accuracy_histogram\":{";
 bool first=true;for(auto [c,v]:hist){if(!first)o<<',';first=false;o<<'\"'<<c<<"\":"<<v;}o<<"}}\n";
 }catch(exception&e){cerr<<e.what()<<'\n';return 20;}return 0;
}
