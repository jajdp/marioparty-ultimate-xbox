#!/usr/bin/env python3
"""Mario Party 1's background decoder, for the program itself.

Mario Party Ultimate has a second program (mp1/MarioPartyUltimate_MP1.exe) decode Mario Party 1's backgrounds on the first
start. A console app can't start another program, so here the two functions that do it (func_8007FAC0, its tables, and
func_8007F54C, a tile) and whatever they call are taken out of Mario Party 1's own recompiled code, under names of their
own, into src/src/game/mp1_hvq.c, which src/src/game/mp1_backgrounds.cpp runs on a small memory of its own.

    python gen_mp1_hvq.py <Mario Party Ultimate's folder>      (after engines/mp1's recompile step)

What it writes comes from your ROM: like RecompiledFuncs, it belongs in no repository.
"""
import glob
import os
import re
import sys

ROOTS = ('func_8007FAC0', 'func_8007F54C')
START = re.compile(r'^RECOMP_FUNC void (\w+)\(uint8_t\* ?rdram, recomp_context\* ?ctx\) \{$', re.M)
CALL = re.compile(r'\b(\w+)\(rdram, ctx\)')


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    root = sys.argv[1]
    where = {}  # function -> its text
    for name in sorted(glob.glob(os.path.join(root, 'engines', 'mp1', 'RecompiledFuncs', '*.c'))):
        text = open(name, encoding='utf-8').read()
        marks = list(START.finditer(text))
        for k, m in enumerate(marks):
            end = marks[k + 1].start() if k + 1 < len(marks) else len(text)
            where[m[1]] = text[m.start():end].rstrip()
    for r in ROOTS:
        if r not in where:
            sys.exit(f'{r} is not in engines/mp1/RecompiledFuncs: run its recompile step first')

    order, todo = [], list(ROOTS)
    while todo:
        f = todo.pop()
        if f in order:
            continue
        order.append(f)
        body = where[f].split('\n', 1)[1]
        for c in CALL.findall(body):
            if c not in where:
                sys.exit(f'{f} calls {c}, which is not a function of the game')
            todo.append(c)
        if re.search(r'LOOKUP_FUNC|get_function|switch_error|pause_self|cop0|\bdo_rom', body):
            sys.exit(f'{f} calls through a pointer or into the system: it can\'t be taken out on its own')

    out = ['// Made by gen_mp1_hvq.py from Mario Party 1\'s recompiled code (your ROM): not for any repository.',
           '#include "recomp.h"', '']
    out += [f'static void mp1hvq_{f}(uint8_t* rdram, recomp_context* ctx);' for f in order]
    out.append('')
    for f in order:
        text = where[f].replace(f'RECOMP_FUNC void {f}(', f'static void mp1hvq_{f}(', 1)
        text = re.sub(r'^\s*RECOMP_FUNC_ENTRY\(\w+\);?\s*$\n?', '', text, flags=re.M)
        text = CALL.sub(lambda m: f'mp1hvq_{m[1]}(rdram, ctx)', text)
        out += [text, '']
    out += [f'void mp1hvq_tables(uint8_t* rdram, recomp_context* ctx) {{ mp1hvq_{ROOTS[0]}(rdram, ctx); }}',
            f'void mp1hvq_tile(uint8_t* rdram, recomp_context* ctx) {{ mp1hvq_{ROOTS[1]}(rdram, ctx); }}', '']
    to = os.path.join(root, 'src', 'src', 'game', 'mp1_hvq.c')
    with open(to + '.tmp', 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))
    os.replace(to + '.tmp', to)
    print(f'{to}: {len(order)} functions ({", ".join(order)})')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
