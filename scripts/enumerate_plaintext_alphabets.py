"""Enumerate declared, source-defined plaintext inventories; never reads Eyes.

The complete membership menu is declared in PREDECLARATION.json. Exact83 is a
capacity selector, not evidence of the developer's alphabet or a cipher result.
Official mapping data are parsed as text, never executed. Python 3.12/UCD15 is
required so the Unicode category filter remains reproducible.
"""
from __future__ import annotations
import argparse, collections, hashlib, itertools, json, pathlib, re, string, sys
import unicodedata, urllib.request

DATE = '2026-10-11'
KEYBOARD = 'results/keyboard_mapping_source_20261011/KEYBOARD_LAYERS.json'
RULE_SOURCE = 'results/alphabet_rule_sources_20261011/SOURCES.json'
RULE_SOURCE_SHA = '677feea657b360eb65d361cde6eef76fcb1ca571f2723830e040b104130629c1'
KEYBOARD_SHA = 'ca4c2c3636f982272ba083c6c11b39362356bf31377bb38ba95bad405228adc4'
MAPPINGS = {
 'CP1252': ('cp1252','https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP1252.TXT'),
 'CP850': ('cp850','https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/PC/CP850.TXT'),
 'CP437': ('cp437','https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/PC/CP437.TXT'),
 'ISO8859_1': ('iso8859_1','https://www.unicode.org/Public/MAPPINGS/ISO8859/8859-1.TXT'),
 'ISO8859_15': ('iso8859_15','https://www.unicode.org/Public/MAPPINGS/ISO8859/8859-15.TXT'),
}
CATEGORIES = ('Pc','Pd','Pe','Pi','Pf','Po','Ps')
PYTHON_URL = 'https://docs.python.org/3.12/library/string.html#string-constants'
UAX44_URL = 'https://www.unicode.org/reports/tr44/#General_Category_Values'
UCD_VERSION = '15.0.0'
FI_UPPER = string.ascii_uppercase + '\u00c5\u00c4\u00d6'
FI_LOWER = string.ascii_lowercase + '\u00e5\u00e4\u00f6'
FI_BOTH = string.ascii_letters + '\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6'
FI_EXT_UPPER = FI_UPPER.replace('S','S\u0160').replace('Z','Z\u017d')
FI_EXT_LOWER = FI_LOWER.replace('s','s\u0161').replace('z','z\u017e')
FI_EXT_BOTH = FI_EXT_LOWER + FI_EXT_UPPER
FI_PUNCT_TYPES = (',', '.', ':', ';', '()', '"', "'", '!', '?', '-', '/', '_', '\\')
FI_PUNCT = ''.join(FI_PUNCT_TYPES)
FI_ALPHA_URL = 'https://kielitoimistonohjepankki.fi/ohje/aakkoset/'
FI_PUNCT_URL = 'https://kielitoimistonohjepankki.fi/ohje/aakkostus-merkit/'
DOCS = ('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path, relative=None):
    raw = pathlib.Path(path).read_bytes()
    return {'path': relative or str(path), 'bytes': len(raw), 'sha256': sha(raw),
            'canonical_LF_sha256': sha(raw.replace(b'\r\n',b'\n').replace(b'\r',b'\n'))}


def write_json(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=True,indent=2)+'\n',encoding='utf-8',newline='\n')


def unique(seq):
    return ''.join(dict.fromkeys(seq))


def controls(chars):
    return [c for c in chars if unicodedata.category(c) in ('Cc','Cf')]


def control_free(chars):
    return ''.join(c for c in chars if unicodedata.category(c) not in ('Cc','Cf'))


def printable(chars):
    return ''.join(c for c in chars if c.isprintable())


def punctuation_options(base):
    """Every union of complete nonempty P subcategories; no per-character choice."""
    present = [cat for cat in CATEGORIES if any(unicodedata.category(c)==cat for c in base)]
    for mask in range(1<<len(present)):
        chosen = [cat for i,cat in enumerate(present) if mask>>i&1]
        chars = ''.join(c for c in base if unicodedata.category(c) in chosen)
        yield 'P_' + ('+'.join(chosen) if chosen else 'none'),chars,chosen
    yield 'C_locale_full',''.join(c for c in base if c in string.punctuation),['C-locale-full']


