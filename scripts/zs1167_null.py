"""Timed matched-null construction from the one owned imported puzzle cache."""
from zs1167_inputs import *
ct=read(sys.argv[1])['ciphertext'];seed=int(sys.argv[3]);x=parent_null(ct,seed);assert parent_null(ct,seed)==x;write(sys.argv[2],x)
