// Word probabilities for the synthetic L1249 card puzzle.
struct WfModel {
 struct Node {
  array<int,26> child{};
  int terminal=-1;
  double mass=0;
 };
 vector<Node> trie{1};
 vector<string> words;
 vector<double> unigram;
 vector<map<int,int>> next;
 vector<int> totals;

 void load(const string& path){
  ifstream input(path);
  int size,pairs;
  if(!(input>>size>>pairs)||size<1||pairs<0)throw runtime_error("invalid word model header");
  long long total=0;
  for(int i=0;i<size;++i){
   string word;int count;
   if(!(input>>word>>count)||count<=0)throw runtime_error("invalid word unigram");
   int node=0;
   trie[node].mass+=count;
   for(char ch:word){
    if(ch<'a'||ch>'z')throw runtime_error("invalid lexicon character");
    int x=ch-'a';
    if(!trie[node].child[x]){
     trie[node].child[x]=int(trie.size());
     trie.emplace_back();
    }
    node=trie[node].child[x];
    trie[node].mass+=count;
   }
   if(trie[node].terminal>=0)throw runtime_error("duplicate lexicon entry");
   trie[node].terminal=i;
   words.push_back(word);unigram.push_back(count);total+=count;
  }
  for(auto& node:trie)node.mass/=total;
  for(double& p:unigram)p/=total;
  next.resize(size);totals.resize(size);
  for(int i=0;i<pairs;++i){
   int from,to,count;
   if(!(input>>from>>to>>count)||from<0||from>=size||to<0||to>=size||count<=0
      ||!next[from].emplace(to,count).second)throw runtime_error("invalid word bigram");
   totals[from]+=count;
  }
  string extra;
  if(input>>extra)throw runtime_error("trailing word model data");
 }
 int prefix(const string& stem) const {
  int node=0;
  for(char ch:stem){
   if(ch<'a'||ch>'z')return -1;
   node=trie[node].child[ch-'a'];
   if(!node)return -1;
  }
  return node;
 }
 int id(const string& word) const {
  int node=prefix(word);
  return node<0?-1:trie[node].terminal;
 }
 double denominator(int node,int prev,const string& stem) const {
  if(prev<0)return trie[node].mass;
  double mass=10*trie[node].mass;
  if(stem.empty())return mass+totals[prev];
  for(auto [word,count]:next[prev])
   if(words[word].compare(0,stem.size(),stem)==0)mass+=count;
  return mass;
 }
 double logword(int word,int prev,double mass) const {
  double weight=unigram[word];
  if(prev>=0){
   auto observed=next[prev].find(word);
   weight=10*weight+(observed==next[prev].end()?0:observed->second);
  }
  return log2(weight/mass)-1;
 }
};
