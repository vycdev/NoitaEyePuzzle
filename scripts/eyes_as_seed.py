"""Declared Eye-to-u32 seed menu and compact provenance; no cipher fitting."""
import argparse, functools, hashlib, json, operator, random, re, zlib
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
OUT = BASE / 'results/eyes_as_seed_20261023'
MASK = 2**32 - 1

def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')

def digest(path):
    b = path.read_bytes()
    return dict(path=path.relative_to(BASE).as_posix(), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

def polynomial(values, base):
    n = 0
    for value in values: n = (n * base + value) & MASK
    return n

def hashes(text):
    b = text.encode('ascii')
    fnv, djb = 2166136261, 5381
    for v in b:
        fnv = ((fnv ^ v) * 16777619) & MASK
        djb = (djb * 33 + v) & MASK
    return dict(crc32=zlib.crc32(b), adler32=zlib.adler32(b), fnv1a32=fnv, djb2=djb)

def menu():
    OUT.mkdir(parents=True, exist_ok=True)
    paths = [BASE/'data/derived/messages.json', BASE/'data/raw/xkeeper_noita_eyes.php']
    messages = json.loads(paths[0].read_text(encoding='utf-8'))['messages']
    ordered = sorted(messages.items(), key=lambda kv: kv[1]['engine_id'])
    php = paths[1].read_text(encoding='utf-8')
    chunks = re.split(r'\$num\+\+;', php.split('// 0 -----------------------------------------')[1])
    assert len(chunks) == 9
    allrows = []
    def add(n, rule, **origin): allrows.append(dict(seed=n & MASK, rule=rule, **origin))
    for (name, m), chunk in zip(ordered, chunks):
        pairs = [tuple(int(v,16) for v in match) for match in re.findall(r'\[\s*(0x[0-9a-f]+),\s*(0x[0-9a-f]+)\s*\]', chunk)]
        assert pairs
        def decode_constant(pair):
            n=(pair[0]+(pair[1]<<32))//7
            digits=[]
            while n:
                digits.append(str(n%7-1));n//=7
            return ''.join(reversed(digits))
        assert ''.join(decode_constant(pair) for pair in pairs)==m['rendered_stream'], name
        for index, pair in enumerate(pairs):
            for half, value in zip(('low32','high32'), pair):
                add(value, 'constant_half', message=name, stored_index=index, half=half)
        for index, endpoint in ((0,'first_stored'), (len(pairs)-1,'last_stored')):
            for half, value in zip(('low32','high32'), pairs[index]):
                add(value, 'first_constant_half', message=name, endpoint=endpoint, half=half)
        values = m['values']
        assert all(0 <= v < 83 for v in values)
        add(values[0], 'first_symbol', message=name)
        ordinal = m['engine_id'] + 1
        for n, encoding in [(ordinal,'ordinal'),(ordinal-1,'engine_id'),(ord(str(ordinal)),'ASCII_digit'),(int(str(ordinal)*9),'nine_decimal_repeats')]:
            add(n, 'message_number', message=name, encoding=encoding)
        for label, seq in [('full',values),('postmarker',values[1:]),('body16',values[16:]),('header_c1_c15',values[1:16])]:
            for op, n in [('sum',sum(seq)),('product',functools.reduce(operator.mul,seq,1)),('xor',functools.reduce(operator.xor,seq,0))]:
                add(n, 'value_aggregate', message=name, framing=label, operation=op)
            for direction, seq2 in [('forward',seq),('reverse',list(reversed(seq)))]:
                add(polynomial(seq2,83), 'base83', message=name, framing=label, direction=direction)
        for index,v in enumerate(values[1:16],1): add(v,'header_value',message=name,index=index)
        digits = ''.join(str(v) for row in m['rows'] for v in row)
        assert set(digits) <= set('01234')
        assert m['rendered_stream'].replace('5','') == digits
        for label, text in [('rowmajor_no_delimiters',digits),('rendered_with_5',m['rendered_stream'])]:
            for direction, text2 in [('forward',text),('reverse',text[::-1])]:
                for alg,n in hashes(text2).items(): add(n,'digit_hash',message=name,framing=label,direction=direction,algorithm=alg)
        for direction,text in [('forward',digits),('reverse',digits[::-1])]:
            add(polynomial(map(int,text),5),'base5',message=name,direction=direction)
    for text in ['123456789','012345678']:
        add(int(text),'joined_message_numbers',text=text)
    assert sum(r['rule']=='constant_half' for r in allrows)==300
    unique = {}
    for row in allrows:
        unique.setdefault(row['seed'],[]).append({k:v for k,v in row.items() if k!='seed'})
    seeds=[dict(seed=k,origins=v) for k,v in unique.items()]
    rng=random.Random(20261023)
    controls=[]
    while len(controls)<2000:
        n=rng.getrandbits(32)
        if n not in unique and n not in controls: controls.append(n)
    save(OUT/'SEEDS.json',dict(input_files=[digest(p) for p in paths],nominal_entries=len(allrows),unique_seeds=len(seeds),seeds=seeds))
    save(OUT/'generated/control_seeds.json',dict(generator='CPython random.Random(20261023).getrandbits(32)',exclude_eye=True,seeds=controls))
    save(OUT/'MENU_RECEIPT.json',dict(nominal_entries=len(allrows),unique_seeds=len(seeds),rule_entries={k:sum(r['rule']==k for r in allrows) for k in sorted(set(r['rule'] for r in allrows))},controls=2000,control_file=digest(OUT/'generated/control_seeds.json'),all_inputs_exposed=True,holdout=False,constant_decode_crosschecks=9))
    print(json.dumps(dict(entries=len(allrows),unique=len(seeds),controls=len(controls))))


def native_control():
    import sys
    sys.path.insert(0, str(BASE/'scripts'))
    from noita_native_rng import NativeRng, seed_state, step
    old=json.loads((BASE/'results/native_rng_source_20261016/CONTROL.json').read_text(encoding='utf-8'))
    checks=[]
    for row in old['checks']:
        kind=row['kind']
        if kind=='published_draws':
            rng=NativeRng(row['ws'],row['x'],row['y'])
            got=[rng.draw(*pair) for pair in ((1,100),(1,1000),(0,100000),(0,1000))]
        elif kind=='published_state': got=seed_state(row['ws'],row['x'],row['y'])
        elif kind=='published_raw_step': got=step(row['state'])
        elif kind=='published_fixed_point':
            rng=NativeRng(1,0,0);rng.state=row['state']
            got=[rng.draw(*pair) for pair in ((1,100),(0,100000),(1,1000))]
        else: raise ValueError(kind)
        checks.append(dict(kind=kind,expected=row['expected'],got=got,passed=got==row['expected']))
    save(OUT/'NATIVE_RNG_CONTROL.json',dict(checks=checks,passed=sum(x['passed'] for x in checks),total=len(checks),source=digest(BASE/'scripts/noita_native_rng.py'),limits='Provider vectors only; no live-engine or October2020 check. Historical receipt untouched.'))
    assert all(x['passed'] for x in checks)
    print('Native RNG:27/27 provider-vector groups pass.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--menu',action='store_true')
    parser.add_argument('--native-control',action='store_true')
    args=parser.parse_args()
    if args.menu: menu()
    if args.native_control: native_control()