class Enumerator:
    def __init__(self):
        self.rows=[]
        self.ordered={}
        self.memberships={}

    def add(self,family,name,chars,provenance,metadata=None):
        src=unique(chars)
        membership=''.join(sorted(src))
        mid=self.memberships.setdefault(membership,'M%04d'%(len(self.memberships)+1))
        for order,seq in [('codepoint',membership),('source_original',src)]:
            oid=self.ordered.setdefault(seq,'O%04d'%(len(self.ordered)+1))
            cc=controls(seq)
            eligible=len(seq)==83 and not cc
            self.rows.append({
                'declaration_id':'D%05d'%(len(self.rows)+1),
                'family':family,'name':name,'order':order,'membership_id':mid,
                'ordered_inventory_id':oid,'size':len(seq),'characters':seq,
                'escaped':json.dumps(seq,ensure_ascii=True),
                'codepoints':['U+%04X'%ord(c) for c in seq],
                'inventory_utf8_sha256':sha(seq.encode('utf-8')),
                'controls': ['U+%04X'%ord(c) for c in cc],
                'format_characters':['U+%04X'%ord(c) for c in seq if unicodedata.category(c)=='Cf'],
                'space_present':' ' in seq,'eligible_exact83':eligible,
                'disposition':'KEEP' if eligible else ('CONTROL' if cc else 'SIZE'),
                'provenance':provenance,'metadata':metadata or {}})

    def survivors(self):
        retained={}
        for row in self.rows:
            if not row['eligible_exact83']: continue
            seq=row['characters']
            if seq not in retained:
                retained[seq]={'alphabet_id':'P83-%03d'%(len(retained)+1),
                    **{k:row[k] for k in ('membership_id','ordered_inventory_id','size','characters','escaped','codepoints','inventory_utf8_sha256','space_present')},
                    'representative':{k:row[k] for k in ('declaration_id','family','name','order','metadata')},
                    'aliases':[]}
            retained[seq]['aliases'].append({k:row[k] for k in ('declaration_id','family','name','order')})
        for row in retained.values():
            s=set(row['characters']); caveats=[]
            if ' ' not in s: caveats.append('No SPACE; normal word-separated prose needs a separate protocol.')
            if any((a in s)!=(b in s) for a,b in [('(',')'),('[',']'),('{','}')]):
                caveats.append('Asymmetric opening/closing bracket membership from complete categories.')
            if not set('\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6')<=s:
                caveats.append('Does not include all six supplied Finnish accented letters.')

            if row['representative']['family']=='Finnish_source_punctuation_types':
                caveats.append('All13 institute-listed punctuation types; ASCII realization is an explicit assumption, not the source standard byte inventory.')
                caveats.append('Modern collation guidance and this letter/digit/SPACE combination do not identify a Noita plaintext alphabet.')
            else:
                caveats.append('Systematic whole-category union, not an independently identified developer/typing alphabet.')
            row['caveats']=caveats
            row['plausibility']=('source-defined whole punctuation-type candidate; no author attribution' if row['representative']['family']=='Finnish_source_punctuation_types' else 'weak systematic category candidate; no author attribution')
        return list(retained.values())


def enumerate_basics(e):
    ascii_all=''.join(map(chr,range(128)))
    for name,seq in [('all7bit',ascii_all),('C0_control_block',''.join(map(chr,range(32)))),
                     ('graphical_33_126',''.join(map(chr,range(33,127)))),
                     ('printable_32_126',''.join(map(chr,range(32,127)))),
                     ('whole_control_free7bit',control_free(ascii_all))]:
        e.add('ASCII',name,seq,{'source':'ASCII byte mapping/Python character definitions','url':PYTHON_URL})
    for name in ('ascii_uppercase','ascii_lowercase','ascii_letters','digits','punctuation','whitespace','printable'):
        raw=getattr(string,name)
        e.add('Python_named',name,raw,{'source':'Python3.12 string.'+name,'url':PYTHON_URL})
        e.add('Python_named',name+'_control_free',control_free(raw),{'source':'Python3.12 string.'+name+' minus whole Cc/Cf category','url':PYTHON_URL})
    components=[('uppercase',string.ascii_uppercase),('lowercase',string.ascii_lowercase),
                ('digits',string.digits),('punctuation',string.punctuation),
                ('control_free_whitespace',control_free(string.whitespace))]
    for mask in range(1,1<<len(components)):
        selected=[(n,s) for i,(n,s) in enumerate(components) if mask>>i&1]
        e.add('Python_complete_components','+'.join(n for n,s in selected),''.join(s for n,s in selected),
              {'source':'All nonempty unions of fixed whole Python string groups','url':PYTHON_URL},
              {'fixed_component_order':[n for n,s in components]})
    casegroups=[('ASCII_upper',string.ascii_uppercase),('ASCII_lower',string.ascii_lowercase),
                ('ASCII_both',string.ascii_letters),('Finnish_upper',FI_UPPER),
                ('Finnish_lower',FI_LOWER),('Finnish_both',FI_BOTH),
                ('Finnish_extended_upper',FI_EXT_UPPER),('Finnish_extended_lower',FI_EXT_LOWER),
                ('Finnish_extended_both',FI_EXT_BOTH)]
    puncbase=string.punctuation
    for (case,letters),digits,space,(pname,pchars,cats) in itertools.product(casegroups,(False,True),(False,True),list(punctuation_options(puncbase))):
        seq=letters+(string.digits if digits else '')+(' ' if space else '')+pchars
        e.add('Letter_digit_SPACE_category',case+'_digits%d_space%d_'%(digits,space)+pname,seq,
              {'letter_source':'Python ASCII plus six explicitly supplied Finnish letters','punctuation_source':UAX44_URL,'runtime_UCD':UCD_VERSION},
              {'letter_group':case,'digits':digits,'space':space,'punctuation_group':pname,'punctuation_categories':cats,
               'source_order':'letters, digits, SPACE, complete punctuation groups in Python punctuation order'})


    # Source-complete punctuation TYPE list; ASCII realization is declared, not
    # an alleged SFS byte repertoire. Basic/extended FI sets are both enumerated.
    for (case,letters),digits,space in itertools.product(casegroups,(False,True),(False,True)):
        seq=letters+(string.digits if digits else '')+(' ' if space else '')+FI_PUNCT
        e.add('Finnish_source_punctuation_types',case+'_digits%d_space%d_full13types'%(digits,space),seq,
              {'alphabet_source':FI_ALPHA_URL,'punctuation_types_source':FI_PUNCT_URL,
               'retrieved_date':DATE,'source_standard_reference':'SFS4600 via institute guidance; updated2023 for2022 standard'},
              {'letter_group':case,'digits':digits,'space':space,'punctuation_group':'full13types_ASCII_realization14',
               'type_realizations':list(FI_PUNCT_TYPES),'ASCII_realization_not_prescribed_source_encoding':True,
               'source_order':'letter component, digits, SPACE, full type list in source order'})


