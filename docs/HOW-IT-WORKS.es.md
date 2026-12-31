# Cómo funciona

*(English: [HOW-IT-WORKS.md](HOW-IT-WORKS.md))*

## El camino, guion por guion

| Guion | Qué hace |
|---|---|
| `preparar.ps1` | Trae el código del juego y el de sus bibliotecas, cada uno en su commit, y les pone los parches: primero los del autor del juego y después los de `patches/`. Baja también lo que ya viene compilado para la consola, y Zig |
| `roms.ps1` | Reconoce tus tres ROM por su contenido y las deja con el nombre que busca el juego |
| `compilar.ps1` | Pasa a C el código de la ROM y compila (`construir.py`): primero el juego y sus bibliotecas, y después el programa de la consola, con la entrada de `src/main.cpp` |
| `empaquetar.ps1` | Junta el programa, las bibliotecas y los menús, con el nombre de tu certificado y la versión en el manifiesto; dibuja las imágenes que falten (`imagenes.ps1`), y empaqueta y firma. Las ROM no van dentro |

Lo que comparten está en `comun.ps1`: dónde va cada cosa, cómo se encuentran Visual Studio y Python, y cómo deja cada paso su registro.

## Las piezas

Una **recompilación** pasa a C el código máquina de una ROM, función por función, y lo compila como cualquier otro programa. Mario Party Ultimate
parte de la de *Mario Party 3*. Los tableros, los dibujos y la música de los otros dos juegos los lee de sus ROM, y el código de sus minijuegos lo
interpreta mientras se juega.

Por eso hacen falta las tres, y dos veces: en el PC, para compilar, y en la consola, para jugar.

| Pieza | Qué hace |
|---|---|
| **N64Recomp** | Pasa a C el código de la ROM |
| **N64ModernRuntime** | Hace lo que hacía el sistema de la N64: hilos, tiempos, sonido y partidas |
| **RT64**, con **plume** | Dibuja lo que la ROM manda dibujar, con Direct3D 12 |
| **RecompFrontend**, con **RmlUi** | Los menús, los ajustes y los mandos |
| **SDL2** y **libuwp** | La ventana, el mando y el sonido de la consola |

Lo demás es lo que un programa de Windows da por hecho y la consola no hace:

