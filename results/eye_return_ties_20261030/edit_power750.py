from common750 import *
p=P/'power750.py';s=p.read_text().replace('from common747 import *','from common750 import *').replace('from analysis747 import','from analysis750 import').replace('747090000','750090000');p.write_text(s)