def parse_mapping(path):
    table={}
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        m=re.match(r'^\s*(0x[0-9A-Fa-f]+)\s+(0x[0-9A-Fa-f]+)',line)
        if m:
            b,u=map(lambda x:int(x,16),m.groups())
            if b in table: raise ValueError('duplicate mapping byte')
            if 0<=b<=255: table[b]=chr(u)
    return table


def acquire(out):
    receipts=[]
    for name,(codec,url) in MAPPINGS.items():
        p=out/'generated'/('mapping_'+name+'.txt')
        if p.exists():
            raw=p.read_bytes(); mode='existing exact source cache'
        else:
            req=urllib.request.Request(url,headers={'User-Agent':'Plaintext-inventory-source-audit/1.0'})
            with urllib.request.urlopen(req,timeout=30) as response: raw=response.read(262145)
            if len(raw)>262144: raise ValueError('source text size cap')
            raw.decode('utf-8-sig')
            p.write_bytes(raw); mode='official mapping text fetched; never executable'
        receipts.append({'name':name,'codec':codec,'url':url,'acquired_date':DATE,'mode':mode,**pin(p,'generated/'+p.name)})
    write_json(out/'generated'/'MAPPING_SOURCE_RECEIPTS.json',receipts)
    return receipts


def enumerate_codepages(e,out):
    tables={name:parse_mapping(out/'generated'/('mapping_'+name+'.txt')) for name in MAPPINGS}
    # Compare every byte against the runtime codec; undefined bytes stay undefined.
    comparison=[]
    for name,(codec,url) in MAPPINGS.items():
        t=tables[name]; checked=0
        for b in range(256):
            try: actual=bytes([b]).decode(codec)
            except UnicodeDecodeError: actual=None
            if actual!=t.get(b): raise AssertionError((name,b,actual,t.get(b)))
            checked+=1
        comparison.append({'source':name,'bytes_checked':checked,'defined':len(t),'undefined':256-len(t),'exact_match':True})
    tables['LATIN1_ALIAS']=tables['ISO8859_1']
    tables['ASCII']={b:chr(b) for b in range(128)}
    blocks=[('whole_byte',0,256),('whole_ASCII',0,128),('ASCII_printable',32,127),
            ('high_half',128,256),('C1_block',128,160),('high_graphic_block',160,256)]
    summaries=[]
    for name,t in tables.items():
        source=MAPPINGS.get(name,MAPPINGS['ISO8859_1'] if name=='LATIN1_ALIAS' else ('ascii',PYTHON_URL))[1]
        for block,lo,hi in blocks:
            raw=''.join(t[b] for b in range(lo,hi) if b in t)
            for fname,fn in [('raw',lambda x:x),('Cc_Cf_free',control_free),('Python_isprintable',printable)]:
                seq=fn(raw)
                meta={'byte_block':[lo,hi-1],'source_defined_bytes':sum(b in t for b in range(lo,hi)),
                      'undefined_bytes':[b for b in range(lo,hi) if b not in t],
                      'filter':fname,'excluded_codepoints':['U+%04X'%ord(c) for c in unique(raw) if c not in seq]}
                e.add('Codepage',name+'_'+block+'_'+fname,seq,{'source':source,'codec':name,'order':'encoded-byte order or codepoint'},meta)
                summaries.append({'codepage':name,'block':block,'filter':fname,'size':len(unique(seq)),
                                  'controls':len(controls(seq)),'undefined':len(meta['undefined_bytes'])})
    return comparison,summaries


