"""CPU-only initializer branch verification; NEVER starts the game process.

Loads installed PE bytes into an isolated Unicorn x86 address space. Only
the constant-array construction region is executed. std::vector push_back is
replaced by a bounded local-memory append; all other external targets abort.
Stops before base-7 unpacking/rendering and compares every constructed word
with the independently archived corpus. Requires local Noita and Unicorn.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

from corpus import ROOT, NAMES, parse_constants
from game_assets import executable_audit


def run_branch(data: bytes, audit: dict, panel: int, coords: tuple[int, int]) -> dict:
    import unicorn
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP, UC_X86_REG_EBP
    base = audit["image_base"]
    text = next(s for s in audit["sections"] if s["name"] == ".text")
    stop_file = data.find(b"\xc6\x45\xbc\x00\x33\xf6", audit["last_low_file_offset"], audit["last_low_file_offset"] + 256)
    if stop_file < 0:
        raise ValueError("shared construction/unpack boundary not found")
    start = audit["initializer_va"]
    stop = base + text["rva"] + stop_file - text["raw_offset"]
    # This build's common push_back target is derived from the first CALL
    # following the first low-word move, rather than hardcoded by address.
    lo = audit["first_low_file_offset"]
    call_file = data.find(b"\xe8", lo + 7, lo + 40)
    if call_file < 0:
        raise ValueError("vector append call not found")
    call_va = base + text["rva"] + call_file - text["raw_offset"]
    append_target = call_va + 5 + struct.unpack_from("<i", data, call_file + 1)[0]
    mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_32)
    image_size = max(s["rva"] + max(s["raw_size"], s["virtual_size"]) for s in audit["sections"])
    mu.mem_map(base, (image_size + 4095) // 4096 * 4096)
    for section in audit["sections"]:
        off, size = section["raw_offset"], section["raw_size"]
        if size:
            mu.mem_write(base + section["rva"], data[off:off + size])
    mu.mem_map(0, 4096)  # fs:[0] exception-chain memory, entirely simulated
    stack, heap = 0x20000000, 0x21000000
    mu.mem_map(stack, 0x10000)
    mu.mem_map(heap, 0x10000)
    sp = stack + 0xf000
    mu.mem_write(sp, struct.pack("<2I", stack, panel))
    mu.reg_write(UC_X86_REG_ESP, sp)
    mu.reg_write(UC_X86_REG_ECX, coords[0] & 0xffffffff)
    mu.reg_write(UC_X86_REG_EDX, coords[1] & 0xffffffff)
    state = {"instructions": 0, "append_calls": 0, "reached_boundary": False, "error": None}
    def read_u32(address):
        return struct.unpack("<I", mu.mem_read(address, 4))[0]
    def hook(engine, address, size, user):
        state["instructions"] += 1
        if address == stop:
            state["reached_boundary"] = True
            engine.emu_stop()
            return
        if address == append_target:
            state["append_calls"] += 1
            esp = engine.reg_read(UC_X86_REG_ESP)
            obj = engine.reg_read(UC_X86_REG_ECX)
            ret, ptr = struct.unpack("<2I", engine.mem_read(esp, 8))
            begin, end, capacity = struct.unpack("<3I", engine.mem_read(obj, 12))
            if begin == 0:
                begin = end = heap
                capacity = heap + 0x1000
            if not heap <= begin <= end < capacity <= heap + 0x10000:
                state["error"] = "invalid simulated vector bounds"
                engine.emu_stop()
                return
            engine.mem_write(end, bytes(engine.mem_read(ptr, 8)))
            engine.mem_write(obj, struct.pack("<3I", begin, end + 8, capacity))
            engine.reg_write(UC_X86_REG_EAX, 0)
            engine.reg_write(UC_X86_REG_ESP, esp + 8)  # thiscall push_back pops its4-byte arg
            engine.reg_write(UC_X86_REG_EIP, ret)
            return
        if not start <= address < stop:
            state["error"] = f"unmodeled external target {address:#x}"
            engine.emu_stop()
    mu.hook_add(unicorn.UC_HOOK_CODE, hook)
    mu.emu_start(start, stop + 1, timeout=2000000, count=10000)
    if state["error"] or not state["reached_boundary"]:
        raise ValueError(f"branch{panel} verification stopped: {state}")
    frame = mu.reg_read(UC_X86_REG_EBP)
    begin, end, capacity = struct.unpack("<3I", mu.mem_read(frame - 0x58, 12))
    payload = bytes(mu.mem_read(begin, end - begin)) if begin else b""
    state.update(panel=panel, coords=coords, packed_bytes_sha256=hashlib.sha256(payload).hexdigest(),
                 pairs=[list(p) for p in struct.iter_unpack("<2I", payload)],
                 start_va=start, stop_va=stop, append_target_va=append_target)
    return state


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("--deps", type=Path)
    args = parser.parse_args()
    if args.deps:
        sys.path.insert(0, str(args.deps.resolve()))
    import unicorn
    from importlib.metadata import version
    data = args.executable.read_bytes()
    groups = parse_constants((ROOT / "data/raw/xkeeper_noita_eyes.php").read_text("utf-8"))
    audit = executable_audit(data, groups)
    coordinate_controls = [(0, 0), (71680, 65), (-51248, -16384)]
    branches = []
    for panel, expected in enumerate(groups):
        for coords in coordinate_controls:
            result = run_branch(data, audit, panel, coords)
            if result["pairs"] != [list(p) for p in expected]:
                raise ValueError(f"constructed constants differ for {NAMES[panel]} {coords}")
            result["matches_archived_constants"] = True
            branches.append(result)
    result = {"status": "CPU EMULATION OF CONSTANT CONSTRUCTION ONLY; not body decryption",
              "executable_sha256": audit["sha256"], "unicorn_distribution_version": version("unicorn"),
              "unicorn_api_version": unicorn.__version__, "coordinate_controls": coordinate_controls,
              "all9_branches_match": True, "runs": branches,
              "scope": ["Native initializer bytes are emulated through every panel branch in isolated memory.",
                        "Only the vector push_back helper is substituted; inline writes and zero high words are executed.",
                        "Every constructed word matches the archived decoder, with three coordinate controls.",
                        "Stops before base7 unpacking, renderer, callers, exception handlers or game state.",
                        "Not stock-build authentication; local executable may include installed patches."]}
    (ROOT / "results/native_initializer_emulation.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"all9_branches_match": True, "runs": len(branches),
                      "unicorn": version("unicorn"), "instruction_counts": [r["instructions"] for r in branches[::3]]}, indent=2))


if __name__ == "__main__":
    main()
