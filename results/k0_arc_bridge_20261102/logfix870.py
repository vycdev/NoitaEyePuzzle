from common870 import *
z=read(D/'REPAIRS.json');z['non_value_repairs'].append(dict(utc=utc(),issue=sys.argv[1],scientific_values_changed=False));write(D/'REPAIRS.json',z)