def enumerate_keyboards(e,packet):
    summaries=[]
    for layout,record in packet['layouts'].items():
        names=list(record['layers'])
        for mask in range(1,1<<len(names)):
            selected=[n for i,n in enumerate(names) if mask>>i&1]
            points=[p for n in selected for p in record['layers'][n]['points']]
            dead=set(p for n in selected for p in record['layers'][n]['dead'])
            direct=unique(chr(p) for n in selected for p in record['layers'][n]['points'] if p not in record['layers'][n]['dead'] and not controls(chr(p)))
            spacing=unique(chr(p) for p in points if not controls(chr(p)))
            composed=unique(spacing+''.join(chr(p) for d in sorted(dead) for p in record['listed_dead_compositions'].get(str(d),[])))
            for mode,seq in [('direct',direct),('dead_spacing',spacing),('whole_listed_compositions',composed)]:
                meta={'layout':layout,'layers':selected,'mode':mode,
                      'dead_points':['U+%04X'%p for p in sorted(dead)],
                      'removed_control_points':sorted(set(p for p in points if controls(chr(p)))),
                      'direct_size':len(direct),'spacing_size':len(spacing),
                      'not_all_composed_typing_sequences':True,'historical_game_identity':False,
                      'source_order':'layer declaration order then displayed row first-occurrence; compositions use dead-codepoint order then listed source order'}
                e.add('Keyboard_complete_layers',layout+'_'+'+'.join(selected)+'_'+mode,seq,
                      {'url':record['url'],'receipt':KEYBOARD,'receipt_sha256':KEYBOARD_SHA},meta)
                summaries.append({'layout':layout,'layers':selected,'mode':mode,'size':len(seq),'dead':len(dead)})
        # Category selection from the COMPLETE base+Shift membership. Both direct
        # and spacing are declared whole policies; no individual dead-key subset.
        selected=('base','shift')
        points=[p for n in selected for p in record['layers'][n]['points']]
        direct=unique(chr(p) for n in selected for p in record['layers'][n]['points'] if p not in record['layers'][n]['dead'] and not controls(chr(p)))
        spacing=unique(chr(p) for p in points if not controls(chr(p)))
        for mode,base in [('direct',direct),('dead_spacing',spacing)]:
            upper=''.join(c for c in base if unicodedata.category(c)=='Lu')
            lower=''.join(c for c in base if unicodedata.category(c)=='Ll')
            groups=[('upper',upper),('lower',lower),('both',unique(upper+lower))]
            digits=''.join(c for c in base if unicodedata.category(c)=='Nd')
            punc=''.join(c for c in base if unicodedata.category(c).startswith('P') or c in string.punctuation)
            options=list(punctuation_options(punc))
            for (case,letters),with_digits,space,(pname,pchars,cats) in itertools.product(groups,(False,True),(False,True),options):
                chosen=set(letters+(digits if with_digits else '')+(' ' if space else '')+pchars)
                seq=''.join(c for c in base if c in chosen)
                e.add('Keyboard_baseShift_categories',layout+'_'+mode+'_'+case+'_digits%d_space%d_'%(with_digits,space)+pname,seq,
                      {'url':record['url'],'receipt':KEYBOARD,'category_source':UAX44_URL,'runtime_UCD':UCD_VERSION},
                      {'layout':layout,'mode':mode,'letter_group':case,'digits':with_digits,'space':space,
                       'punctuation_group':pname,'punctuation_categories':cats,
                       'full_base_shift_capacity':len(base),'source_order':'base row order followed by Shift row order, first occurrence',
                       'category_selection_not_complete_keyboard':True})
    return summaries


def local_inputs(root):
    pins=[pin(root/p,p) for p in DOCS]
    keyboard_path=root/KEYBOARD
    raw=keyboard_path.read_bytes()
    if sha(raw)!=KEYBOARD_SHA: raise ValueError('keyboard source pin mismatch')
    pins.append(pin(keyboard_path,KEYBOARD))
    rulepath=root/RULE_SOURCE
    rawrules=rulepath.read_bytes()
    if sha(rawrules)!=RULE_SOURCE_SHA: raise ValueError('institute definition receipt pin mismatch')
    rules=json.loads(rawrules)
    assert rules['finnish_letters']['basic']==FI_LOWER
    assert rules['finnish_letters']['extended']==FI_EXT_LOWER
    assert ''.join(rules['punctuation_types']['ASCII_realizations'])==FI_PUNCT
    pins.append(pin(rulepath,RULE_SOURCE))
    return pins,json.loads(raw)


