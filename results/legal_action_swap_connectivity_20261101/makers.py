"""Separately authored A and B kernels; same author, recipe and output schema.

A uses site->label arrays, direct image tests and adjacency BFS.
B uses token->position matchings, distinguished preimages and union/find.
Neither reads another route's files. No C import.
"""
import itertools


class A:
    @staticmethod
    def layout(n, a, name):
        r = [0,2] if a == 2 and n >= 3 else list(range(a))
        if n == 83:
            r = [2*k for k in range(a)]
        return [(x+name)%n for x in r]

    @staticmethod
    def named(u, name):
        n = len(u)
        return [(u[(q-name)%n]+name)%n for q in range(n)]

    @staticmethod
    def path(u, v, r, distinguished):
        x, target = list(u), list(v)
        states, swaps = [list(x)], []
        p, q = x.index(distinguished), target.index(distinguished)
        if p != q:
            x[p], x[q] = x[q], x[p]
            swaps.append([min(p,q),max(p,q)])
            states.append(list(x))
        for i in range(len(x)):
            if i != q and x[i] != target[i]:
                j = x.index(target[i])
                x[i],x[j] = x[j],x[i]
                swaps.append([min(i,j),max(i,j)])
                states.append(list(x))
        return states, swaps

    def graphs(self, recipe):
        vertices, groups = [], []
        for n, a in recipe['tiny']:
            for name in recipe['names']:
                r = self.layout(n,a,name)
                all_u = list(itertools.permutations(range(n)))
                adjacency = {}
                for t in all_u:
                    u = list(t)
                    legal = r[0] not in [u[x] for x in r]
                    candidates = []
                    if legal:
                        adjacency[t] = []
                    for i in range(n):
                        for j in range(i+1,n):
                            v = list(u)
                            v[i],v[j] = v[j],v[i]
                            ok = legal and r[0] not in [v[x] for x in r]
                            candidates.append([i,j,ok])
                            if ok:
                                adjacency[t].append(tuple(v))
                    vertices.append({'id':[n,a,r,0,r[0],u,name],
                                     'legal':legal,'candidates':candidates})
                seen, components = set(), []
                for t in sorted(adjacency):
                    if t in seen:
                        continue
                    todo, part = [t], []
                    seen.add(t)
                    for x in todo:
                        part.append(list(x))
                        for y in adjacency[x]:
                            if y not in seen:
                                seen.add(y)
                                todo.append(y)
                    components.append(sorted(part))
                groups.append({'id':[n,a,r,0,r[0],name],
                    'legal':len(adjacency),'rejected':len(all_u)-len(adjacency),
                    'edges':sum(map(len,adjacency.values()))//2,
                    'components':components})
        return {'vertices':vertices,'groups':groups}

    def paths(self, recipe, graph):
        paths = []
        for row in graph['vertices']:
            if not row['legal']:
                continue
            n,a,r,source,dist,u,name = row['id']
            target = list(range(n))
            q = next(i for i in range(n) if i not in r)
            target[dist],target[q] = target[q],target[dist]
            states, swaps = self.path(u,target,r,dist)
            paths.append({'id':row['id'],'target':target,
                          'states':states,'swaps':swaps})
        if recipe['native']:
            for a in (27,30):
                for name in recipe['names']:
                    r = self.layout(83,a,name)
                    u = self.named([(q+1)%83 for q in range(83)],name)
                    v = self.named([(q+3)%83 for q in range(83)],name)
                    states,swaps = self.path(u,v,r,r[0])
                    paths.append({'id':[83,a,r,0,r[0],u,name],
                                  'target':v,'states':states,'swaps':swaps})
        return paths

    def configurations(self, graph, paths):
        ids = [x['id'] for x in graph['vertices'] if x['legal']]
        for path in paths:
            if path['id'][0] == 83:
                ids.append(path['id'])
                key = list(path['id'])
                key[5] = path['target']
                ids.append(key)
        return ids

    def physical(self, recipe, graph, paths, mutant):
        rows = []
        for key in self.configurations(graph,paths):
            n,a,r,source,dist,u,name = key
            cycle = self.named([(q+1)%n for q in range(n)],name)
            actions = [u]+[cycle for _ in range(a-1)]
            legal = [r[b] not in [actions[b][z] for z in r] for b in range(a)]
            initial = self.named([n-1-q for q in range(n)],name)
            if mutant == 'RESET':
                initial = [(x+1)%n for x in initial]
            for word in recipe['words']:
                if any(b>=a for b in word):
                    continue
                deck = list(initial)
                copied = [(y+1)%n for y in initial]
                reset = list(initial)
                events = []
                for b in word:
                    action = list(range(n)) if mutant == 'M1' and b == 0 else actions[b]
                    if mutant == 'M2':
                        deck = [deck[action[q]] for q in range(n)]
                        copied = [copied[action[q]] for q in range(n)]
                        reset = [reset[action[q]] for q in range(n)]
                    bank = [deck[x] for x in r]
                    y,cy,ry = deck[r[b]],copied[r[b]],reset[r[b]]
                    if mutant != 'M2':
                        deck = [deck[action[q]] for q in range(n)]
                        copied = [copied[action[q]] for q in range(n)]
                        reset = [reset[action[q]] for q in range(n)]
                    events.append({'a':b,'r':r[b],'y':y,'bank':bank,
                        'state':list(deck),'copy_y':cy,'reset_y':ry})
                rows.append({'id':key,'word':list(word),'reset':initial,
                    'legal_actions':legal,'events':events})
        return rows

    def inverse(self, physical):
        rows = []
        for row in physical:
            n,a,r,source,dist,u,name = row['id']
            cycle = self.named([(q+1)%n for q in range(n)],name)
            actions = [u]+[cycle for _ in range(a-1)]
            deck = self.named([n-1-q for q in range(n)],name)
            events = []
            for event in row['events']:
                hits = [b for b in range(a) if deck[r[b]] == event['y']]
                recovered = hits[0] if len(hits) == 1 else None
                if recovered is not None:
                    deck = [deck[actions[recovered][q]] for q in range(n)]
                events.append([recovered,list(deck)])
            rows.append(events)
        return rows

    def replay(self, physical, inverse):
        rows = []
        for row, decoded in zip(physical,inverse):
            n,a,r,source,dist,u,name = row['id']
            cycle = self.named([(q+1)%n for q in range(n)],name)
            actions = [u]+[cycle for _ in range(a-1)]
            deck = self.named([n-1-q for q in range(n)],name)
            events = []
            for b,_ in decoded:
                y = None
                if b is not None:
                    y = deck[r[b]]
                    deck = [deck[actions[b][q]] for q in range(n)]
                events.append([y,list(deck)])
            rows.append(events)
        return rows

    def observer(self, physical, inverse, replay):
        rows = []
        for row, inv, rep in zip(physical,inverse,replay):
            n,a,r,source,dist,u,name = row['id']
            cycle = self.named([(q+1)%n for q in range(n)],name)
            actions = [u]+[cycle for _ in range(a-1)]
            expected = self.named([n-1-q for q in range(n)],name)
            physics = row['reset'] == expected and all(row['legal_actions'])
            bank_ok = copy_ok = reset_ok = True
            for b,e in zip(row['word'],row['events']):
                bank = [expected[x] for x in r]
                y = expected[r[b]]
                expected = [expected[actions[b][q]] for q in range(n)]
                physics &= (e['a']==b and e['r']==r[b] and e['y']==y and
                            e['bank']==bank and e['state']==expected)
                bank_ok &= len(set(e['bank']))==a
                copy_ok &= e['copy_y']==(e['y']+1)%n
                reset_ok &= e['reset_y']==e['y']
            ys = [e['y'] for e in row['events']]
            inverse_ok = [x[0] for x in inv] == row['word']
            replay_ok = ([x[0] for x in rep] == ys and
                         [x[1] for x in rep] == [e['state'] for e in row['events']])
            no_double = all(x!=y for x,y in zip(ys,ys[1:]))
            rows.append([bool(physics),inverse_ok,replay_ok,bank_ok,
                         no_double,copy_ok,reset_ok])
        return rows


    def naming(self, physical):
        base = {}
        result = []
        for row in physical:
            n,a,r,source,dist,u,name = row['id']
            if name == 0:
                base[(n,a,tuple(u),tuple(row['word']))] = row
        for row in physical:
            n,a,r,source,dist,u,name = row['id']
            if name != 1:
                continue
            old = base[(n,a,tuple(self.named(u,-1)),tuple(row['word']))]
            expected = {'id':[n,a,[(x+1)%n for x in old['id'][2]],0,
                              (old['id'][4]+1)%n,self.named(old['id'][5],1),1],
                        'word':old['word'],'reset':self.named(old['reset'],1),
                        'legal_actions':old['legal_actions'],'events':[]}
            for e in old['events']:
                expected['events'].append({'a':e['a'],'r':(e['r']+1)%n,
                    'y':(e['y']+1)%n,'bank':[(x+1)%n for x in e['bank']],
                    'state':self.named(e['state'],1),'copy_y':(e['copy_y']+1)%n,
                    'reset_y':(e['reset_y']+1)%n})
            result.append(row==expected)
        return result


