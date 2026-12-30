# -*- coding: utf-8 -*-
"""Compila el juego para la consola. Lo lanza compilar.ps1, que antes carga el entorno de Visual Studio que pide cada parte:

    construir.py bibliotecas …   el juego entero, en bibliotecas: con el entorno de escritorio
    construir.py programa …      el programa de la consola: con el suyo («store»), que solo tiene lo que ella admite

Se puede repetir: solo se vuelve a hacer lo que cambia. Nada de lo que deja se puede publicar, porque sale de tus ROM.
"""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
_op = argparse.ArgumentParser(description="Compila el juego para la consola. Lo lanza compilar.ps1.")
_op.add_argument("parte", choices=["bibliotecas", "programa"])
_op.add_argument("--juego", type=Path, required=True, help="el código del juego, con los parches puestos")
_op.add_argument("--zig", type=Path, required=True, help="Zig 0.14.1, por el clang que lleva dentro")
_op.add_argument("--consola", type=Path, required=True, help="SDL2 y lo demás, compilado para la consola")
_op.add_argument("--roms", type=Path, required=True, help="las tres ROM, con los nombres que deja roms.ps1")
_op.add_argument("--sale", type=Path, required=True, help="donde se deja todo")
A = _op.parse_args()

JUEGO, SALE, CONSOLA = A.juego.resolve(), A.sale.resolve(), A.consola.resolve()
SRC, MP1, MP2 = JUEGO / "src", JUEGO / "engines" / "mp1", JUEGO / "engines" / "mp2"
AQUI = Path(__file__).resolve().parent
FUENTES = AQUI.parent / "src"
BIB = SALE / "bibliotecas"
PY = [sys.executable, "-X", "utf8", "-B"]


def corre(orden, donde=None, **entorno):
    """Una orden, con lo que dice. Si falla, se acaba aquí."""
    orden = [str(o) for o in orden]
    orden[0] = shutil.which(orden[0]) or orden[0]      # si no, Windows no encuentra «ld.lld»: toma el «.lld» por su extensión
    r = subprocess.run(orden, cwd=donde, env={**os.environ, **{k: str(v) for k, v in entorno.items()}},
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stdout[-20000:] + r.stderr[-20000:])
        sys.exit(f"error: {Path(orden[0]).name} ha fallado ({r.returncode}): {' '.join(orden[1:])[:300]}")
    return r.stdout + r.stderr


def huella(*rutas):
    h = hashlib.sha256()
    for r in rutas:
        h.update(r.read_bytes())
    return h.hexdigest()


@contextmanager
def conserva(*cuales):
    """Los generadores escriben siempre todos sus archivos. El que sale igual que estaba conserva su fecha, y así no se vuelve a compilar."""
    archivos = lambda: [f for c in cuales for f in (c.rglob("*") if c.is_dir() else [c]) if f.is_file()]
    antes = {f: (huella(f), f.stat().st_mtime_ns) for f in archivos()}
    yield
    for f in archivos():
        if f in antes and antes[f][0] == huella(f):
            os.utime(f, ns=(antes[f][1], antes[f][1]))


# ---- Las bibliotecas

def pon_roms():
    """Cada parte del juego busca las ROM en una carpeta suya y con su nombre: son la misma, enlazada."""
    for nombre, destinos in {"marioparty.us.z64": [JUEGO / "roms" / "marioparty.us.z64", MP1 / "roms" / "marioparty.us.z64"],
                             "marioparty2.us.z64": [JUEGO / "roms" / "marioparty2.us.z64"],
                             "marioparty3.n64.us.1.0.z64": [JUEGO / "roms" / "marioparty3.us.z64", SRC / "roms" / "marioparty3.us.z64"]}.items():
        for d in destinos:
            if d.exists() and d.stat().st_size == (A.roms / nombre).stat().st_size:
                continue
            d.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(A.roms / nombre, d)
            except OSError:
                shutil.copyfile(A.roms / nombre, d)


def recompiladores():
    """N64Recomp pasa a C el código de una ROM, y RSPRecomp, el de su sonido. Son del proyecto N64Recomp, con los cambios del juego."""
    b = SALE / "recompiladores"
    if not (b / "build.ninja").exists():
        corre(["cmake", "-S", SRC / "lib" / "N64ModernRuntime" / "N64Recomp", "-B", b, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
               "-DCMAKE_C_COMPILER=clang-cl", "-DCMAKE_CXX_COMPILER=clang-cl"])
    corre(["ninja", "-C", b, "N64RecompCLI", "RSPRecomp"])
    return b / "N64Recomp.exe", b / "RSPRecomp.exe"


