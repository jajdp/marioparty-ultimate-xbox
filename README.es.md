# Mario Party Ultimate en Xbox — un port UWP

Cómo coger [Mario Party Ultimate](https://github.com/FuzzynessUK/MarioPartyUltimate) 1.0.5, que junta los tres *Mario Party* de la Nintendo 64
en un solo juego, con sus 20 tableros y sus 188 minijuegos, y ejecutarlo **en una Xbox Series X o Series S en modo desarrollador**.

*(English: [README.md](README.md))*

No es un emulador. Es el programa de su autor, compilado para la consola. Va a 60 FPS a 1080p en las dos.

**Hacen falta tus ROM de los tres juegos**, las de Estados Unidos. Aquí no hay ninguna, ni se dice de dónde sacarlas.

**Para compilarlo e instalarlo: [docs/INSTALL.es.md](docs/INSTALL.es.md)**, de una carpeta vacía al juego en la consola.

## En qué consola se probó

**En una Xbox Series X y en una Xbox Series S**, las dos en modo desarrollador. El juego sabe jugar solo, con cuatro jugadores de la máquina, y
así pasó en las consolas por los 156 minijuegos de varios jugadores y por partidas en tableros de los tres juegos. **También se ha jugado con un
mando, en la Series S, y va bien.** Lo que está probado y lo que no, en [cómo se verificó](docs/HOW-IT-WORKS.es.md#cómo-se-verificó).

Si lo juegas, [di aquí cómo te ha ido](https://github.com/jajdp/marioparty-ultimate-xbox/issues).

## Qué hay aquí

| | |
|---|---|
| `tools/` | Cuatro guiones que van de una carpeta vacía a un paquete firmado: descargan, buscan tus ROM, compilan y empaquetan, con todo en la versión exacta con la que esto se probó. Y los que usan ellos |
| `patches/` | Lo que cambia en el juego y en sus bibliotecas, un parche para cada una. Cada parche empieza diciendo qué hace y de quién es |
| `src/` | La entrada para la consola, y lo que prepara los fondos de los tableros de *Mario Party* |
| `package/` | El manifiesto. No hay nada que editar |
| `docs/` | [El paso a paso](docs/INSTALL.es.md), [cómo funciona](docs/HOW-IT-WORKS.es.md), [las versiones exactas](docs/DEPENDENCIES.es.md) y [las imágenes del paquete](docs/ASSETS.es.md), en inglés y en español |

## Qué **no** hay aquí

Ni ROM, ni nada sacado de una, ni programa compilado, ni paquete, ni arte, ni certificado de firma, ni ninguna de las bibliotecas que van en el
paquete: los guiones las traen de donde las publican sus autores. Mira [`NOTICE.es.md`](NOTICE.es.md).

## Lo que hace falta antes

| | |
|---|---|
| Un PC | Con Windows 10 u 11, Git, Python 3 y Visual Studio 2022. [INSTALL.es.md](docs/INSTALL.es.md) dice qué partes de él |
| Tus tres ROM | *Mario Party*, *Mario Party 2* y *Mario Party 3*, las de Estados Unidos. Los guiones las reconocen por su contenido |
| Una Xbox | Series X o Series S, en modo desarrollador |

## Lo que hubo que resolver

Esto es lo que costó tiempo. La receta ya se ocupa de todo:

| | Síntoma | Arreglo |
|---|---|---|
| 1 | La consola solo abre aplicaciones UWP, y el juego es un programa de Windows | Se compila como bibliotecas, y una entrada propia lo abre, con SDL2 y Direct3D 12 |
| 2 | Se cierra nada más empezar: `setjmp: called outside the process scheduler's patches` | Las correcciones del juego se llaman igual que las funciones que sustituyen, y al enlazar ganaban las viejas. Van las primeras y enteras, y se comprueba que estén todas |
| 3 | Los tableros de *Mario Party* salen sin fondo | Los prepara otro programa la primera vez, y una aplicación de la consola no puede abrir otro. Se hacen dentro del propio juego: 105 fondos en un cuarto de segundo |
| 4 | Escenas enteras en negro | El compilador de sombreadores de la consola da al revés qué cara de cada triángulo se ve (`SV_IsFrontFace`) |
| 5 | Una escena para el juego 200 segundos | Unas texturas pedían un sombreador enorme. Se dibujan con el que sirve para todo |
| 6 | Motas, rayitas y líneas oscuras en las juntas de los dibujos | El suavizado de bordes mira dos puntos de cada píxel, y el segundo caía más lejos del centro de lo que mira la consola: a ratos no lo pintaba nadie. Ahora caben los dos |
| 7 | No responde ningún mando | El SDL2 de la consola no tiene vibración, y pedirla apaga también los mandos |
| 8 | La consola cierra el juego al abrir otro, y se pierde la partida | Al abrirlo otra vez sigue por el último turno guardado |
| 9 | Cambiar de ROM pide volver a empezar, y el juego se queda cerrado | Un programa de la consola no puede abrirse a sí mismo: se le pide al sistema |
| 10 | Al jugar por internet, los de PC son «otra versión» | El juego compara sus correcciones compiladas. Con el mismo compilador que usa su autor salen iguales, byte a byte |
| 11 | En los menús no se puede escribir, ni el código de una sala ni un nombre | El juego nunca pide el teclado de la consola. Ahora sale al pulsar **A** sobre el campo, y también vale un teclado USB |
| 12 | En los menús, abajo se va de lado, arriba vuelve al primer botón, o no se ve ninguno elegido | Es un fallo del propio juego, también en un PC: medía entre bordes contrarios de los botones, no movía las listas y dejaba el foco en la página anterior. Ahora va al botón que está ahí |
| 13 | El paquete no cabe, aunque hay sitio | La primera instalación pasa por una zona pequeña de la consola. Entra primero un paquete mínimo, y el de verdad después, como actualización |

[HOW-IT-WORKS.es.md](docs/HOW-IT-WORKS.es.md) tiene el detalle.

## Créditos y licencia

**Casi nada de lo que hace que esto funcione es nuestro.** Este repositorio es una receta que junta el trabajo de otras personas; sin
cualquiera de estas piezas no habría port.

| Qué hace | Quién lo hizo | Licencia |
|---|---|---|
| **[Mario Party Ultimate](https://github.com/FuzzynessUK/MarioPartyUltimate)** — el juego: los tres en uno, sus menús, el torneo, los trajes y jugar por internet | **Fuzzyness**, con Claude Code. Los trajes nuevos se inspiran en los de **DarkDiddyKong** y **Tiquono** | GPL-3.0 |
| **[Mario Party 3](https://github.com/n64hub/mario-party-3-recomp)**, **[Mario Party 2](https://github.com/n64hub/mario-party-2-recomp)** y **[Mario Party: Recompiled](https://github.com/n64hub/mario-party-recomp)**, y **[mario-party-engine](https://github.com/n64hub/mario-party-engine)** — de donde parte | **n64hub**: AmazingAlek, Fridolin86, clintosfan y quienes han colaborado | GPL-3.0 |
| **[Las decompilaciones de los tres juegos](https://github.com/mariopartyrd)**, y **[la primera recompilación de Mario Party 3](https://github.com/Rainchus/MarioParty3-Recomp)** | **Rainchus**, PartyPlanner64, zestydevy, mrshigure, M0liusX y Mr-Wiseguy | cada una, la suya |
| **Lo que hace falta para la consola**: [uwp-dep](https://github.com/worleydl/uwp-dep), con SDL2 y lo demás ya compilado, y sus versiones de [RT64](https://github.com/worleydl/rt64-dev), [plume](https://github.com/worleydl/plume-uwp), [N64ModernRuntime](https://github.com/worleydl/N64ModernRuntime-dev) y [RecompFrontend](https://github.com/worleydl/RecompFrontend-dev), de donde sale casi todo lo que cambian nuestros parches en ellas | **Daniel Worley** | la de cada proyecto; la de libuwp, zlib |
| **[N64Recomp](https://github.com/N64Recomp/N64Recomp)** — pasa a C el código de una ROM | **Wiseguy** y quienes han colaborado | MIT |
| **[N64ModernRuntime](https://github.com/N64Recomp/N64ModernRuntime)** y **[RecompFrontend](https://github.com/N64Recomp/RecompFrontend)** — hacen de sistema de la N64, y ponen los menús y los mandos | **Wiseguy** y quienes han colaborado | GPL-3.0 |
| **[RT64](https://github.com/rt64/rt64)** y **[plume](https://github.com/renderbag/plume)** — dibujan | **Dario** y quienes han colaborado | MIT |
| **[RmlUi](https://github.com/mikke89/RmlUi)**, **[LunaSVG](https://github.com/sammycage/lunasvg)** y **[FreeType](https://freetype.org)** — las páginas, los dibujos y las letras de los menús | el **equipo de RmlUi**; **Samuel Ugochukwu**; el **proyecto FreeType** | MIT; MIT; FTL |
| **[SDL](https://github.com/libsdl-org/SDL)** — mandos, sonido y ventana | **Sam Lantinga** y los colaboradores de SDL | zlib |
| **[Lilita One](https://fonts.google.com/specimen/Lilita+One)**, **[Fredoka](https://fonts.google.com/specimen/Fredoka)** y **[PromptFont](https://shinmera.com/promptfont/)** — las letras y los dibujos de los botones | **Juan Montoreano**; **The Fredoka Project Authors**; **Yukari «Shinmera» Hafner** | OFL |
| **[Zig](https://ziglang.org)** — trae el clang que compila para la N64. No va en el paquete | la **Zig Software Foundation**, y los colaboradores de LLVM | MIT, y la de LLVM |

**La entrada para la consola, los guiones y esta documentación** son de **Recompilaciones**, bajo la misma licencia que el juego, la
[GPL-3.0](LICENSE).

Ninguna de estas personas hizo esta versión para la Xbox. Si algo falla en la consola,
[dilo aquí](https://github.com/jajdp/marioparty-ultimate-xbox/issues), y no a ellas.

*Mario Party* es © Nintendo / Hudson Soft. Este proyecto no está afiliado con ellos, ni con Microsoft, ni con los autores de los proyectos de
arriba, y no distribuye nada que les pertenezca: mira [`NOTICE.es.md`](NOTICE.es.md). Los titulares de derechos pueden escribir a
**jajdpmail@gmail.com**.