class B:
    """Matching representation. No calls to A, including for naming or observer."""
    @staticmethod
    def sites(n,a,name):
        base = list(range(a))
        if n>=3 and a==2:
            base = [0,2]
        if n==83:
            base = list(range(0,2*a,2))
        return [divmod(z+name,n)[1] for z in base]

    @staticmethod
    def rename(values,name):
        result = [None]*len(values)
        for oldsite,oldimage in enumerate(values):
            result[(oldsite+name)%len(values)] = (oldimage+name)%len(values)
        return result

    @staticmethod
    def permutations(n):
        values = [()]
        for token in range(n):
            values = [p[:i]+(token,)+p[i:] for p in values for i in range(len(p)+1)]
        return sorted(values)

    def graphs(self, recipe):
        records, groups = [], []
        for n,a in recipe['tiny']:
            tuples = self.permutations(n)
            for name in recipe['names']:
                readers = self.sites(n,a,name)
                legal_tuples = [p for p in tuples if p.index(readers[0]) not in readers]
                lookup = {p:i for i,p in enumerate(legal_tuples)}
                parent = list(range(len(legal_tuples)))
                weight = [1]*len(parent)
                def find(p):
                    while parent[p]!=p:
                        parent[p]=parent[parent[p]]
                        p=parent[p]
                    return p
                directed = 0
                for p in tuples:
                    positions = {token:column for column,token in enumerate(p)}
                    special = positions[readers[0]]
                    lawful = special not in readers
                    candidates = []
                    for i in range(n):
                        for j in range(i+1,n):
                            altered = positions.copy()
                            altered[p[i]],altered[p[j]] = j,i
                            target = [0]*n
                            for token,column in altered.items():
                                target[column]=token
                            permitted = lawful and altered[readers[0]] not in readers
                            candidates.append([i,j,permitted])
                            if permitted:
                                directed += 1
                                x,y = find(lookup[p]),find(lookup[tuple(target)])
                                if x!=y:
                                    if weight[x]<weight[y]:
                                        x,y=y,x
                                    parent[y]=x
                                    weight[x]+=weight[y]
                    records.append({'id':[n,a,readers,0,readers[0],list(p),name],
                                    'legal':lawful,'candidates':candidates})
                parts = {}
                for p in legal_tuples:
                    parts.setdefault(find(lookup[p]),[]).append(list(p))
                groups.append({'id':[n,a,readers,0,readers[0],name],
                    'legal':len(parent),'rejected':len(tuples)-len(parent),
                    'edges':directed//2,'components':sorted(parts.values())})
        return {'vertices':records,'groups':groups}

    @staticmethod
    def matching_path(start,goal,special):
        positions = {x:i for i,x in enumerate(start)}
        target_positions = {x:i for i,x in enumerate(goal)}
        state = list(start)
        states,pairs = [list(state)],[]
        def exchange(i,j):
            left,right=state[i],state[j]
            positions[left],positions[right]=j,i
            state[i],state[j]=right,left
            pairs.append(sorted([i,j]))
            states.append(list(state))
        destination = target_positions[special]
        if positions[special]!=destination:
            exchange(positions[special],destination)
        for column,wanted in enumerate(goal):
            if column!=destination and positions[wanted]!=column:
                exchange(column,positions[wanted])
        return states,pairs

    def paths(self, recipe, graph):
        certificates = []
        for record in graph['vertices']:
            if record['legal']:
                n,a,readers,source,dist,u,name=record['id']
                goal=list(range(n))
                spare=min(set(range(n))-set(readers))
                goal[spare],goal[dist]=goal[dist],goal[spare]
                states,pairs=self.matching_path(u,goal,dist)
                certificates.append({'id':record['id'],'target':goal,
                                     'states':states,'swaps':pairs})
        if recipe['native']:
            for a in [27,30]:
                for name in recipe['names']:
                    readers=self.sites(83,a,name)
                    start=self.rename(list(range(1,83))+[0],name)
                    goal=self.rename(list(range(3,83))+[0,1,2],name)
                    states,pairs=self.matching_path(start,goal,readers[0])
                    certificates.append({'id':[83,a,readers,0,readers[0],start,name],
                        'target':goal,'states':states,'swaps':pairs})
        return certificates

    @staticmethod
    def to_positions(deck):
        return [deck.index(label) for label in range(len(deck))]

    @staticmethod
    def to_deck(positions):
        result = [None]*len(positions)
        for label,site in enumerate(positions):
            result[site]=label
        return result

    @staticmethod
    def advance(positions,action):
        # The right action on decks is the INVERSE action on token positions.
        back = {site:column for column,site in enumerate(action)}
        return [back[column] for column in positions]

    def physical(self, recipe, graph, paths, mutant):
        configurations=[x['id'] for x in graph['vertices'] if x['legal']]
        for cert in paths:
            if cert['id'][0]==83:
                configurations.extend([cert['id'],cert['id'][:5]+[cert['target'],cert['id'][6]]])
        result=[]
        for key in configurations:
            n,a,readers,source,dist,first,name=key
            turn=self.rename(list(range(1,n))+[0],name)
            menu=[first]+[turn]*(a-1)
            laws=[menu[b].index(readers[b]) not in readers for b in range(a)]
            seed=self.rename(list(reversed(range(n))),name)
            for word in recipe['words']:
                if not all(b<a for b in word):
                    continue
                location=self.to_positions(seed)
                copied=self.to_positions([(z+1)%n for z in seed])
                repeated=self.to_positions(seed)
                records=[]
                for letter in word:
                    operation = list(range(n)) if mutant=='M1' and letter==0 else menu[letter]
                    if mutant=='M2':
                        location=self.advance(location,operation)
                        copied=self.advance(copied,operation)
                        repeated=self.advance(repeated,operation)
                    alphabet=[location.index(site) for site in readers]
                    out=location.index(readers[letter])
                    copyout=copied.index(readers[letter])
                    resetout=repeated.index(readers[letter])
                    if mutant!='M2':
                        location=self.advance(location,operation)
                        copied=self.advance(copied,operation)
                        repeated=self.advance(repeated,operation)
                    records.append({'a':letter,'r':readers[letter],'y':out,
                        'bank':alphabet,'state':self.to_deck(location),
                        'copy_y':copyout,'reset_y':resetout})
                result.append({'id':key,'word':list(word),'reset':seed,
                               'legal_actions':laws,'events':records})
        return result

    def inverse(self, physical):
        decoded=[]
        for row in physical:
            n,a,readers,source,dist,first,name=row['id']
            turn=self.rename(list(range(1,n))+[0],name)
            menu=[first]+[turn]*(a-1)
            locations=self.to_positions(self.rename(list(reversed(range(n))),name))
            result=[]
            for event in row['events']:
                site=locations[event['y']]
                letter=readers.index(site) if site in readers else None
                if letter is not None:
                    locations=self.advance(locations,menu[letter])
                result.append([letter,self.to_deck(locations)])
            decoded.append(result)
        return decoded

    def replay(self, physical, inverse):
        replayed=[]
        for index,row in enumerate(physical):
            n,a,readers,source,dist,first,name=row['id']
            turn=self.rename(list(range(1,n))+[0],name)
            menu=[first]+[turn]*(a-1)
            locations=self.to_positions(self.rename(list(reversed(range(n))),name))
            result=[]
            for letter,_ in inverse[index]:
                out=None
                if letter is not None:
                    out=locations.index(readers[letter])
                    locations=self.advance(locations,menu[letter])
                result.append([out,self.to_deck(locations)])
            replayed.append(result)
        return replayed

    def observer(self, physical, inverse, replay):
        observed=[]
        for index,row in enumerate(physical):
            n,a,readers,source,dist,first,name=row['id']
            turn=self.rename(list(range(1,n))+[0],name)
            menu=[first]+[turn]*(a-1)
            seed=self.rename(list(reversed(range(n))),name)
            locations=self.to_positions(seed)
            lawful=row['reset']==seed and all(row['legal_actions'])
            injective=covariant=repeatable=True
            for offset,letter in enumerate(row['word']):
                e=row['events'][offset]
                wanted=[locations.index(site) for site in readers]
                emitted=locations.index(readers[letter])
                locations=self.advance(locations,menu[letter])
                lawful=lawful and (e['a'],e['r'],e['y'],e['bank'],e['state'])==(
                    letter,readers[letter],emitted,wanted,self.to_deck(locations))
                injective=injective and len(dict.fromkeys(e['bank']))==a
                covariant=covariant and e['copy_y']==(1+e['y'])%n
                repeatable=repeatable and e['reset_y']==e['y']
            output=[x['y'] for x in row['events']]
            source_ok=all(x[0]==b for x,b in zip(inverse[index],row['word']))
            replay_ok=all((p[0],p[1])==(e['y'],e['state'])
                          for p,e in zip(replay[index],row['events']))
            no_double=not any(output[k]==output[k-1] for k in range(1,len(output)))
            observed.append([lawful,source_ok,replay_ok,injective,no_double,covariant,repeatable])
        return observed

    def naming(self, physical):
        originals = {(p['id'][0],p['id'][1],tuple(p['id'][5]),tuple(p['word'])):p
                     for p in physical if p['id'][-1]==0}
        flags=[]
        for p in physical:
            if p['id'][-1]!=1:
                continue
            n,a,readers,s,dist,action,name=p['id']
            key=(n,a,tuple(self.rename(action,-1)),tuple(p['word']))
            q=originals[key]
            ok=(self.rename(p['reset'],-1)==q['reset'] and
                [(z-1)%n for z in readers]==q['id'][2] and
                p['legal_actions']==q['legal_actions'])
            for x,y in zip(p['events'],q['events']):
                ok=ok and x['a']==y['a'] and (x['r']-1)%n==y['r']
                for field in ['y','copy_y','reset_y']:
                    ok=ok and (x[field]-1)%n==y[field]
                ok=ok and [(v-1)%n for v in x['bank']]==y['bank']
                for field in ['state']:
                    ok=ok and self.rename(x[field],-1)==y[field]
            flags.append(ok)
        return flags
