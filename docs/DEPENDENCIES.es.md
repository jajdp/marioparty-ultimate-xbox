# Dependencias

*(English: [DEPENDENCIES.md](DEPENDENCIES.md))*

## Lo que traen los guiones, y en qué versión

`preparar.ps1` trae el juego y sus bibliotecas en esos commits exactos, y comprueba Zig por su SHA-256.

| | Versión |
|---|---|
| [Mario Party Ultimate](https://github.com/FuzzynessUK/MarioPartyUltimate), el juego | 1.0.5, commit `4e11ae84`. GPL-3.0 |
| Sus bibliotecas, en los commits que dice el propio juego | [RT64](https://github.com/rt64/rt64) `5473732a` · [N64ModernRuntime](https://github.com/N64Recomp/N64ModernRuntime) `cdf5abbd`, que trae [N64Recomp](https://github.com/N64Recomp/N64Recomp) `81213c18` · [RecompFrontend](https://github.com/N64Recomp/RecompFrontend) `b2c5c18d` · [mario-party-engine](https://github.com/n64hub/mario-party-engine) `637a8677` |
| Los otros dos juegos, de los que se usan sus correcciones | [mario-party-recomp](https://github.com/n64hub/mario-party-recomp) `86810375` · [mario-party-2-recomp](https://github.com/n64hub/mario-party-2-recomp) `8e4ef8b7` |
| Las decompilaciones de los tres, por los nombres de sus funciones | [marioparty](https://github.com/mariopartyrd/marioparty) `26dca4f3` · [marioparty2](https://github.com/mariopartyrd/marioparty2) `020a95ae` · [marioparty3](https://github.com/mariopartyrd/marioparty3) `00e1059e` |
| SDL2 2.28.5, dxcompiler, FreeType y libuwp, ya compilados para la consola | De [worleydl/uwp-dep](https://github.com/worleydl/uwp-dep), rama `rt64`, commit `ac41fe92`. Cada uno con su licencia, en su carpeta `lic`; `dxil.dll` es de Microsoft, con las condiciones de Microsoft |
| [Zig](https://ziglang.org), por el clang que lleva dentro. No va en el paquete | 0.14.1, con clang 19.1.7. SHA-256 `554f5378228923ffd558eac35e21af020c73789d87afeabf4bfd16f2e6feed2c` |

⚠ **Con otra versión de Zig no se podría jugar por internet con los demás.** El juego compara lo que sale de ese clang con lo que tienen los otros
jugadores, y tiene que ser idéntico: [Jugar por internet](HOW-IT-WORKS.es.md#jugar-por-internet).

**Con otra versión del juego**, lo que puede no encajar es `patches/`. Aquí nadie lo ha probado. Por internet solo juegan entre sí los que tienen la
misma: cuando su autor publica una nueva, esta receta se queda en la 1.0.5 hasta que se ponga al día.

## Lo que pones tú

| | |
|---|---|
| Tus tres ROM | De Estados Unidos. SHA-1: *Mario Party* `1159bd56730094bfc71be30113e1cfc8bacf34f3`, *Mario Party 2* `166eda1c05670d337e2c3f15a5db528ae1e5d6e3`, *Mario Party 3* `6beb80ff822b96bcf85dcdb512e8b2b7969d8259` |
| Visual Studio 2022 | Con **Desktop development with C++**, **C++ Clang Compiler for Windows** y **Universal Windows Platform tools**. De ahí salen el compilador, CMake y Ninja, las bibliotecas de la consola, y `makeappx` y `signtool` |
| Git | Cualquier versión reciente |
| Python | 3.10 o más nuevo. No se le instala nada |
| PowerShell | La **5.1** que trae Windows. Las órdenes llevan `-ExecutionPolicy Bypass` porque un Windows recién puesto no ejecuta guiones |
| Una Xbox | En **modo desarrollador**, con un perfil iniciado |