def fixtures():
    assert len(string.punctuation)==32 and len(set(string.punctuation))==32
    assert len(string.ascii_letters)==52 and unique(string.ascii_letters)==string.ascii_letters
    assert control_free(string.whitespace)==' ' and len(string.printable)==100
    assert control_free(string.printable)==string.printable[:95]
    assert len(FI_UPPER)==29 and len(FI_LOWER)==29 and len(set(FI_BOTH))==58
    assert len(FI_EXT_UPPER)==31 and len(FI_EXT_LOWER)==31 and len(set(FI_EXT_BOTH))==62
    assert len(FI_PUNCT_TYPES)==13 and len(FI_PUNCT)==14 and len(set(FI_PUNCT))==14
    ascii_p={cat:''.join(c for c in string.punctuation if unicodedata.category(c)==cat) for cat in CATEGORIES}
    assert sum(map(len,ascii_p.values()))==23
    assert len(ascii_p['Po'])==15 and ascii_p['Pc']=='_' and ascii_p['Pd']=='-'
    options=list(punctuation_options(string.punctuation))
    assert len(options)==33
    assert len(set(chars for name,chars,cats in options))==33
    assert all(not controls(chars) for name,chars,cats in options)
    sample=Enumerator();sample.add('fixture','source-order','BAA ',{'fixture':True})
    assert sample.rows[0]['characters']==' AB' and sample.rows[1]['characters']=='BA '
    assert sample.rows[0]['size']==3 and not sample.survivors()
    return {'status':'PASS','assertions':'whole-group coverage, no duplicated symbols, exact control exclusion, independent orders, no83 resizing',
            'ASCII_punctuation_groups':{cat:{'size':len(s),'characters':s,'escaped':json.dumps(s,ensure_ascii=True)} for cat,s in ascii_p.items()},
            'ASCII_category_union_menu_count':len(options)}


def prepare(root,out):
    if sys.version_info[:2]!=(3,12) or unicodedata.unidata_version!=UCD_VERSION:
        raise RuntimeError('Requires Python3.12 and UCD15.0.0; no silently changed categories')
    out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True)
    if (out/'RESULT.json').exists(): raise RuntimeError('Refuse existing completed result; use a fresh --out')
    source=pathlib.Path(__file__).resolve()
    sourcepin=pin(source,'scripts/enumerate_plaintext_alphabets.py')
    (out/'generated'/'EXECUTED_SOURCE.py').write_bytes(source.read_bytes())
    pins,packet=local_inputs(root)
    write_json(out/'generated'/'KEYBOARD_LAYERS.json',packet)
    write_json(out/'generated'/'FINNISH_PRIMARY_DEFINITIONS.json', {
        'alphabet_url':FI_ALPHA_URL,'punctuation_url':FI_PUNCT_URL,'date':DATE,
        'source_access':'Official web documents read; raw HTML not cached. Enumeration literals are pinned here.',
        'basic_upper':FI_UPPER,'basic_lower':FI_LOWER,
        'extended_upper_source_order':FI_EXT_UPPER,'extended_lower_source_order':FI_EXT_LOWER,
        'punctuation_type_realizations_source_order':list(FI_PUNCT_TYPES),
        'punctuation_ASCII_realization':FI_PUNCT,
        'definition_sha256':sha((FI_UPPER+FI_LOWER+FI_EXT_UPPER+FI_EXT_LOWER+FI_PUNCT).encode('utf-8')),
        'caveat':'13 types are source-complete; ASCII glyph realization is explicit, not required by the collation standard. Current2023 guidance cites2022 SFS4600; no Noita attribution.'})
    runtime={'python':sys.version,'unicode_data_version':unicodedata.unidata_version,
             'string_character_definitions':pin(string.__file__),
             'string_constants':{n:getattr(string,n) for n in ('ascii_lowercase','ascii_uppercase','ascii_letters','digits','punctuation','whitespace','printable')}}
    inp={'date':DATE,'status':'PREPARED before inventory enumeration','source':sourcepin,'local_inputs':pins,
         'runtime':runtime,'official_mapping_source_allowlist':{n:u for n,(c,u) in MAPPINGS.items()},
         'primary_definition_urls':[PYTHON_URL,UAX44_URL,FI_ALPHA_URL,FI_PUNCT_URL,'https://www.unicode.org/reports/tr17/','https://learn.microsoft.com/en-us/globalization/windows-keyboard-layouts'],
         'membership_menu':{
             'ASCII':'all7bit,C0,graphical33..126,printable32..126,whole Cc/Cf-free7bit',
             'Python':'named string constants raw/control-free; all31 nonempty complete component unions',
             'letter_category':'9 whole ASCII/basic29FI/extended31FI case sets x2digits x2SPACE x33 whole punctuation options',
             'Finnish_type_punctuation':'Same9 case groups x2digits x2SPACE xwhole13 source types realized as14ASCII symbols',
             'codepage':'7 named codepage/alias definitions x6 whole byte blocks x3 whole filters',
             'keyboard':'all nonempty layer unions x direct/dead-spacing/whole-listed-compositions; base+Shift wholecase/digits/SPACE xeverypresent punctuation-category union plus full C-locale group',
             'order':'codepoint plus source/component/encoded-byte/row-layer first occurrence, no arbitrary permutations'},
         'selection':'Exactly83 unique Cc/Cf-free symbols; source-defined order; no truncation/padding/window selection.',
         'keyboard_caveat':packet['version_caveat'],
         'supplied_already_excluded_not_rerun':{'fonts':[11,35,96,240,242,255],'translation_characters':93},
         'access_counts':{'ciphertext':0,'cipher_runs':0,'font_or_translation_payloads':0,'private_fixture':0},
         'fixtures':fixtures(),
         'regeneration':{'acquire':'python scripts/enumerate_plaintext_alphabets.py --root . --out <FRESH_OUTPUT> --stage acquire',
                         'enumerate':'python scripts/enumerate_plaintext_alphabets.py --root . --out <FRESH_OUTPUT> --stage enumerate --note <NEW_NOTE.md>',
                         'offline':'Copy only manifest-pinned mapping_*.txt to FRESH_OUTPUT/generated before enumerate; exact keyboard receipt must be restored at its pinned path.'}}
    write_json(out/'INPUTS.json',inp)
    return inp,packet