def pasa_a_c(carpeta, ordenes):
    """El código de una ROM, en C, en RecompiledFuncs. Otra vez, solo si cambia algo de lo que se lee para hacerlo."""
    lee = sorted(carpeta.glob("*.toml")) + sorted((carpeta / "syms").glob("*")) + sorted((carpeta / "roms").glob("*")) + [o[0] for o in ordenes]
    es, sale = huella(*lee), carpeta / "RecompiledFuncs"
    apunte = sale / "hecho.txt"
    if apunte.exists() and apunte.read_text() == es:
        return
    with conserva(sale):
        if sale.exists():
            shutil.rmtree(sale)
        sale.mkdir()
        for o in ordenes:
            corre(o, carpeta)
    apunte.write_text(es)
    print(f"   {carpeta.name}: {len(list(sale.glob('*.c*')))} archivos de código")


# Las opciones con las que el autor compila sus correcciones (src/patches/Makefile)
MIPS = ("-target mips -mips2 -mabi=32 -O2 -G0 -mno-abicalls -mno-odd-spreg -mno-check-zero-division -fomit-frame-pointer -ffast-math "
        "-fno-unsafe-math-optimizations -fno-builtin-memset -w -nostdinc -D_LANGUAGE_C -DLANGUAGE_C -DMIPS -D_MIPS_SZLONG=32 "
        "-DF3DEX_GBI_2 -DNDEBUG -DNON_MATCHING -DM2CTX").split()


def para_n64(juego, decomp, fuentes, *mas):
    """Compila correcciones para el procesador de la N64, cada una al lado de su código, y dice cuáles son."""
    donde = juego / "patches"
    incluye = [".", "include", juego / "lib" / decomp / "include", juego / "lib" / decomp / "src", SRC / "lib" / "rt64" / "include"]
    comun = [A.zig / "zig.exe", "clang", *MIPS, *mas, *(x for i in incluye for x in ("-I", i))]

    def una(f):
        o = donde / (f.stem + ".o" if f.parent == donde else f"engine_{f.stem}.o")
        corre([*comun, "-c", f, "-o", o], donde, ZIG_GLOBAL_CACHE_DIR=SALE / "zig", ZIG_LOCAL_CACHE_DIR=SALE / "zig")
        return o

    with ThreadPoolExecutor(os.cpu_count() or 4) as hilos:
        return list(hilos.map(una, fuentes))


def en_c(archivo, nombre, a):
    """Un archivo cualquiera como tabla de C: lo que hace «file_to_c», un programa de RT64 que aquí todavía no está compilado."""
    datos = archivo.read_bytes()
    n = len(datos)
    fin = "#ifdef __cplusplus\n  }\n#endif\n"
    (a / f"{nombre[0]}.c").write_text(
        f"#include <stddef.h>\nextern const char {nombre[1]}[{n}];\nconst char {nombre[1]}[{n}] = {{"
        + ", ".join(str(b - 256 if b > 127 else b) for b in datos) + f"}};\nextern const size_t {nombre[1]}_size;\n"
        f"const size_t {nombre[1]}_size = sizeof({nombre[1]}) / sizeof({nombre[1]}[0]);\n", newline="\n")
    (a / f"{nombre[0]}.h").write_text(
        f"#ifdef __cplusplus\n  extern \"C\" {{\n#endif\n#include <stddef.h>\nextern const char {nombre[1]}[{n}];\n"
        f"extern const size_t {nombre[1]}_size;\n{fin}", newline="\n")


