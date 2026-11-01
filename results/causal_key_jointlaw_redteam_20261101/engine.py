"""Step834: independent finite physical algorithms; no historical imports."""
import itertools
from collections import Counter

SOURCES = [''] + [''.join(x) for x in itertools.product('01', repeat=3)]
WIRES = [''.join(x) for x in itertools.product('012', repeat=3)]
WIDX = {w:i for i,w in enumerate(WIRES)}

def primary_body(model, key, source, fault=None):
    prev, history, wire, trace, decoded = 0, '', '', [], ''
    for t, char in enumerate(source):
        if model == 'P':
            address = (1 << len(history)) - 1 + (int(history, 2) if history else 0)
            if fault == 'wrong_prefix':
                address = int(history, 2) if history else 0
        else:
            address = 0 if t == 0 else 1 + 3*(t-1) + prev
            if fault == 'independent_reused' and t == 1:
                address = 2
            if fault == 'shared_split' and t == 2 and prev == 0 and history[0] == '1':
                address = 1
        allowed = [label for label in range(3) if label != prev]
        bit = (key >> address) & 1
        if bit:
            allowed.reverse()
        y = allowed[int(char)]
        decoded += str(allowed.index(y))
        trace.append([t, history, prev, address, bit, y])
        wire += str(y)
        history += char
        prev = y
    return wire, trace, decoded

def primary_rows(fault=None, only=None):
    rows = []
    for model in ('P','F'):
        if only and model != only:
            continue
        for key in range(128):
            for source in SOURCES:
                wire, trace, decoded = primary_body(model,key,source,fault)
                again, _, _ = primary_body(model,key,decoded,fault)
                assert again == wire
                rows.append(dict(m=model,k=key,s=source,w=wire,tr=trace,d=decoded))
    return rows