def histogram(rows,field='size'):
    return dict(sorted(collections.Counter(str(r[field]) for r in rows).items(),key=lambda x:int(x[0]) if x[0].isdigit() else x[0]))


def generated_manifest(out):
    # Only exact generated filenames created by this helper; no directory scans.
    names=['EXECUTED_SOURCE.py','KEYBOARD_LAYERS.json','FINNISH_PRIMARY_DEFINITIONS.json','MAPPING_SOURCE_RECEIPTS.json','ALL_INVENTORIES.json','SURVIVING_ALPHABETS.json','CODEPAGE_CHECKS.json','KEYBOARD_CAPACITIES.json']
    names+=['mapping_'+name+'.txt' for name in MAPPINGS]
    return [pin(out/'generated'/n,'generated/'+n) for n in names]


def render_note(result):
    lines=['# Plaintext alphabet inventory - October 11, 2026','',
           'This is source-only enumeration before another cipher attempt. No Eye inputs, font or translation payloads were opened; no cipher was executed. Exactly83 is a capacity requirement, not evidence that the developer used an inventory.','',
           'The complete standard ASCII/Python, codepage and whole keyboard inventories yield no83-symbol alphabet. Retained candidates include a whole Finnish institute punctuation-type list with explicit ASCII realization, plus the complete predeclared menu of whole Unicode punctuation-category unions; their provenance and typing/prose limitations remain explicit.','',
           '## Declared menu and counts','',
           '| Family | Membership declarations | Ordered declarations | Exact83 declarations |','|---|---:|---:|---:|']
    for family,row in result['family_counts'].items():
        lines.append('| %s | %d | %d | %d |'%(family,row['membership_declarations'],row['ordered_declarations'],row['exact83_ordered_declarations']))
    c=result['counts']
    lines += ['', 'Total: %d membership declarations / %d ordered declarations; %d distinct memberships and %d distinct orders. Retained: %d memberships / %d distinct ordered alphabets (%d equivalent retained declaration aliases). All rejected sizes and the complete declared menu are in the manifest-pinned ignored ALL_INVENTORIES.json.'%(c['membership_declarations'],c['ordered_declarations'],c['distinct_memberships'],c['distinct_ordered_inventories'],c['retained_memberships'],c['retained_ordered_alphabets'],c['retained_alias_declarations']), '',
              'Python constants use Python3.12.10 and Unicode categories use runtime UCD15.0.0. Python punctuation is the complete32-character C-locale group; string.printable has100 characters including five controls and becomes95 after whole control exclusion. [Python3.12 string constants](%s).'%PYTHON_URL, '',
              'P is the union of Pc,Pd,Pe,Pi,Pf,Po,Ps. In ASCII, nonempty sizes are Pc1,Pd1,Pe3,Po15,Ps3; Pi/Pf are empty. Every union of the five nonempty groups (including none) was enumerated, plus the complete C-locale punctuation group. The current Unicode18 report supplies category semantics; actual classification is pinned to UCD15.0.0. Po includes symbol-like ASCII characters such as @,#,%%,&, so a category subset is a systematic hypothesis, not a natural keyboard standard. [Unicode UAX44](%s).'%UAX44_URL, '',
              'The basic29 Finnish sets mean ASCII letters plus exactly the supplied six characters \u00c5\u00c4\u00d6\u00e5\u00e4\u00f6. The primary institute alphabet also lists parenthetical \u0161/\u017e, explicitly included nationally; extended31 upper/lower/both sets were enumerated separately in source S/Z positions. Neither is an exhaustive Unicode inventory for names or loanwords. [Finnish institute alphabet](https://kielitoimistonohjepankki.fi/ohje/aakkoset/).', '',
              'The institute collation guidance independently lists13 punctuation types. All were retained, using the explicit14-character ASCII realizations of comma,period,colon,semicolon,parentheses,quotationmark,apostrophe,exclamation,question,hyphen,slash,underscore,backslash. Parentheses contribute two characters. Curly variants/dashes in examples are not silently substituted. The2023 page cites the2022 SFS4600 standard; this is modern collation guidance, not a cipher alphabet or historical Noita statement. [Finnish institute punctuation types](https://kielitoimistonohjepankki.fi/ohje/aakkostus-merkit/).', '',
              '## Exact83 ordered candidates','',
              'Each escaped JSON string below is the complete ordered inventory. RESULT.json and generated/SURVIVING_ALPHABETS.json also store every U+codepoint, UTF8 SHA256, source definition and alias. Different orders are distinct candidates.','']
    for a in result['alphabets']:
        r=a['representative']
        lines += ['### '+a['alphabet_id'], '',
                  'Definition: `%s`; order `%s`; membership `%s`; SPACE `%s`.'%(r['name'],r['order'],a['membership_id'],a['space_present']), '',
                  '```json',a['escaped'],'```','',
                  'Inventory UTF8 SHA256: `'+a['inventory_utf8_sha256']+'`.', '',
                  ' '.join(a['caveats']),'']
    lines += ['## Standard capacities and limitations','',
              '| Inventory | Unique symbols |','|---|---:|',
              '| ASCII graphical33..126 |94|','| ASCII printable32..126 / control-free7bit |95|',
              '| Python uppercase/lowercase |26 each|','| Python both-case letters |52|',
              '| Supplied Finnish uppercase/lowercase |29 each|','| Basic29 Finnish both-case letters |58|','| Extended31 Finnish both-case letters |62|','| Whole13 punctuation types, explicit ASCII realizations |14|',
              '| ASCII bothcase + digits + full punctuation, no SPACE / SPACE |94 /95|',
              '| Finnish bothcase + digits + full punctuation, no SPACE / SPACE |100 /101|','',
              'Codepages are independently checked against all256 literal mappings from official Unicode-hosted tables. Undefined bytes remain undefined and count as a source-capacity caveat; no replacement glyphs are inserted. Only whole0..255,0..127,32..126,128..255,128..159,160..255 blocks and raw/Cc-Cf-free/Python-isprintable filters were used. CP437 low bytes follow the Unicode mapping controls, not alternative screen-glyph folklore. Latin1 and ISO8859-1 aliases are retained as provenance, then deduplicated. [CP1252](%s), [CP850](%s), [CP437](%s), [ISO8859-1](%s), [ISO8859-15](%s).'%tuple(MAPPINGS[n][1] for n in ('CP1252','CP850','CP437','ISO8859_1','ISO8859_15')), '',
              'US direct base+Shift gives95. Finnish complete four-level union gives104 direct symbols and109 including dead spacing marks; whole listed dead compositions are a separate capacity policy. Full modifier-layer unions were enumerated with no selective keys. Category-filtered base+Shift hypotheses are explicitly separate from the complete keyboard. Current Microsoft diagrams are Windows11 Enterprise26H2, not authenticated2020 Noita keyboards. CapsLock variants and arbitrary composed typing sequences remain outside this bounded inventory. [Microsoft keyboard index](https://learn.microsoft.com/en-us/globalization/windows-keyboard-layouts), [US diagram](https://learn.microsoft.com/en-us/globalization/keyboards/kbdus_7.html), [Finnish diagram](https://learn.microsoft.com/en-us/globalization/keyboards/kbdfi.html).','',
              'The user-supplied font capacities11/35/96/240/242/255 and English translation93 were recorded as already excluded and not rerun. Archive/font/runtime usage and historical developer alphabet choice remain unexamined.', '',
              '## Reproduction','',
              'Dependencies: Python3.12 standard library, runtime Unicode15.0.0, the pinned primary keyboard-layer receipt. Official mapping texts are data only and never executed. Use a fresh output directory; restoration URLs/raw hashes are in INPUTS.json and generated_manifest.','',
              '```text',
              'python scripts/enumerate_plaintext_alphabets.py --root . --out results/plaintext_alphabets_REGEN --stage acquire',
              'python scripts/enumerate_plaintext_alphabets.py --root . --out results/plaintext_alphabets_REGEN --stage enumerate --note notes/PLAINTEXT_ALPHABETS_REGEN.md',
              '```','',
              'For offline regeneration, restore only the exact five manifest-pinned mapping text files under the new generated directory. No cipher/null/key-fitting experiment is included.']
    return '\n'.join(lines)+'\n'


