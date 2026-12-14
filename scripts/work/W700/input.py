"""Supply the two-source verified packet to standalone C++ programs."""
from tape import check_deal,data,from_csv

check_deal()
wires=from_csv()
assert wires==data()
for line in wires:
    print(len(line),*line)
