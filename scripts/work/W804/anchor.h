// Methods of Search. Sample a single root-to-leaf path, accumulating
// its log branching product. Only an ordering heuristic: discard all
// sample states, start over and emit a full tree with the chosen anchor.
bool trial=false;
double work=0;
uint32_t random_state=804;
uint32_t draw(){
    random_state^=random_state<<13;
    random_state^=random_state>>17;
    random_state^=random_state<<5;
    return random_state;
}
void select_anchor(){
    if(roots.size()!=1 || budget.end-now()<0.05)return;
    const int first=roots.front();
    vector<int> candidates;
    for(int i=0;i<n;i++)if(!next[i].empty() && next[i][0].to>i)candidates.push_back(i);
    if(candidates.size()<=1)return;
    // In a bipartite graph, restrict to actual left-hand vertices.
    // The test here is applied only to a single connected component.
    trial=true;
    double start=now(),until=start+min(0.65,(budget.end-start)*0.20);
    int choice=first;
    for(int paths:{4,16,64,256}){
        vector<pair<double,int>> scores;
        for(int i:candidates){
            double sum=0;
            roots.front()=i;
            for(int j=0;j<paths;j++){
                Domains tmp;tmp.fill(full);work=0;
                visit(tmp);
                sum+=work;
                proof.clear();
                if(now()>until)break;
            }
            if(now()>until)break;
            scores.push_back({sum,i});
        }
        if(scores.size()!=candidates.size())break;
        sort(scores.begin(),scores.end());
        choice=scores[0].second;
        if(scores.size()<=2)break;
        candidates.clear();
        for(size_t j=0;j<(scores.size()+3)/4;j++)candidates.push_back(scores[j].second);
    }
    trial=false;
    budget.nodes=0;
    proof.clear();
    roots.front()=choice;
}
