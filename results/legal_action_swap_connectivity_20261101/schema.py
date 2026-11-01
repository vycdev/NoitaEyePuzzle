"""Shared literal recipe/schema only. No A/B/C scientific kernel."""
FULL = {'tiny': [[3,2],[4,2],[5,2],[6,2]], 'native': True,
        'words': [[],[0],[1],[0,0],[0,1],[1,0],[1,1]], 'names':[0,1]}
SMALL = {'tiny': [[3,2]], 'native': False, 'words': FULL['words'], 'names':[0,1]}
STREAMS = ['graph','paths','physical','inverse','replay','observer','decision',
           'report','parsed','C']
ROUTE = ['construct_graph','construct_paths','construct_physical',
         'inverse','replay','observer','decision','serialize_report',
         'parse_entire_report','consume_C','seal']
LIMITS = {'cpu':1200, 'occ':2000000, 'coord':160000000,
          'scalar':200000000, 'bytes':2000000000}
# Bounds are derived/checked against actual schema/call sites by arithmetic.py.
FULL_ALLOWANCE = {'cpu':40, 'occ':110000, 'coord':9000000,
                  'scalar':11800000, 'bytes':110000000}
FIXED = {'preparation':{'cpu':160,'occ':40000,'coord':2000000,'scalar':2000000,'bytes':60000000},
         'controls':{'cpu':100,'occ':100000,'coord':10000000,'scalar':6000000,'bytes':80000000},
         'delivery':{'cpu':190,'occ':40000,'coord':2000000,'scalar':2000000,'bytes':60000000}}
CATALOGUES = ['coldA','coldB','mutant1','mutant2','mainA','mainB']
ADDITIONAL_UNUSED = 8
PARSER_PASSES = 3
PREPARATIONS = 1

def recipe_copy(x):
    import copy
    return copy.deepcopy(x)