def bibliotecas():
    pon_roms()
    print("los recompiladores")
    n64, rsp = recompiladores()
    print("las ROM, en C")
    # De Mario Party 1 solo se usa el código que descomprime sus fondos (gen_mp1_hvq.py), y de Mario Party 2, nada: sus minijuegos y los
    # del 1 los lee el juego de la propia ROM.
    pasa_a_c(SRC, [[n64, "us.toml"], [rsp, "n_aspMain.us.toml"]])
    pasa_a_c(MP1, [[n64, "us.toml"]])

    print("los tableros")
    t = JUEGO / "tools"
    tableros = {"gen_mp1_boards": ("marioparty.us.z64", "ultimate_mp1_boards.h"), "gen_mp2_boards": ("marioparty2.us.z64", "ultimate_mp2_boards.h"),
                "gen_mp3_paths": ("marioparty3.us.z64", "ultimate_mp3_paths.h")}
    with conserva(*(SRC / "patches" / h for _, h in tableros.values())):
        for g, (rom, cabecera) in tableros.items():
            corre([*PY, t / f"{g}.py", JUEGO / "roms" / rom, SRC / "patches" / cabecera], JUEGO)

    print("las correcciones del juego")
    motor = sorted((SRC / "lib" / "mario-party-engine" / "patches").glob("*.c"))
    objetos = para_n64(SRC, "marioparty3", sorted((SRC / "patches").glob("*.c")) + motor)
    elf = SRC / "patches" / "patches.elf"
    antes = huella(elf) if elf.exists() else ""
    corre(["ld.lld", *objetos, "-nostdlib", "-T", "patches.ld", "-T", "syms.ld", "-Map", "patches.map", "--unresolved-symbols=ignore-all",
           "--emit-relocs", "-o", elf], SRC / "patches")
    hechas = SRC / "RecompiledPatches"
    if huella(elf) != antes or not (hechas / "patches_bin.h").exists():
        hechas.mkdir(exist_ok=True)
        with conserva(hechas):
            corre([n64, "patches.toml"], SRC)
            en_c(SRC / "patches" / "patches.bin", ("patches_bin", "marioparty_patches_bin"), hechas)
    print(f"   {len(objetos)} archivos")
    # Las de imagen de los otros dos, que el juego les pone a sus minijuegos: solo estas, las que lee gen_vm_patches.py
    para_n64(MP1, "marioparty", [MP1 / "patches" / f"{f}.c" for f in
                                 "widescreen crazy_cutter sea_filter water_edge paddle_battle cast_aways instructions background".split()])
    para_n64(MP2, "marioparty2", [MP2 / "patches" / f"{f}.c" for f in "widescreen crazy_cutters lights_out sea_filter background".split()],
             "-fno-builtin-strlen")
    # Ese guion busca juntos el enlazador y «llvm-readelf», que es otro nombre de «llvm-readobj»: el programa mira cómo se llama.
    llvm = SALE / "llvm"
    llvm.mkdir(exist_ok=True)
    for de, a in {"ld.lld": "ld.lld.exe", "llvm-readobj": "llvm-readelf.exe"}.items():
        shutil.copyfile(shutil.which(de), llvm / a)
    codigo = SRC / "src" / "game"
    with conserva(codigo / "vm_patches_mp1.inl", codigo / "vm_patches_mp2.inl", codigo / "mp1_hvq.c", codigo / "mp1_backgrounds.cpp"):
        corre([*PY, t / "gen_vm_patches.py"], JUEGO, LLVM=llvm)
        print(corre([*PY, AQUI / "gen_mp1_hvq.py", JUEGO]).strip())
        shutil.copyfile(FUENTES / "mp1_backgrounds.cpp", codigo / "mp1_backgrounds.cpp")

    print("las bibliotecas")
    # Las cabeceras de SDL2, las mismas de la SDL2 que va en la consola: si no, CMake bajaría las de otra versión.
    shutil.copytree(CONSOLA / "x64" / "include" / "SDL2", SALE / "sdl2" / "include", dirs_exist_ok=True)
    if not (BIB / "build.ninja").exists():
        corre(["cmake", "-S", SRC, "-B", BIB, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", "-DUWP_BUILD=ON", "-DMP_READY=ON",
               "-DCMAKE_C_COMPILER=clang-cl", "-DCMAKE_CXX_COMPILER=clang-cl", "-DCMAKE_NINJA_CMCLDEPS_RC=OFF",
               f"-DFETCHCONTENT_SOURCE_DIR_SDL2={(SALE / 'sdl2').as_posix()}"])
    r = subprocess.run(["ninja", "-C", str(BIB), "MarioParty3Recompiled"])
    if r.returncode:
        sys.exit("error: el juego no compila")


# ---- El programa

CONSOLA_C = ["/nologo", "/c", "/O2", "/MD", "/EHsc", "/std:c++20", "/utf-8", "/DWINAPI_FAMILY=WINAPI_FAMILY_APP", "/DNOMINMAX", "-w"]
ENLACE = ["/nologo", "/machine:x64", "/subsystem:windows,10.0", "/appcontainer", "/dynamicbase", "/nxcompat"]
# Primero, los conjuntos de funciones que la consola admite; las bibliotecas de siempre, detrás, para lo que no esté en ellos.
SISTEMA = ["WindowsApp.lib", "OneCore.lib", "ntdll.lib", "d3d12.lib", "dxgi.lib", "ws2_32.lib", "winhttp.lib", "bcrypt.lib", "{delayimp}",
           "ole32.lib", "user32.lib", "shell32.lib", "imm32.lib", "msvcrt.lib", "msvcprt.lib", "vcruntime.lib", "ucrt.lib"]


