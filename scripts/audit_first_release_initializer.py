"""Replay the observed initializer's local stores/branches, never its callees.

This is a post-inspection audit of a fixed disassembly, not a general emulator,
blind prediction, cipher decoder, or execution of the downloaded program.
"""
import hashlib
import json
from pathlib import Path
import re

import compare_historical_payload as core

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/historical_first_release_v1'
ASM = OUT / 'generated/retail_initializer.asm'
ASM_SHA = 'f97aacb12e8c283ec5d7c1496b3567cfc7cb41641291df09b134841804acfe27'
EXE = OUT / 'generated/payload-2326595580679356504/noita.exe'
EXE_SHA = 'c3c7d0c132033a8282ef4a6106f6f53e8bbf59cb991298eb309969b126c4e965'
START, STOP, CALL = 0x5a7c66, 0x5a8baf, 0x792260
LOW, HIGH, VECTOR = '[ebp - 0x4c]', '[ebp - 0x48]', '[ebp - 0x58]'


def pinned(path, digest):
    data = core.read_exact(path)
    assert hashlib.sha256(data).hexdigest() == digest, str(path)
    return data


def audit():
    text = pinned(ASM, ASM_SHA).decode('utf-8')
    executable = pinned(EXE, EXE_SHA)
    reference = json.loads(pinned(core.REFERENCE, core.REFERENCE_SHA))
    instructions = {}
    pattern = re.compile(r'^\s*([0-9a-f]+):\s+((?:[0-9a-f]{2}\s+)+)\t(\S+)(?:\t(.*))?$')
    for line in text.splitlines():
        match = pattern.match(line)
        if not match:
            continue
        va = int(match[1], 16)
        if not 0x5a7c20 <= va < 0x5a8d3a:
            continue
        raw = bytes.fromhex(match[2])
        offset = 1732640 + va - 0x5a7c20
        assert executable[offset:offset + len(raw)] == raw
        instructions[va] = (va + len(raw), match[3], (match[4] or '').split(' <')[0])
    assert instructions[0x5a8d39][1] == 'ret'
    unknown = object()
    rows = []
    for selector, expected in enumerate(reference['binaries']['noita.exe']['eye_constants']):
        registers = {'eax': unknown, 'ecx': unknown, 'edx': unknown}
        values = {LOW: unknown, HIGH: unknown}
        pending, pairs, zero_sites = [], [], []
        equal, pc = None, START
        high_site = None
        for steps in range(1000):
            if pc == STOP:
                break
            next_pc, op, arg = instructions[pc]
            if op == 'mov':
                dest, src = arg.split(', ')
                if dest == 'eax' and src == 'dword ptr [ebp + 0x8]':
                    registers['eax'] = selector
                elif dest in ('dword ptr ' + LOW, 'dword ptr ' + HIGH):
                    values[dest.removeprefix('dword ptr ')] = int(src, 16)
                    if dest == 'dword ptr ' + HIGH:
                        high_site = pc
                elif dest == 'dword ptr [ebp - 0x4]' and src == '0x0':
                    pass  # Exception bookkeeping; no selector/pair effect.
                else:
                    raise AssertionError((hex(pc), op, arg))
            elif op == 'lea':
                dest, src = arg.split(', ')
                assert dest in registers and src in (LOW, VECTOR)
                registers[dest] = src
            elif op in ('test', 'cmp'):
                left, right = arg.split(', ')
                assert left == 'eax' and isinstance(registers[left], int)
                assert (op == 'test' and right == 'eax') or (op == 'cmp' and right.startswith('0x'))
                equal = registers[left] == (0 if op == 'test' else int(right, 16))
            elif op == 'jne':
                assert equal is not None
                if not equal:
                    next_pc = int(arg, 16)
            elif op == 'jmp':
                next_pc = int(arg, 16)
            elif op == 'push':
                assert arg == 'eax'
                pending.append(registers[arg])
            elif op == 'call':
                assert int(arg, 16) == CALL
                assert pending == [LOW] and registers['ecx'] == VECTOR
                assert all(isinstance(values[x], int) for x in (LOW, HIGH))
                pairs.append([values[LOW], values[HIGH]])
                if values[HIGH] == 0:
                    zero_sites.append({'pair_index': len(pairs) - 1, 'high_store_va': hex(high_site), 'call_va': hex(pc)})
                pending.clear()
                # Do not assume pointed-to local values or volatile registers survive.
                values = {LOW: unknown, HIGH: unknown}
                registers = dict.fromkeys(registers, unknown)
                equal = None
            else:
                raise AssertionError((hex(pc), op, arg))
            pc = next_pc
        else:
            raise AssertionError('bounded local trace exhausted')
        assert not pending and pairs == expected['pairs'], expected['message']
        rows.append({'selector': selector, 'message': expected['message'], 'pair_count': len(pairs),
                     'ordered_pairs_match': True, 'zero_high_stores': zero_sites, 'local_instructions': steps})
    return {'status': 'ALL_NINE_LOCAL_CALL_ARGUMENT_SEQUENCES_MATCH', 'messages': rows,
            'pair_count': sum(x['pair_count'] for x in rows), 'asm_sha256': ASM_SHA,
            'executable_sha256': EXE_SHA, 'source_sha256': core.sha(Path(__file__).read_bytes()),
            'method': 'Post-inspection bounded local store/branch trace; disassembled bytes checked against the pinned executable. Calls are recorded, not executed. Every low/high value is forgotten after each call.',
            'limits': ['Nine ordered sequences of150 packed constants are present at the identified call sites.',
                       'Callee implementations, pointer retention/copying, caller reachability and complete runtime output are not verified.',
                       'This is historical stored-data evidence, not plaintext/key recovery, a fresh ninth-message test, or a novelty claim.']}


if __name__ == '__main__':
    result = audit()
    with core.checked_path(OUT / 'INITIALIZER_AUDIT.json').open('x', encoding='utf-8', newline='\n') as output:
        output.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