def run(root,out,note):
    inp,packet=prepare(root,out)
    receipts=acquire(out)
    e=Enumerator();enumerate_basics(e)
    comparisons,codepages=enumerate_codepages(e,out)
    keyboard_summaries=enumerate_keyboards(e,packet)
    survivors=e.survivors()
    # Complete modifier sets and standard whole ranges must not be mistaken for
    # category-subset survivors. The condition itself has no source authorship.
    write_json(out/'generated'/'ALL_INVENTORIES.json',e.rows)
    write_json(out/'generated'/'SURVIVING_ALPHABETS.json',survivors)

    registry={'schema':'plaintext_alphabet_registry_v1','date':DATE,
              'status':'source-enumerated candidate inventories;0ciphertext0ciphertrials',
              'ordered_alphabet_count':len(survivors),
              'distinct_membership_count':len({a['membership_id'] for a in survivors}),
              'primary_order':'codepoint; source-original orders separate stable IDs','alphabets':[]}
    for a in survivors:
        rep=a['representative']
        registry['alphabets'].append({'id':a['alphabet_id'],'characters':a['characters'],
            'codepoints':a['codepoints'],'size':a['size'],'membership_id':a['membership_id'],
            'ordering':rep['order'],'definition':rep['name'],'family':rep['family'],
            'metadata':rep['metadata'],'UTF8_sha256':a['inventory_utf8_sha256'],
            'space_present':a['space_present'],'caveats':a['caveats']})
    write_json(out/'ALPHABETS.json',registry)

    write_json(out/'generated'/'CODEPAGE_CHECKS.json',{'runtime_matches':comparisons,'whole_blocks':codepages})
    write_json(out/'generated'/'KEYBOARD_CAPACITIES.json',keyboard_summaries)
    families={}
    for family in dict.fromkeys(r['family'] for r in e.rows):
        rows=[r for r in e.rows if r['family']==family]
        families[family]={'membership_declarations':len(rows)//2,'ordered_declarations':len(rows),
                          'exact83_ordered_declarations':sum(r['eligible_exact83'] for r in rows),
                          'all_size_histogram':histogram(rows)}
    retained=[r for r in e.rows if r['eligible_exact83']]
    result={'date':DATE,'status':'READY inventories; no cipher SIGNAL or solution claim',
            'counts':{'membership_declarations':len(e.rows)//2,'ordered_declarations':len(e.rows),
                      'distinct_memberships':len(e.memberships),'distinct_ordered_inventories':len(e.ordered),
                      'retained_memberships':len({a['membership_id'] for a in survivors}),
                      'retained_ordered_alphabets':len(survivors),
                      'retained_ordered_declarations':len(retained),
                      'retained_alias_declarations':len(retained)-len(survivors),
                      'rejected_ordered_declarations':len(e.rows)-len(retained),
                      'ciphertext_accesses':0,'cipher_trials':0,'nulls':0,'private_or_asset_accesses':0},
            'all_ordered_size_histogram':histogram(e.rows),'family_counts':families,'alphabets':survivors,
            'codepage_source_checks':comparisons,
            'keyboard_source_pin':next(p for p in inp['local_inputs'] if p['path']==KEYBOARD),
            'institute_source_pin':next(p for p in inp['local_inputs'] if p['path']==RULE_SOURCE),
            'standard_full_inventory_survivors':sum(r['eligible_exact83'] for r in e.rows if r['family'] not in ('Letter_digit_SPACE_category','Keyboard_baseShift_categories','Finnish_source_punctuation_types')),
            'source':inp['source'],'source_acquisition':receipts,
            'limitations':['Complete standard ranges/layers produce no83 alphabet; a whole institute-punctuation-type combination and systematic category candidates have no Noita authorship evidence.',
                           'No candidate evaluated against ciphertext. No selected alphabet or plaintext inference.',
                           'Current keyboard diagrams/UCD runtime are not historical2020 game attestations.',
                           'Basic29 and extended31 Finnish letter sets both enumerated; ASCII realizations of punctuation types are an explicit experimental choice.',
                           'No shifted byte windows, individual key picks, padding, truncation, selective punctuation or artifact payloads.'],
            'generated_manifest':generated_manifest(out),'regeneration':inp['regeneration']}
    if note:
        note.parent.mkdir(parents=True,exist_ok=True)
        note.write_text(render_note(result),encoding='utf-8',newline='\n')
        result['note']=pin(note,'notes/PLAINTEXT_ALPHABETS.md')
    inp['official_mapping_acquisition_receipts']=receipts
    write_json(out/'INPUTS.json',inp)
    write_json(out/'RESULT.json',result)
    print(json.dumps({'counts':result['counts'],'family_counts':families,'alphabets':[{'id':a['alphabet_id'],'definition':a['representative'],'space':a['space_present']} for a in survivors]},ensure_ascii=True,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=pathlib.Path,required=True)
    parser.add_argument('--out',type=pathlib.Path,required=True)
    parser.add_argument('--stage',choices=('acquire','enumerate'),required=True)
    parser.add_argument('--note',type=pathlib.Path)
    args=parser.parse_args()
    root=args.root.resolve();out=args.out.resolve()
    if args.stage=='acquire':
        out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True)
        if (out/'RESULT.json').exists(): raise RuntimeError('Refuse modifying completed result; use a fresh --out')
        print(json.dumps(acquire(out),indent=2))
    else: run(root,out,args.note.resolve() if args.note else None)


if __name__=='__main__':
    main()
