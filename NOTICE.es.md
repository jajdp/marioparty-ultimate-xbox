# Aviso

*(English: [NOTICE.md](NOTICE.md))*

## Sin afiliación

Proyecto de aficionados, no oficial y sin ánimo de lucro. **No está afiliado, respaldado ni relacionado con** Nintendo, Hudson Soft, Microsoft ni
los autores de los proyectos en los que se apoya. *Mario Party*, *Nintendo 64*, *Xbox* y los demás nombres y marcas son de sus respectivos dueños.
Aquí no se vende nada.

## Lo que este repositorio no distribuye

Ni ROM, ni nada sacado de una: ni su código pasado a C, ni sus dibujos, ni sus sonidos. Ni programa ni paquete compilados. Ni ninguna de las
bibliotecas que van en el paquete. Ni partidas guardadas. Ni imágenes para el paquete: las que se usan en las consolas llevan arte que no es
nuestro. Ni certificado de firma, ni la huella de ninguno. El `.gitignore` lo bloquea todo por extensión.

Los guiones descargan los demás proyectos de donde los publican sus autores, en tu PC, cuando los ejecutas. Las ROM las pones tú, y nada de aquí
las busca en internet.

## Lo que sí contiene del trabajo de otras personas

Los parches necesitan las líneas de alrededor para encontrar su sitio, y algunas de las que añaden son esas mismas con un cambio:

| | Quitadas y alrededor | Añadidas | De quién es | Licencia |
|---|---|---|---|---|
| `patches/juego.patch` | 19 y 234, en 11 archivos | 135 | [Mario Party Ultimate](https://github.com/FuzzynessUK/MarioPartyUltimate), de Fuzzyness. Lo añadido es nuestro | GPL-3.0 |
| `patches/mario-party-engine.patch` | 3 y 18, en 2 archivos | 3 | [mario-party-engine](https://github.com/n64hub/mario-party-engine), de n64hub. Lo añadido es nuestro | GPL-3.0 |
| `patches/N64ModernRuntime.patch` | 0 y 18, en 2 archivos | 12 | [N64ModernRuntime](https://github.com/N64Recomp/N64ModernRuntime). Lo añadido sigue la versión de Daniel Worley | GPL-3.0 |
| `patches/RecompFrontend.patch` | 53 y 159, en 6 archivos | 216 | [RecompFrontend](https://github.com/N64Recomp/RecompFrontend). Lo añadido sigue la versión de Daniel Worley, menos lo del teclado y el foco de los menús, que es nuestro | GPL-3.0 |
| `patches/rt64.patch` | 46 y 222, en 10 archivos | 174 | [RT64](https://github.com/rt64/rt64). Casi todo lo añadido es de Daniel Worley; el parche dice qué tres cosas son nuestras | MIT |
| `patches/plume.patch` | 2 y 46, en 1 archivo | 27 | [plume](https://github.com/renderbag/plume). Lo añadido es de Daniel Worley | MIT |
| `tools/construir.py` | — | 3 | Las opciones con las que se compilan las correcciones del juego, de su `Makefile` | GPL-3.0 |
| `LICENSE` | — | todas | El texto de la GPL-3.0, tal como lo publica la Free Software Foundation | — |

Lo demás es nuestro: `src/`, los guiones, el manifiesto y la documentación. Va bajo la misma licencia que el juego, la GPL-3.0.

La página de Mario Party Ultimate dice que está hecho con Claude Code. Se repite aquí porque quien siga esta receta va a compilar ese código.

## El paquete que compilas es tuyo, y solo tuyo

Lleva dentro código de los juegos, sacado de tus ROM, y piezas de muchas otras personas, cada una con su licencia. No se lo pases a nadie: quien lo
quiera puede hacer el suyo con esta misma receta y sus propias ROM.

## Retirada

Escribe a **jajdpmail@gmail.com** y se retira. Sin discusión y sin demora.
