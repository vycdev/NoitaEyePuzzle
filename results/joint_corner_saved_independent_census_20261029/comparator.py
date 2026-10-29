"""Comparison of sealed computed rows against independently recomputed records."""
import math

def differences(row,reference):
    result=[]
    def walk(a,b,path):
        if isinstance(a,dict) and isinstance(b,dict):
            for k in sorted(a.keys()|b.keys()):
                if k not in a or k not in b:result.append(path+'.'+k+': missing')
                else:walk(a[k],b[k],path+'.'+k)
        elif isinstance(a,list) and isinstance(b,list):
            if len(a)!=len(b):result.append(path+': length')
            else:
                for i,(x,y) in enumerate(zip(a,b)):walk(x,y,f'{path}[{i}]')
        elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
            if not math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-10):result.append(path+': numeric')
        elif a!=b:result.append(path+': value')
    walk(row,reference,'row');return result