def secondary_rows():
    # Compile the complete source tree, rather than calling primary_body.
    result = []
    for family in ('P','F'):
        for number in range(128):
            leaves = {'': ('', [], '')}
            nodes = {}
            def grow(prefix, last, outputs, events):
                depth = len(prefix)
                if depth == 3:
                    leaves[prefix] = (outputs, events, prefix)
                    return
                if family == 'P':
                    slot = sum(2**j for j in range(depth))
                    offset = 0
                    for c in prefix:
                        offset = offset*2 + (c == '1')
                    slot += offset
                else:
                    slot = 0 if not prefix else 3*depth-2+last
                flip = (number // (2**slot)) % 2
                menu = tuple(x for x in (0,1,2) if x != last)
                nodes[prefix] = (menu,flip)
                for symbol in (0,1):
                    image = menu[symbol ^ flip]
                    grow(prefix+str(symbol), image, outputs+str(image),
                         events+[[depth,prefix,last,slot,flip,image]])
            grow('',0,'',[])
            for source in SOURCES:
                wire, events, decoded = leaves[source]
                # Independent inverse: bit XOR rank of image in natural menu.
                back = ''.join(str(tuple(x for x in (0,1,2) if x != e[2]).index(e[5]) ^ e[4])
                               for e in events)
                assert back == decoded
                replay = ''
                prefix = ''
                for char in back:
                    menu,flip = nodes[prefix]
                    replay += str(menu[int(char)^flip])
                    prefix += char
                assert replay == wire
                result.append(dict(m=family,k=number,s=source,w=wire,tr=events,d=back))
    return result

def histogram_laws(rows):
    lookup = {(r['m'],r['k'],r['s']):r['w'] for r in rows}
    laws = []
    for model in ('P','F'):
        for a in SOURCES[1:]:
            for b in SOURCES[1:]:
                counts = [0]*729
                for key in range(128):
                    counts[27*WIDX[lookup[model,key,a]] + WIDX[lookup[model,key,b]]] += 1
                laws.append(dict(m=model,a=a,b=b,n=counts))
    return laws

def independently_resampled_laws(rows):
    # Independent body-key draws: tensor the two PHYSICAL marginal response
    # histograms (all128 keys each), rather than retaining matching key IDs.
    # This is exactly the16384 ordered key pairs, grouped without new encodes.
    marginals={(m,s):Counter(r['w'] for r in rows if r['m']==m and r['s']==s)
               for m in ('P','F') for s in SOURCES[1:]}
    laws=[]
    for m in ('P','F'):
        for a in SOURCES[1:]:
            for b in SOURCES[1:]:
                counts=[]
                for x in WIRES:
                    for y in WIRES:
                        numerator=marginals[m,a][x]*marginals[m,b][y]
                        assert numerator%128==0
                        counts.append(numerator//128)
                laws.append(dict(m=m,a=a,b=b,n=counts))
    return laws

def tensor_laws(coupling='shared'):
    # Integrate unknown context coins only when first queried. No per-key
    # response tables are inputs, and the primary histogram routine is unused.
    laws = []
    for model in ('P','F'):
        for a in SOURCES[1:]:
            for b in SOURCES[1:]:
                masses = Counter()
                def walk(step, previous, outputs, assignments, numerator):
                    if step == 6:
                        masses[outputs[0],outputs[1]] += numerator
                        return
                    body = step % 2
                    time = step // 2
                    source = (a,b)[body]
                    context = ('p',source[:time]) if model == 'P' else ('f',time,previous[body])
                    if coupling == 'independent':
                        context = (body,context)
                    values = (assignments[context],) if context in assignments else (0,1)
                    for value in values:
                        is_new = context not in assignments
                        next_assignments = dict(assignments)
                        next_assignments[context] = value
                        menu = tuple(q for q in (0,1,2) if q != previous[body])
                        y = menu[int(source[time]) ^ value]
                        next_previous = list(previous)
                        next_previous[body] = y
                        next_outputs = list(outputs)
                        next_outputs[body] += str(y)
                        walk(step+1,next_previous,next_outputs,next_assignments,
                             numerator//2 if is_new else numerator)
                # At most six distinct queried coins; denominator128 is valid
                # for both shared and independent paired projected laws.
                walk(0,[0,0],['',''],{},128)
                counts = [0]*729
                for (x,y),count in masses.items():
                    counts[27*WIDX[x]+WIDX[y]] = count
                laws.append(dict(m=model,a=a,b=b,n=counts))
    return laws

def summarize_functions(rows):
    table = {(r['m'],r['k'],r['s']):r['w'] for r in rows}
    supports = {}
    for model in ('P','F'):
        counts = Counter('|'.join(table[model,key,s] for s in SOURCES) for key in range(128))
        supports[model] = dict(sorted(counts.items()))
    p, f = set(supports['P']), set(supports['F'])
    return dict(functions=supports, sizes=[len(p),len(f)],
                duplicate_multiplicities={m:dict(sorted(Counter(d.values()).items())) for m,d in supports.items()},
                intersection=len(p&f), p_only=len(p-f), f_only=len(f-p),
                relation='F_PROPER_SUBSET_P' if f < p else 'OTHER',
                entropy_bits={m:7-sum(v*(v.bit_length()-1) for v in d.values())/128
                              for m,d in supports.items()},
                witness=dict(shared=min(p&f) if p&f else None,
                             prefix_only=min(p-f) if p-f else None))

def summaries(laws):
    answer = {}
    for model in ('P','F'):
        row = next(r for r in laws if r['m']==model and r['a']=='000' and r['b']=='100')
        diff = coal = third = joint = 0
        for i,count in enumerate(row['n']):
            x,y = WIRES[i//27], WIRES[i%27]
            diff += count*(x[0] != y[0])
            coal += count*(x[1] == y[1])
            third += count*(x[2] == y[2])
            joint += count*(x[1] == y[1] and x[2] == y[2])
        answer[model] = dict(first_different=diff,second_equal=coal,third_equal=third,joint=joint,
                             joint_probability=[joint,128])
    return answer

def decision(obj):
    s = obj['summary']
    law = 'NO_CONTRAST' if all(p['n']==f['n'] for p,f in zip(obj['laws'][:64],obj['laws'][64:])) else 'SHARED_KEY_CONTRAST'
    return dict(status='EXACT' if obj['completion']=='COMPLETE' else 'UNKNOWN',law=law,
                fork=[s['P']['joint'],s['F']['joint']],support=obj['support']['relation'])

def assemble(rows,laws,coupling='shared',naming=(0,1,2),companion=None):
    obj = dict(schema='step834.v1',domain=dict(N=3,A=2,L=3,keys=128,sources=SOURCES,wires=WIRES),
               coupling=coupling,naming=list(naming),reset=naming[0],completion='COMPLETE',
               rows=rows,laws=laws,support=summarize_functions(rows),summary=summaries(laws),companion=companion)
    obj['decision'] = decision(obj)
    return obj
