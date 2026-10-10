"""A66 local staggered-grid circulation screen; no fitted surface or alphabet.

Coordinates are an experimental embedding (x2/2,row). Exact integer C4 gives
four times the trapezoidal line integral. Entire fixed menu uses matched
canonical83-label reconstruction; masks/coverage are fixed before scoring.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import argparse
import ast
import bisect
import hashlib
import json
import random
import struct
import time
import zlib

ROOT_INPUTS = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SEED = 202610100066
BASE = ((0,0), (0,-1), (1,0), (0,1), (-1,0))
TRIMS = (0, 16)


def vector_map(reflection, quarter_turns):
    out = []
    for x, y in BASE:
        if reflection: y = -y
        for _ in range(quarter_turns): x, y = -y, x
        out.append((x,y))
    return tuple(out)


NOMINAL_BANK = tuple({'reflection': reflect, 'quarter_turns': q,
                      'vectors': vector_map(reflect, q)}
                     for reflect, q in product((False, True), range(4)))
# A half-turn multiplies every F by-1, so C4 flips while BOTH metrics stay fixed.
EFFECTIVE_BANK = tuple(entry for entry in NOMINAL_BANK if entry['quarter_turns'] < 2)

# Local signed legend font. The ownedA62 number helper prints unsigned digits.
LEGEND_FONT = {'0': ('111','101','101','101','111'),
    '1': ('010','110','010','010','111'), '2': ('111','001','111','100','111'),
    '3': ('111','001','111','001','111'), '4': ('101','101','111','001','001'),
    '5': ('111','100','111','001','111'), '6': ('111','100','111','101','111'),
    '7': ('111','001','001','001','001'), '8': ('111','101','111','101','111'),
    '9': ('111','101','111','001','111'), '-': ('000','000','111','000','000')}


def signed_number(canvas, value, x, y):
    for char in str(value):
        for r,row in enumerate(LEGEND_FONT[char]):
            for c,bit in enumerate(row):
                if bit=='1':canvas.rect(x+3*c,y+3*r,3,3,(30,30,30))
        x+=12


def rerender_saved_legends(work):
    """Repair saved generated rasters only, without any Eye/helper input read."""
    output=work/'results/tier1_circulation_20261010';gen=output/'generated'
    result_path=output/'RESULT.json';inputs_path=output/'INPUTS.json'
    result_raw=result_path.read_bytes();result=json.loads(result_raw)
    inputs=json.loads(inputs_path.read_text(encoding='utf8'))
    stats_keys=('coverage','observed','winning_metric','individual_add_one_tails','null','implementation_checks','numerical_line','elapsed_seconds')
    stats=lambda:hashlib.sha256(json.dumps({k:result[k] for k in stats_keys},sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf8')).hexdigest()
    original_stats_hash=stats()
    originals={name:receipt(gen/name) for name in ('NULL.json','PLAQUETTES.json')}
    assert originals['NULL.json']['sha256']=='971a122b822ae776d302387aa8fe4aef021f44de5148502b95204ae0f15ef428'
    assert originals['PLAQUETTES.json']['sha256']=='36cc493ce1b8e80485f3c2d461c9e1d8831ef088107d25cee4c77e37748a1682'
    for name in ('actual_circulation.png','null_median_circulation.png'):
        path=gen/name;raw=path.read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n'
        cursor=8;payload=[];width=height=None
        while cursor<len(raw):
            size=struct.unpack_from('>I',raw,cursor)[0];kind=raw[cursor+4:cursor+8]
            data=raw[cursor+8:cursor+8+size]
            assert struct.unpack_from('>I',raw,cursor+8+size)[0]==zlib.crc32(kind+data)&0xffffffff
            if kind==b'IHDR':
                width,height,bits,ctype,comp,filt,inter=struct.unpack('>IIBBBBB',data)
                assert (bits,ctype,comp,filt,inter)==(8,2,0,0,0)
            if kind==b'IDAT':payload.append(data)
            cursor+=size+12
        assert (width,height)==(1030,780)
        scan=zlib.decompress(b''.join(payload));stride=width*3+1
        assert len(scan)==stride*height and all(scan[y*stride]==0 for y in range(height))
        pixels=bytearray(b''.join(scan[y*stride+1:(y+1)*stride] for y in range(height)))
        original_pixels=bytes(pixels)
        class SavedCanvas:
            def rect(self,x,y,w,h,color):
                for yy in range(y,y+h):
                    pixels[(yy*width+x)*3:(yy*width+x+w)*3]=bytes(color)*w
        canvas=SavedCanvas()
        # All plotted cells and color swatches remain the original cached pixels.
        for j,c4 in enumerate((-20,-16,-12,-8,-4,0,4,8,12,16,20)):
            x=58+j*88;canvas.rect(x,755,40,15,(250,250,250))
            signed_number(canvas,c4,x,755)
        assert pixels[:755*width*3]==original_pixels[:755*width*3]
        for j in range(11):
            x=15+j*88
            for y in range(755,770):
                assert pixels[(y*width+x)*3:(y*width+x+40)*3]==original_pixels[(y*width+x)*3:(y*width+x+40)*3]
        def chunk(kind,payload):
            return struct.pack('>I',len(payload))+kind+payload+struct.pack('>I',zlib.crc32(kind+payload)&0xffffffff)
        scan=b''.join(b'\0'+pixels[y*width*3:(y+1)*width*3] for y in range(height))
        path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,2,0,0,0))+
                         chunk(b'IDAT',zlib.compress(scan,9))+chunk(b'IEND',b''))
        inputs['generated'][name]=receipt(path)
    caption_path=gen/'CAPTIONS.json';captions=json.loads(caption_path.read_text(encoding='utf8'))
    captions['legend_text']='Labels show signed C4; blue negative, central pale green exactly0, right orange positive. Colors/settings identical in observed and null.'
    caption_path.write_text(json.dumps(captions,indent=2)+'\n',encoding='utf8')
    inputs['generated']['CAPTIONS.json']=receipt(caption_path)
    result['plots']['legend_text']=captions['legend_text']
    correction={'kind':'Render-only negative-sign repair after parent PNG inspection; no research result, Eye/null rerun, menu or color-scale change.',
                'original_statistical_execution_script_sha256':'38890693edf4efef563823173deffaca8ed7549cc318be93e9625b399c1d5759',
                'original_statistical_RESULT_sha256':'6c0321cf3e30ef93fa76dffc138c7ee2a7c2de69d62f2485576fdb41ce76d275',
                'unchanged_statistical_fields_sha256':original_stats_hash,
                'statistical_hash_format':'JSON UTF8 sorted keys, compact separators, ensure_ascii=False; keys: '+','.join(stats_keys),
                'unchanged_generated_statistical_caches':originals,
                'pixel_check':'All plot pixels above legend y755 and every fixed color swatch are byte-for-byte identical; only signed legend-label regions changed.',
                'render_regeneration_command_powershell':f"python '{Path(__file__).resolve()}' --rerender-saved-legends"}
    result['render_QA_correction']=correction;inputs['render_QA_correction']=correction
    inputs['script']=receipt(Path(__file__).resolve())
    assert stats()==original_stats_hash
    result_path.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    inputs_path.write_text(json.dumps(inputs,indent=2)+'\n',encoding='utf8')
    print('Signed legends repaired from saved generated PNG rasters; all plots/swatches/statistical fields/caches unchanged',flush=True)


def receipt(path):
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def geometry(points):
    edges = tuple((points[(j+1)%4][0]-point[0], points[(j+1)%4][1]-point[1])
                  for j, point in enumerate(points))
    coeff = tuple((edges[(j-1)%4][0]+edges[j][0], edges[(j-1)%4][1]+edges[j][1])
                  for j in range(4))
    return edges, coeff


def integral(vectors, edges):
    return sum((vectors[j][0]+vectors[(j+1)%4][0])*dx +
               (vectors[j][1]+vectors[(j+1)%4][1])*dy
               for j, (dx,dy) in enumerate(edges))


def coefficient_integral(vectors, coefficients):
    return sum(x*cx+y*cy for (x,y),(cx,cy) in zip(vectors, coefficients))


def denominator(vectors, edges):
    energies = [x*x+y*y for x,y in vectors]
    return 8*sum((energies[j]+energies[(j+1)%4])*(dx*dx+dy*dy)
                 for j,(dx,dy) in enumerate(edges))


def prepare(messages):
    """Coordinates/ownership only: eligibility determined before glyph values."""
    out = {}
    for name, message in messages.items():
        cells = {(g['row'],g['col']): (g['x2'],2*g['row']) for g in message['glyphs']}
        assert len(cells) == len(message['glyphs']) == sum(map(len,message['rows']))
        owner = {}
        for j,t in enumerate(message['trigrams']):
            for rc in t['coordinates']:
                rc = tuple(rc); assert rc in cells and rc not in owner
                owner[rc] = j
        assert set(owner) == set(cells)
        for trim in TRIMS:
            kept = {rc for rc in cells if owner[rc] >= trim}
            plaques = []
            for r,c in sorted(kept):
                vertices = ((r,c),(r,c+1),(r+1,c+1),(r+1,c))
                if not all(v in kept for v in vertices): continue
                points = tuple(cells[v] for v in vertices)
                edges, coefficients = geometry(points)
                assert edges[0] == tuple(-a for a in edges[2])
                assert edges[1] == tuple(-a for a in edges[3])
                assert edges[0] == (2,0) and edges[1][1] == 2 and abs(edges[1][0]) == 1
                plaques.append({'anchor': (r,c), 'vertices': vertices, 'edges': edges,
                                'coefficients': coefficients})
            out[name,trim] = {'cells': cells, 'kept': kept, 'plaques': plaques,
                              'masked_cells': len(cells)-len(kept)}
    return out


def reconstruct(message, labels):
    cells = {}
    for trigram in message['trigrams']:
        value = labels[trigram['value']]
        digits = (value//25, value//5%5, value%5)
        for rc,d in zip(trigram['coordinates'],digits):
            rc = tuple(rc); assert rc not in cells; cells[rc] = d
    return cells


def summarize(plaque_rows):
    n = len(plaque_rows)
    zeros = sum(row['C4'] == 0 for row in plaque_rows)
    squared = sum(row['C4']**2 for row in plaque_rows)
    energy = sum(row['normalization_energy'] for row in plaque_rows)
    assert n >= 1 and (energy > 0 or squared == 0)
    ratio = squared/energy if energy else 0.0
    assert 0 <= ratio <= 1
    return {'eligible_plaquettes': n, 'exact_zero_count': zeros,
            'exact_zero_fraction': zeros/n,
            'sum_C4_squared': squared, 'sum_normalization_energy': energy,
            'normalized_mean_squared_circulation': ratio,
            'negative_normalized_mean_squared_circulation': -ratio,
            'all_zero_vector_energy': energy == 0,
            'C4_histogram': dict(sorted(Counter(str(row['C4']) for row in plaque_rows).items(),key=lambda p:int(p[0])))}


def evaluate(messages, labels, prepared, retain=False):
    glyphs = {name: reconstruct(message,labels) for name,message in messages.items()}
    metrics, details = {}, {}
    for trim in TRIMS:
        for k, bank in enumerate(EFFECTIVE_BANK):
            case = f'trim{trim}_bank{k}'
            per_message = {}
            for name in messages:
                rows = []
                for plaque in prepared[name,trim]['plaques']:
                    vectors = tuple(bank['vectors'][glyphs[name][rc]] for rc in plaque['vertices'])
                    c4 = coefficient_integral(vectors,plaque['coefficients'])
                    norm = denominator(vectors,plaque['edges'])
                    assert c4*c4 <= norm
                    rows.append({'anchor': plaque['anchor'], 'C4': c4,
                                 'normalization_energy': norm})
                per_message[name] = summarize(rows)
                if retain: per_message[name]['plaquettes'] = rows
            means = {key: sum(record[key] for record in per_message.values())/len(messages)
                     for key in ('exact_zero_fraction','negative_normalized_mean_squared_circulation')}
            for key,value in means.items(): metrics[case+'_'+key] = value
            details[case] = {'trim':trim,'bank':k,'assignment':bank,
                             'equal_message_means':means,'per_message':per_message}
    return metrics,details,glyphs


def ranks_and_menu(rows):
    ranks = {}
    for key in rows[0]:
        ordered = sorted(row[key] for row in rows)
        ranks[key] = [len(rows)-bisect.bisect_left(ordered,row[key]-1e-12) for row in rows]
    minima = [min(column[i] for column in ranks.values()) for i in range(len(rows))]
    exceed = sum(r <= minima[0] for r in minima[1:])
    winner = min(ranks,key=lambda k:(ranks[k][0],k))
    return ranks,minima,exceed,(exceed+1)/len(rows),winner


def fixtures():
    oracle = 0
    constant, potential, rotational = [],[],[]
    for shift in (-1,1):
        points = ((0,0),(2,0),(2+shift,2),(shift,2))
        edges,coeff = geometry(points)
        constant.append(integral(((3,-2),)*4,edges))
        # F=grad(x²+xy+2y²+x-2y), symmetric linear Jacobian.
        f = tuple((2*Fraction(x,2)+Fraction(y,2)+1,
                   Fraction(x,2)+4*Fraction(y,2)-2) for x,y in points)
        potential.append(integral(f,edges))
        rot = tuple((-Fraction(y,2),Fraction(x,2)) for x,y in points)
        rotational.append(integral(rot,edges))
        for digits in product(range(5),repeat=4):
            vectors = tuple(BASE[d] for d in digits)
            direct = sum(Fraction(vectors[j][0]+vectors[(j+1)%4][0],2)*Fraction(edges[j][0],2)+
                         Fraction(vectors[j][1]+vectors[(j+1)%4][1],2)*Fraction(edges[j][1],2)
                         for j in range(4))
            c4 = coefficient_integral(vectors,coeff)
            assert c4 == integral(vectors,edges) == 4*direct
            assert c4*c4 <= denominator(vectors,edges)
            for bank in EFFECTIVE_BANK:
                v = tuple(bank['vectors'][d] for d in digits)
                opposite = tuple((-x,-y) for x,y in v)
                assert integral(opposite,edges) == -integral(v,edges)
                assert denominator(opposite,edges) == denominator(v,edges)
            oracle += 1
    assert constant == potential == [0,0] and rotational == [8,8]
    rng = random.Random(660001)
    points=((0,0),(2,0),(3,2),(1,2));edges,coeff=geometry(points)
    noise = [integral(tuple(BASE[rng.randrange(5)] for _ in range(4)),edges) for _ in range(100)]
    assert 0 < sum(x==0 for x in noise) < 60 and sum(x*x for x in noise) > 0
    # Source-independent synthetic geometry/83codebook test before Eyes.
    synth_rng=random.Random(660002)
    synth={'rows':['0'*39 for _ in range(8)],'glyphs':[], 'trigrams':[]}
    for r in range(8):
        for c in range(39): synth['glyphs'].append({'row':r,'col':c,'x2':2*c+r%2})
    for j in range(104):
        synth['trigrams'].append({'coordinates':[[(3*j+s)//39,(3*j+s)%39] for s in range(3)],
                                 'value':synth_rng.randrange(83)})
    synthetic={'synthetic':synth};prep=prepare(synthetic);labels=list(range(83));synth_rng.shuffle(labels)
    a,_,_=evaluate(synthetic,list(range(83)),prep);b,_,_=evaluate(synthetic,labels,prep)
    assert a != b
    return {'constant_field_C4':list(map(int,constant)),
            'linear_symmetric_gradient_C4':list(map(int,potential)),
            'rotational_field_C4':list(map(int,rotational)),
            'seeded_categorical_noise':{'seed':660001,'plaquettes':100,
                                       'exact_zero_count':sum(x==0 for x in noise),'sum_C4_squared':sum(x*x for x in noise)},
            'exact_plaquette_oracle':f'{oracle}/{oracle} glyph quadruples across both stagger signs agree with rational trapezoid sum and coefficient formula; normalization bound checked',
            'D4_dedup':'All tested quadruples verify vector reversal changes circulation sign only and keeps energy. Eight nominal assignments reduce algebraically to four.',
            'common83_noninvariance':{'invariant':False,'synthetic_original_metrics':a,'synthetic_permuted_metrics':b},
            'scope':'Local deterministic algebra/implementation fixtures before Eye evaluation; no heldout Eye prediction or potential recovery'}


def png_helpers(source):
    """Extract only owned A62 Canvas/number/FONT, never import its main/module."""
    tree=ast.parse(source.read_text(encoding='utf8'))
    nodes=[];font=None
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FONT' for t in node.targets):
            font=ast.literal_eval(node.value)
        if isinstance(node,(ast.ClassDef,ast.FunctionDef)) and node.name in ('Canvas','number'):nodes.append(node)
    assert [n.name for n in nodes]==['Canvas','number'] and font is not None
    assert not any(isinstance(n,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal)) for node in nodes for n in ast.walk(node))
    scope={'struct':struct,'zlib':zlib,'FONT':font}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),scope)
    return scope['Canvas'],scope['number']


def color(c4):
    # Fixed signed scale-20..20, including exactly0. No image extrema fitting.
    assert -20 <= c4 <= 20
    if c4==0:return (215,245,215)
    strength=abs(c4)/20
    if c4>0:return (245,int(225-170*strength),int(210-185*strength))
    return (int(210-180*strength),int(225-130*strength),245)


def contact(path,messages,prepared,glyphs,details,case,Canvas,number):
    canvas=Canvas(1030,780);info=details[case];trim=info['trim']
    palette=((70,70,70),(210,80,50),(40,100,200),(70,165,90),(175,75,180))
    for j,name in enumerate(messages):
        x,y=15+(j%3)*340,15+(j//3)*250;number(canvas,j+1,x,y)
        loops={tuple(row['anchor']):row['C4'] for row in info['per_message'][name]['plaquettes']}
        for r,row in enumerate(messages[name]['rows']):
            for c in range(len(row)):
                kept=(r,c) in prepared[name,trim]['kept'];v=glyphs[name][r,c]
                canvas.rect(x+c*8,y+23+r*8,7,7,palette[v] if kept else (225,225,225))
                canvas.rect(x+c*8,y+127+r*8,7,7,
                            (225,225,225) if not kept else color(loops[r,c]) if (r,c) in loops else (55,55,55))
    for j,c4 in enumerate((-20,-16,-12,-8,-4,0,4,8,12,16,20)):
        canvas.rect(15+j*88,755,40,15,color(c4));signed_number(canvas,c4,58+j*88,755)
    canvas.png(path)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root-inputs',type=Path,default=ROOT_INPUTS)
    ap.add_argument('--nulls',type=int,default=199);ap.add_argument('--seed',type=int,default=SEED)
    ap.add_argument('--rerender-saved-legends',action='store_true')
    args=ap.parse_args()
    if args.rerender_saved_legends:
        rerender_saved_legends(Path(__file__).resolve().parents[1]);return
    assert args.nulls>=199;start=time.monotonic()
    work=Path(__file__).resolve().parents[1];root=args.root_inputs.resolve()
    paths=[root/'notes/IDEAS.md',root/'data/research-map.json',root/'scripts/tier1_geometry.py',
           root/'results/tier1_geometry_20261010/INPUTS.json',root/'results/tier1_geometry_20261010/RESULT.json',
           root/'scripts/tier1_grid_pointers.py',root/'results/tier1_grid_pointers_20261010/INPUTS.json',
           root/'results/tier1_grid_pointers_20261010/RESULT.json',work/'scripts/tier1_stereogram.py']
    meta=[receipt(path) for path in paths]
    ledger=paths[0].read_text(encoding='utf8')
    assert 'A66' in ledger and 'tier1_grid_pointers_20261010/RESULT.json' in ledger
    checks=fixtures();Canvas,number=png_helpers(paths[-1])
    print('A66 constant/linear-gradient/rotation/noise/exhaustive-oracle/noninvariance fixtures passed BEFORE Eye evaluation',flush=True)
    packet=work/'data/derived/messages.json';meta.append(receipt(packet))
    messages=json.loads(packet.read_text(encoding='utf8'))['messages'];prepared=prepare(messages)
    assert all(len(info['plaques'])>=1 for info in prepared.values()),'Geometric coverage preflight failed; do not evaluate values'
    coverage={name:{str(trim):len(prepared[name,trim]['plaques']) for trim in TRIMS} for name in messages}
    print('All18 message/mask coverages have eligible plaquettes BEFORE circulation scores',flush=True)
    # Identity reconstruction must preserve every original raw physical cell.
    for name,message in messages.items():
        cells=reconstruct(message,list(range(83)))
        assert all(cells[r,c]==int(d) for r,row in enumerate(message['rows']) for c,d in enumerate(row))
    observed,actual,actual_glyphs=evaluate(messages,list(range(83)),prepared,True)
    rows=[observed];controls=[];rng=random.Random(args.seed)
    for j in range(args.nulls):
        labels=list(range(83));rng.shuffle(labels);controls.append(labels)
        metrics,details,_=evaluate(messages,labels,prepared)
        rows.append(metrics)
        if (j+1)%50==0:print(f'null {j+1}/{args.nulls}',flush=True)
    ranks,minima,exceed,p,winner=ranks_and_menu(rows)
    case=winner.rsplit('_exact_zero_fraction',1)[0] if winner.endswith('_exact_zero_fraction') else winner.rsplit('_negative_normalized_mean_squared_circulation',1)[0]
    ordered=sorted(range(1,len(rows)),key=lambda i:(minima[i],i),reverse=True)
    median=ordered[(len(ordered)-1)//2]
    output=work/'results/tier1_circulation_20261010';gen=output/'generated';gen.mkdir(parents=True,exist_ok=True)
    _,null_details,null_glyphs=evaluate(messages,controls[median-1],prepared,True)
    contact(gen/'actual_circulation.png',messages,prepared,actual_glyphs,actual,case,Canvas,number)
    contact(gen/'null_median_circulation.png',messages,prepared,null_glyphs,null_details,case,Canvas,number)
    captions={'panel_order':list(messages),'selected_case':case,'actual_winning_metric':winner,
              'null_row_index':median,'null_selection':'Median joint-menu tail strength, no image choice',
              'layout':'Each numbered panel raw glyphs above, C4 at plaquette upper-left anchor below; gray=header-owned exclusion, dark=real cell without complete plaquette, white=ragged exterior.',
              'fixed_C4_color_scale':[-20,20],'legend_order':[-20,-16,-12,-8,-4,0,4,8,12,16,20],
              'legend_text':'Labels show signed C4; blue negative, central pale green exactly0, right orange positive. Colors/settings identical in observed and null.',
              'spatial_display':'Raster row/col schematic; statistics use actual x2/2 stagger, not diagram pixels.'}
    (gen/'CAPTIONS.json').write_text(json.dumps(captions,indent=2)+'\n',encoding='utf8')
    (gen/'PLAQUETTES.json').write_text(json.dumps({'actual':actual,'null_median':null_details},separators=(',',':'))+'\n',encoding='utf8')
    (gen/'NULL.json').write_text(json.dumps({'rows':rows,'upper_ranks':ranks,'joint_minimum_ranks':minima,'common_labels':controls},separators=(',',':'))+'\n',encoding='utf8')
    manifest={path.name:receipt(path) for path in sorted(gen.iterdir()) if path.is_file()}
    compact={key:{**info,'per_message':{name:{k:v for k,v in record.items() if k!='plaquettes'} for name,record in info['per_message'].items()}} for key,info in actual.items()}
    line=f'A66 {"SIGNAL" if p<=.01 else "NOTHING"}:32 nominal/16 effective circulation cases; best rank{ranks[winner][0]}/{len(rows)}; joint null{exceed}/{args.nulls},p={p:.3f}; zero fitted surfaces/aspect ratios.'
    result={'idea':'A66','tier':1,'date':'2026-10-10','status':'SIGNAL' if p<=.01 else 'NOTHING',
            'hypothesis':'Raw directions approximate a scalar gradient field, giving unusually low local circulation.',
            'method_declared_to_parent_before_Eye':True,
            'duplicate_check':{'S02/S03/S05':'Gaussian/canonical walk smoothness, turtle vertex/edge reuse and raster equality use different statistics; no four-cell field line integrals.',
                               'A41':'Actual staggered arrow pointers/functional graph centre basins/cycles/path lengths; no trapezoidal local circulation.',
                               'A62':'Local horizontal patch disparity paths; no vector-field operator.',
                               'ledger':'A66 RUNNING before evaluation; named root ledger/map/code preflight has no matching circulation/Hodge/gradient-field test.'},
            'embedding':'Experimental p=(x2/2,row); no verified world aspect ratio. Literal compass up has y=-1 because row increases downward.',
            'menu':{'nominal_D4':list(NOMINAL_BANK),'effective_D4':list(EFFECTIVE_BANK),'masks':['full','header16'],
                    'nominal_cases':32,'effective_cases':16,'metrics':['exact_zero_fraction','negative_normalized_mean_squared_circulation'],
                    'D4_dedup':'180degree vector reversal flips C4 sign and leaves zero/squared/energy statistics invariant; remove paired assignments before data.',
                    'plaquettes':'Existing (r,c),(r,c+1),(r+1,c+1),(r+1,c) parallelograms only; original trigram header ownership; all4 vertices real/unmasked; no zero padding, boundary joins or nearest-neighbor replacement.',
                    'circulation':'C4=4C=sum_edges(Fa+Fb) dot (delta_x2,2delta_row); exact integer trapezoidal integral.',
                    'normalization':'D=8sum_edges (|Fa|²+|Fb|²)(delta_x2²+4delta_row²); C4²<=D by Cauchy. Per-message ratio=sumC4²/sumD, negative for upper-tail score; equal9-message weights.',
                    'degeneracy':'Require>=1 eligible plaquette in every message/mask before value scores. Eligible all-zero energy gives ratio0/score0 and is logged; no empty-case score or rescue.',
                    'not_tested':'No aspect ratio bank, fitted potential/streamfunction, divergence/additional operator, image letter recognition or glyph substitution fit.'},
            'coverage':coverage,'observed':compact,'winning_metric':winner,
            'individual_add_one_tails':{key:ranks[key][0]/len(rows) for key in ranks},
            'null':{'trials':args.nulls,'seed':args.seed,'policy':'One common uniform original83-label bijection shared by all9 messages; each new label reconstructs its own base5 trigram at original physical coordinates. Equality/no-adjacent-label/shared-header/length/geometry/eligible masks retained.',
                    'whole_menu':'All16 effective statistic columns treated symmetrically across observed+199 controls; upper-tail ranks then minimum rank (maximum strength); conservative1e-12 ties.',
                    'exceedances':exceed,'p_add_one_menu':p,'signal_rule':'Whole-menu p<=.01 only; no visual promotion.',
                    'null_means':{key:sum(row[key] for row in rows[1:])/args.nulls for key in ranks}},
            'implementation_checks':checks,'plots':captions,'numerical_line':line,
            'limitations':['Tier1 new local necessary-property screen only, not a reconstruction/decipherment or exclusion of all field encodings.',
                           'Low circulation concerns gradient fields under this embedding. A generic streamfunction flow may have vorticity; this screen cannot reject all streamfunction/flow models.',
                           'Coordinate aspect ratio and compass semantics are creative assumptions, not authored Eye instructions. No scalar surface was fitted.',
                           'Centre vectors are fixed0 and the normalization depends on vector energy; matched83-label controls cover these conventions. Exact zero-energy cases are logged, not unreported drops.',
                           'All9 inputs exposed/reused. Fixtures check algebra/capacity, not independent predictions.199 controls give1/200 resolution; accumulated idea-search selection is not corrected.',
                           'Parent visual inspection pending; actual and null plots are selected under the same fixed color scale and do not supply semantic evidence.'],
            'elapsed_seconds':time.monotonic()-start}
    (output/'RESULT.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    inputs={'idea':'A66','inputs':meta,'owned_paths':['scripts/tier1_circulation.py','results/tier1_circulation_20261010/**'],
            'script':receipt(Path(__file__).resolve()),'generated':manifest,
            'dependencies':'Python stdlib; ownedA62 Canvas/number/FONT definitions extracted only; no root module or game/source code executed.',
            'seed':args.seed,'regeneration_command_powershell':f"python '{Path(__file__).resolve()}' --root-inputs '{root}' --nulls {args.nulls} --seed {args.seed}"}
    (output/'INPUTS.json').write_text(json.dumps(inputs,indent=2)+'\n',encoding='utf8')
    print(line,flush=True);print(f'elapsed_seconds={result["elapsed_seconds"]:.3f}',flush=True)


if __name__=='__main__':main()
