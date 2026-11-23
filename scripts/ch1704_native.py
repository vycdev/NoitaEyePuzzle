"""Run the archived prefix propagator in the single puzzle worker."""

import ctypes
from dataclasses import replace
import os
import sys

from cs1464_engine import prefix_packet
from ft1578_runtime import ROOT, read

WORK = ROOT / "generated/corehit57_1704"
NATIVE_SOURCE = ROOT / "scripts/mb1405_decode.cpp"
NATIVE_COPY = WORK / "ch1704_root.cpp"
NATIVE_LIBRARY = WORK / "ch1704_root.dylib"
NATIVE_SECONDS = 6


def build():
    code = NATIVE_SOURCE.read_text()
    for old, new in (
        ("for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)",
         "for(int p=0;p<a+states;++p)for(int r=0;r<n;++r)"),
        ("readers[x]=(n==83&&a==27)?3*x:n*x/a;", "readers[x]=n*x/a;"),
        ("int main(int argc,char**argv)", 'extern "C" int ch1704_root(int argc,char**argv)'),
    ):
        assert code.count(old) == 1
        code = code.replace(old, new)
    for marker, tail in (("::lp.resize(", 'throw runtime_error("bad LM");'),
                         ("slp.resize(sz);", 'throw runtime_error("bad S model");')):
        assert code.count(marker) == code.count(tail) == 1
        begin = code.index(marker)
        end = code.index(tail, begin) + len(tail)
        code = code[:begin] + "if(!root_only){" + code[begin:end] + "}" + code[end:]
    NATIVE_COPY.write_text(code)
    command = ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
               "-dynamiclib", "-I", str(ROOT / "scripts"), str(NATIVE_COPY), "-o", str(NATIVE_LIBRARY)]
    os.execvp(command[0], command)


class NativeRoot:
    def __init__(self, scratch):
        self.request = scratch.with_suffix(".prefix")
        self.response = scratch.with_suffix(".root.json")
        self.files = [NATIVE_LIBRARY, self.request, self.response]
        self.run = ctypes.CDLL(str(NATIVE_LIBRARY)).ch1704_root
        self.run.argtypes = (ctypes.c_int, ctypes.POINTER(ctypes.c_char_p))
        self.run.restype = ctypes.c_int

    def propagate(self, case, first, active, cap=NATIVE_SECONDS):
        fixed = replace(case, moves=case.moves | {x: first[x] for x in active},
                        lm="-", source_model="-")
        prefix_packet(fixed, self.request, cap)
        argv = (ctypes.c_char_p * 4)(b"ch1704_root", os.fsencode(self.request),
                                     os.fsencode(self.response), b"root")
        if self.run(len(argv), argv) != 0:
            raise RuntimeError("Native prefix propagator failed")
        result = read(self.response)
        if result["status"] == "CAPPED":
            return None
        assert result["root_complete"]
        assert result["status"] == ("ROOT_COMPLETE" if result["root_consistent"] else "UNSAT")
        return result


if __name__ == "__main__":
    assert sys.argv[1:] == ["build"]
    build()
