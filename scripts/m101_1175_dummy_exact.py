"""Byte-exact200MiB own-child control; corrects the copied16MiBchunk rounding."""
import sys,time
sys.dont_write_bytecode=True
pages=[bytearray(16*1024**2) for _ in range(12)]+[bytearray(8*1024**2)]
assert sum(map(len,pages))==200*1024**2
time.sleep(1)