def comprueba(mapa):
    """Las correcciones del juego se llaman igual que las funciones que sustituyen, y al enlazar gana la primera que se carga. Si alguna
    quedara en su versión vieja, el juego se cerraría al empezar: se mira que en el programa estén todas las nuevas."""
    dice = corre(["llvm-nm", "--defined-only", BIB / "PatchesLib.lib"])
    nuevas = set(re.findall(r"^\S+ T (\S+)$", dice, re.M))
    de = {}
    for l in mapa.read_text(encoding="utf-8", errors="replace").splitlines():
        p = l.split()
        if len(p) >= 4 and re.match(r"[0-9a-f]{4}:[0-9a-f]{8}$", p[0]):
            de[p[1]] = p[-1]
    viejas = sorted(n for n in nuevas if n in de and not de[n].startswith("PatchesLib:"))
    print(f"correcciones del juego: {len(nuevas)}; en su versión vieja: {len(viejas)}")
    if viejas or not nuevas:
        sys.exit(f"error: el programa llevaría funciones sin corregir: {', '.join(viejas[:8])}")


def programa():
    if os.environ.get("VSCMD_ARG_app_plat") != "UWP":
        sys.exit("error: falta el entorno «store» de Visual Studio: esto lo lanza compilar.ps1")
    obj = SALE / "obj"
    obj.mkdir(parents=True, exist_ok=True)
    suyas = CONSOLA / "x64" / "lib"
    corre(["clang-cl", *CONSOLA_C, f"/I{CONSOLA / 'x64' / 'include' / 'SDL2'}", FUENTES / "main.cpp", f"/Fo{obj / 'main.obj'}"])
    # Las del juego, delante: las cuentas de 64 bits están también en librecomp, y al enlazar gana la primera que se encuentra.
    delante = ["MarioPartyUltimate.lib", "RecompiledFuncs.lib"]
    libs = sorted((l for l in BIB.rglob("*.lib") if l.name != "SDL2main.lib"), key=lambda l: (l.name not in delante, str(l).lower()))
    libs += [suyas / "SDL2.lib", suyas / "libuwp.lib", suyas / "freetype.lib", SRC / "lib/rt64/src/contrib/dxc/lib/x64/dxcompiler.lib"]
    delayimp = Path(os.environ["VCToolsInstallDir"]) / "lib" / "x64" / "delayimp.lib"      # en el entorno «store» no está
    respuesta = obj / "enlace.rsp"
    respuesta.write_text("\n".join([f'/wholearchive:"{BIB / "PatchesLib.lib"}"', f'"{obj / "main.obj"}"', *(f'"{l}"' for l in libs),
                                    *(f'"{delayimp}"' if s == "{delayimp}" else s for s in SISTEMA)]), encoding="utf-8")
    exe = SALE / "MarioPartyUltimate.exe"
    # Con la versión en /subsystem: a una aplicación con menos de la 6.2 la consola no la abre (0x8027025B). Y con /delayload, lo que la
    # consola puede no tener: si falta, se nota al usarlo y no al abrir (src/main.cpp).
    corre(["lld-link", *ENLACE, "/largeaddressaware", "/opt:ref", "/opt:icf", "/nodefaultlib:libcmt", "/nodefaultlib:libcpmt",
           "/nodefaultlib:libvcruntime", "/nodefaultlib:libucrt", "/delayload:winhttp.dll", "/delayload:bcrypt.dll", "/delayload:dwmapi.dll",
           f"/map:{SALE / 'MarioPartyUltimate.map'}", f"/out:{exe}", f"@{respuesta}"])
    comprueba(SALE / "MarioPartyUltimate.map")
    dll = sorted(set(re.findall(r"^\s+Name: (.*)$", corre(["llvm-readobj", "--coff-imports", exe]), re.M)))
    print("usa: " + " ".join(d for d in dll if not d.startswith("api-ms")))
    print(f"{exe}: {exe.stat().st_size:,} bytes")

    # El programa del paquete mínimo, que solo hace falta si la consola dice que no hay sitio (docs\INSTALL)
    corre(["clang-cl", "/nologo", "/c", "/O1", "/GS-", FUENTES / "semilla.c", f"/Fo{obj / 'semilla.obj'}"])
    corre(["lld-link", *ENLACE, "/nodefaultlib", "/entry:wWinMain", f"/out:{SALE / 'semilla.exe'}", obj / "semilla.obj"])


SALE.mkdir(parents=True, exist_ok=True)
{"bibliotecas": bibliotecas, "programa": programa}[A.parte]()