| El juego espera | En la consola | Qué se hace |
|---|---|---|
| Que el `main()` sea suyo | Es del sistema | El suyo cambia de nombre, y se le llama desde `src/main.cpp` |
| Leer y escribir al lado del programa | Esa carpeta es de solo lectura | Las ROM, los ajustes y las partidas van a `LocalState`, que enseña el portal |
| Abrir otros programas | No se puede | Lo que hacían se hace dentro: [los fondos de *Mario Party*](#los-fondos-de-mario-party) |
| Elegir la ROM con la ventana de archivos de Windows | No la hay | El selector de la consola, y la ROM elegida se copia a `LocalState` |
| Un teclado siempre puesto | Hay que pedir el suyo, y mientras no se pide SDL2 tampoco pasa las letras de uno USB | Sale al pulsar **A** sobre un campo de texto, y las letras de uno USB pasan siempre. Mientras está a la vista, el mando es del teclado: los menús no se mueven |
| Encender SDL2 de una vez | La de la consola no tiene vibración, y al pedirla no enciende nada, ni los mandos | Sus partes, una a una, y la vibración no |
| 4 GB de direcciones para la memoria de la N64 | Es casi toda la que tiene un juego | 512 MB, que sobran |
| Que se vea lo que escribe | No hay dónde | Va a archivos: [Lo que deja en la consola](#lo-que-deja-en-la-consola) |
| Adaptadores de mandos de GameCube, por USB | Una aplicación no puede hablar con ellos | Quedan fuera, y los mandos de Switch 2 también |

## Las correcciones, delante

El autor vuelve a escribir muchas funciones del juego original: la pantalla ancha, los tableros de los otros juegos, los menús. Son las
**correcciones**. Se compilan para el procesador de la N64, se pasan a C como el resto de la ROM y **se llaman igual que las funciones que
sustituyen**. En el PC las cambia el enlazador porque van delante. Aquí todo son bibliotecas, y de una biblioteca el enlazador solo toma lo que le
falta: algunas funciones se quedaban en su versión vieja, y el juego se cerraba al empezar con
`setjmp: called outside the process scheduler's patches`.

Por eso esa biblioteca va la primera y entera (`/wholearchive`), y al acabar `construir.py` mira en el mapa del enlazador que las 668 estén en su
versión nueva. Si falta una, se para.

## Los fondos de *Mario Party*

En el PC, la primera vez que se abre el juego, otro programa —la recompilación de *Mario Party*— descomprime los fondos de sus ocho tableros y los
guarda en un archivo. Una aplicación de la consola no puede abrir otro programa. `tools/gen_mp1_hvq.py` saca de esa recompilación solo las trece
funciones que descomprimen, y `src/mp1_backgrounds.cpp` las ejecuta con una memoria propia. Sale **el mismo archivo, byte a byte**: 105 fondos, en
un cuarto de segundo en una Series S. Se hace una vez, y se guarda en `LocalState\mp1_backgrounds2.bin`.

## Los sombreadores

RT64 dibuja cada cosa nueva con un sombreador que sirve para todo, mientras compila uno a medida en otro hilo. En la consola hubo que cambiar tres
cosas:

- **El que sirve para todo no pasaba por el compilador de la consola.** Daniel Worley lo reescribió para su versión de RT64, y aquí se usa la suya.
- **Escenas enteras en negro.** Ese sombreador descarta las caras de los triángulos que no se ven, y en la consola el dato que lo dice,
  `SV_IsFrontFace`, llega al revés: descartaba justo las que se ven. Ahora no descarta ninguna.
- **Una escena paraba el juego 200 segundos.** Una textura con varios tamaños (*mipmap*) que se repiten de distinta manera pedía un sombreador con
  todos los casos, y ese tarda minutos en compilar. En la consola se toma la manera del primer tamaño para todos, y basta con el normal, que tarda
  0,3 s. Solo cambia cómo se repiten los tamaños más pequeños.

## El suavizado de bordes

Para suavizar los bordes, RT64 mira dos puntos de cada píxel, y elige él dónde: los dos hacia abajo y a la derecha del centro, a 2/16 y a 6/16 de
píxel, para que los dibujos planos de la N64 caigan en su sitio. La consola acepta que se elijan, pero, por lo que se midió, al repartir los
triángulos por la pantalla solo mira hasta donde llega su patrón de siempre, que son 4/16. Si de un trozo de la pantalla un triángulo solo tapaba el
segundo punto, ese punto se quedaba sin pintar: motas en los personajes, rayitas en el cielo y, según dónde parase la cámara, una línea oscura de lado
a lado del tablero. En un PC no pasa.

Los dos puntos van ahora a 0/16 y a 4/16, con la misma distancia entre ellos. En la misma escena, las motas pasaron de unas 1.300 a 25, las mismas que
en un PC, que son del dibujo. Con **4X** en **Options** → **Graphics** pasaba lo mismo, por 1/16, y está corregido igual.

## El foco de los menús

RecompFrontend decide por su cuenta qué botón viene después, según dónde está cada uno en la pantalla. En **Free Play**, al elegir un minijuego, eso
fallaba de cuatro maneras. Son del propio juego, también en un PC, así que el cambio no es solo para la consola:

| Qué pasaba | Por qué | Ahora |
|---|---|---|
| Abajo se iba en diagonal, a la columna de al lado, y a la siguiente volvía | La distancia se medía entre bordes contrarios: dos botones de la misma columna salían a 444, su ancho, y el de la columna de al lado, a 12 | Los que comparten columna están a cero: va a la fila siguiente, al de debajo |
| Arriba, al salir de la lista, iba al primer botón de la fila de encima | Al entrar en otra fila, todos salían a la misma distancia, y ganaba el primero | Va al que está en línea |
| Desde la sexta fila no se veía lo elegido | Nada movía la lista | La lista va con él |
| Al abrir una página no había ningún botón encendido, y las primeras pulsaciones no hacían nada | El foco se quedaba en la página anterior, ya escondida | Pasa al primer botón de la página, en cuanto se suelta el que la abrió |

Pulsando al azar en esa lista, 519 de 1.076 movimientos iban antes al botón que no era; ahora, ninguno de 1.318.

Espera a que se suelte el botón porque, pulsado, se repite veinte veces por segundo: elegiría también en la página nueva. Las correcciones del
juego no se tocan, así que en línea sigue siendo la misma versión.

## Jugar por internet

Funciona, también entre una Xbox y un PC. Se probó entre una Series X y el programa para Windows compilado con este mismo código, dentro de una red
de casa y con las entradas de los jugadores puestas por un guion: turnos enteros de tablero y un minijuego de cuatro, sin que los dos lados se
separaran. En una Series S se abrió una sala y el PC entró en ella, sin llegar a jugar. **Por internet de verdad no se ha probado**, ni contra el
programa que publica su autor.

El juego solo junta a los que tienen **la misma versión**, y no se fía del número: compara el contenido de las correcciones compiladas. Compiladas
con otro clang funcionan igual, pero no son iguales, y para los demás sería otra versión. Con el clang 19.1.7 que trae Zig 0.14.1 salen
**idénticas, byte a byte**, a las que lleva el programa de Windows que publica su autor: 936.368 bytes. Por eso esa versión de Zig, y no otra.

Cuando su autor publique la siguiente, esta receta seguirá en la 1.0.5 hasta que se ponga al día, y hasta entonces no podrá jugar con quien la
tenga.

Lo que manda, según su autor: los jugadores se encuentran con mensajes cifrados que pasan por [ntfy.sh](https://ntfy.sh), y preguntando a un servidor
público de Google o de Cloudflare cuál es su propia dirección. Después se conectan entre ellos. Una vez en la partida, el juego no enseña la dirección
de nadie. Las marcas de la contrarreloj (**Speedrun**) solo se mandan si tú lo pides.

Lo que esta versión no hace es buscar versiones nuevas: en la consola solo el sistema puede cambiar los archivos de una aplicación.

## Volver a donde estabas, y volver a empezar

Salir con el botón Xbox detiene el juego, y al volver a él desde la guía sigue donde estaba. La consola lo termina cuando se abre otro juego, o este
mismo desde Dev Home. Al abrirlo de nuevo, dice cómo acabó la vez anterior: si lo cerró ella, y había una partida en marcha, el juego la carga y
sigue por el principio del último turno guardado. Si lo cerró el jugador desde la guía, empieza por el menú. SDL no pasa ese aviso, que le llega
antes de arrancar, y por eso `src/main.cpp` se pone delante para oírlo.

**Restart Now**, en la página de las ROM, necesita que el juego se cierre y se abra. Un programa de la consola no puede abrirse a sí mismo: se le pide
al sistema. Como también entonces dice que lo cerró él, la petición lleva una marca, para no confundirlo con lo de arriba.

## Cómo va

Medido el 2026-12-30, a 1920×1080, con cuatro jugadores de la máquina:

| | Xbox Series S | Xbox Series X |
|---|---|---|
| En los minijuegos, de media | 59,8 FPS | 59,3 FPS |
| En los tableros, de media | 59,3 FPS | 59,3 FPS |
| La imagen que más tardó, ya empezado | 484 ms | 328 ms |
| Memoria, como mucho, de los 5 GB que da la consola | 2,0 GB | 2,2 GB |

Lo que baja la media son pausas al pasar de una pantalla a otra: de una a tres décimas, y hasta medio segundo al cargar un tablero. Jugando va a 60.

## Lo que deja en la consola

En `LocalState`, que enseña el **File explorer** del portal:

| | |
|---|---|
| `marioparty.us.z64`, `marioparty2.us.z64` y `marioparty3.n64.us.1.0.z64` | Tus ROM |
| `ultimate_saves\` | Tus partidas, las cinco más nuevas |
| `general.json`, `graphics.json`, `sound.json`, `controls.json` y `ultimate_menu.txt` | Los ajustes |
| `mp1_backgrounds2.bin` | Los fondos de los tableros de *Mario Party*. Se puede quitar: se hacen otra vez |
| `arranque.txt` y `arranque-anterior.txt` | El arranque paso a paso, y las caídas, con el sitio del código |
| `ritmo.txt` y `ritmo-anterior.txt` | Cada 10 segundos, a cuántas imágenes por segundo iba, cuánto tardó la más larga y cuánta memoria usaba |
| `salida.txt` y `errores.txt`, y los de la vez anterior | Lo que escribe el juego para quien lo programa |

Los sitios que salen en `arranque.txt` (`MarioPartyUltimate.exe+0x…`) se buscan en `compilado\MarioPartyUltimate.map`.

## Interruptores para hacer pruebas

Dos archivos de texto en `LocalState`. Sin ellos, todo está como tiene que estar:

- `argumentos.txt`, con una opción del juego en cada renglón.
- `entorno.txt`, con variables, una por renglón, como `NOMBRE=valor`.

El juego trae las suyas para jugar solo: `tools/boards.ps1` y `tools/sweep.ps1`, en su código, dicen cuáles.

## Cómo se verificó

**La receta.** Se siguió la guía desde una carpeta vacía, con la PowerShell que trae Windows, y también lo de actualizar. El paquete que salió se
instaló en una Series S, primero la semilla y después el juego; se abrió, se jugó solo, y se quitó. Con esta versión se siguió otra vez, hasta el
paquete. El programa es el mismo que se ha jugado en las consolas: en los mapas del enlazador, sus 45.096 símbolos de código tienen el mismo nombre y
están en el mismo sitio.

**El juego**, con cuatro jugadores de la máquina y las opciones que su autor usa para sus propias pruebas, a velocidad normal:

| Prueba | Detalle |
|---|---|
| Los 156 minijuegos de varios jugadores | Uno detrás de otro, sin que el juego se cerrara: los 98 de *Mario Party* y *Mario Party 2* en la Series X, y los 58 de *Mario Party 3* en la Series S, estos con el paquete de antes, que solo se distingue en el suavizado |
| Los 32 de un solo jugador | Todos vistos en la Series S, con un guion que pulsaba **A** de vez en cuando, sin que el juego se cerrara |
| Partidas | Once minutos en un tablero de cada juego, en las dos consolas, con sus minijuegos; y en la Series S, además, una partida corta de cada juego hasta la tabla final |
| El primer arranque | Sin las ROM: enseña la página que las pide, y **Choose ROM** abre el selector de la consola. Hasta que no se abre una vez no hay carpeta donde subirlas; con las tres en su sitio y abierto de nuevo, el menú |
| Las rayas que dejaba el suavizado ([más arriba](#el-suavizado-de-bordes)) | Ninguna en 529 fotos a 1080p, de 98 minijuegos y de tres tableros |
| Los menús | 17 páginas. Al elegir minijuego, abajo, arriba y a los lados, dieciocho filas y de vuelta, en las dos consolas; y en un PC, unas 25.000 pulsaciones al azar en 33 de los menús: ninguna fue al botón que no era, y el elegido se vio siempre |
| Escribir | Al pulsar **A** sobre el campo sale el teclado de la consola, y lo escrito se queda |
| Salir con el botón Xbox | A mitad de una partida, y de vuelta desde la guía a los diez minutos: sigue donde estaba |
| Volver a la partida | Cerrado desde el portal, que para el juego es lo mismo que si lo cierra la consola, y también abierto como lo abre Dev Home mientras estaba detenido: sigue por el último turno. Con **Restart Now**, el menú |
| En línea | Contra un PC, dentro de casa: [más arriba](#jugar-por-internet) |
| Actualizar | Un paquete con la versión más alta, instalado encima: las ROM, las partidas y los ajustes se quedan |

**Con un mando** lo ha jugado una persona en la Series S, y va bien. Así salió el fallo de [los menús](#el-foco-de-los-menús), y al jugarlo otra vez
con esta versión van a donde deben.

**Sin probar en la consola:** una partida entera jugada por personas, varios mandos de verdad a la vez, el sonido comparado con el del juego de PC,
jugar en línea por internet, la contrarreloj, elegir una ROM a mano, los mods y cerrar el juego desde la guía. Tampoco, en la Series X, un mando de
verdad.
