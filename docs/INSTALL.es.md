# Compilarlo e instalarlo

*(English: [INSTALL.md](INSTALL.md))*

De una carpeta vacía al juego en la consola. Se siguió así, con las órdenes de esta página, antes de publicarla. En un PC rápido fue
un cuarto de hora, casi todo de descargas: son unos 400 MB.

## 1. Lo que hace falta

| | |
|---|---|
| **Tus tres ROM** | *Mario Party*, *Mario Party 2* y *Mario Party 3*, **las de Estados Unidos**. Aquí no hay ninguna, ni se dice de dónde sacarlas |
| **Windows** | 10 u 11, de 64 bits, y unos 3 GB libres en la unidad donde se compila |
| **[Git](https://git-scm.com/downloads/win)** | Cualquier versión reciente |
| **[Python](https://www.python.org/downloads/windows/)** | 3.10 o más nuevo |
| **[Visual Studio 2022](https://visualstudio.microsoft.com/vs/older-downloads/)** | Basta el Community, que es gratis. En su instalador: la carga de trabajo **Desarrollo para el escritorio con C++** (*Desktop development with C++*) y, en **Componentes individuales**, **C++ Clang Compiler for Windows** y **Universal Windows Platform tools** (`Microsoft.VisualStudio.ComponentGroup.UWP.Support`), que su buscador encuentra por el nombre |

Si falta algo, los guiones se paran enseguida y dicen qué.

**Todas las órdenes de esta página van en el mismo sitio:**

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde la carpeta que se crea para esto, `C:\mpu`.

## 2. Bajarlo todo

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Estas líneas crean la carpeta, `C:\mpu`, y entran en ella.

```powershell
mkdir C:\mpu
cd C:\mpu
git clone https://github.com/jajdp/marioparty-ultimate-xbox
powershell -ExecutionPolicy Bypass -File marioparty-ultimate-xbox\tools\preparar.ps1
```

La carpeta puede ser otra, siempre que su ruta sea **muy corta** y **no lleve espacios**: dentro hay carpetas muy hondas.

`preparar.ps1` trae el código del juego y el de sus bibliotecas, y les pone los cambios: primero los del autor del juego y después los
nuestros. Trae también SDL2 y lo demás ya compilado para la consola, y Zig, porque dentro lleva un clang que sabe hacer código de N64.

**Ha ido bien si** termina con una línea verde, `todo listo en C:\mpu`. Si se corta a medias, vuelve a ejecutarlo: lo que ya está se
queda como está.

## 3. Tus ROM

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde `C:\mpu` (escribe antes `cd C:\mpu`). Cambia `D:\ROMS` por la carpeta donde las tengas.

```powershell
powershell -ExecutionPolicy Bypass -File marioparty-ultimate-xbox\tools\roms.ps1 -Carpeta 'D:\ROMS'
```

Las busca también en las carpetas de dentro y en los `.zip`, y las reconoce por su contenido: da igual cómo se llamen, y si son `.z64`,
`.n64` o `.v64`. Copia las tres en `C:\mpu\para-la-consola`; las tuyas no se tocan.

**Ha ido bien si** nombra las tres. Si dice `FALTA`, esa no es la de Estados Unidos, o está retocada.

## 4. Compilar el juego

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde `C:\mpu` (escribe antes `cd C:\mpu`).

```powershell
powershell -ExecutionPolicy Bypass -File marioparty-ultimate-xbox\tools\compilar.ps1
```

Pasa a C el código de la ROM de *Mario Party 3*, y lo compila con el del juego y sus bibliotecas: unos tres minutos en un PC de muchos
núcleos, y bastante más en uno modesto.

**Ha ido bien si** la última línea empieza por `listo: C:\mpu\compilado\MarioPartyUltimate.exe`.

## 5. El certificado

Una consola solo instala paquetes firmados, y la firma es tuya. **Una vez y nunca más**, crea un certificado:

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde cualquier carpeta.

```powershell
New-SelfSignedCertificate -Type Custom -Subject 'CN=My Xbox packages' -FriendlyName 'My Xbox packages' `
    -KeyUsage DigitalSignature -CertStoreLocation 'Cert:\CurrentUser\My' -NotAfter (Get-Date).AddYears(5) `
    -TextExtension @('2.5.29.37={text}1.3.6.1.5.5.7.3.3', '2.5.29.19={text}')
```

Se queda en tu usuario de Windows, y la consola no necesita una copia. Si ya hiciste uno para otro juego, vale el mismo.

## 6. El paquete

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde `C:\mpu` (escribe antes `cd C:\mpu`).

```powershell
powershell -ExecutionPolicy Bypass -File marioparty-ultimate-xbox\tools\empaquetar.ps1 -Version 1.0.0.0
```

**Ha ido bien si** termina con `listo: C:\mpu\paquetes\MarioPartyUltimate_1.0.0.0_x64.msix`. Al lado deja
`Microsoft.VCLibs.x64.14.00.appx`, las bibliotecas de C++ de Microsoft, que la consola pide. Si ya tenías otros certificados tuyos,
se para y los enumera: elige uno con `-Certificado 'CN=My Xbox packages'`.

⚠ El programa lleva dentro código de los juegos, sacado de tus ROM: el paquete es para tus consolas, no para compartirlo.

El paquete sale con unas imágenes sencillas, un dado sobre un fondo morado. Para poner las tuyas, mira [ASSETS.es.md](ASSETS.es.md).

## 7. Instalarlo

La consola tiene que estar en **modo desarrollador** ([cómo se activa](https://learn.microsoft.com/es-es/windows/uwp/xbox-apps/devkit-activation)),
**con un perfil iniciado** y con su portal encendido: en **Dev Home**, pestaña **Home**, **Remote Access Settings**, marca
**Enable Xbox Device Portal** y pon un usuario y una contraseña. La dirección la enseña ahí el propio Dev Home.

1. En el PC, abre esa dirección en un navegador: `https://`, los números de la consola y `:11443` al final. El navegador avisa de
   que el sitio no es de confianza, porque el certificado es de la propia consola: sigue adelante y escribe ese usuario y esa
   contraseña.
2. En **Home**, dentro de **My games & apps**, pulsa **Add**.
3. Elige `C:\mpu\paquetes\MarioPartyUltimate_1.0.0.0_x64.msix` y pulsa **Next**.
4. Como dependencia, elige `C:\mpu\paquetes\Microsoft.VCLibs.x64.14.00.appx`, y pulsa **Start**.

**Ha ido bien si** **Mario Party Ultimate** aparece en esa lista. Si la consola dice que no hay sitio, mira
[ese apartado](#si-la-consola-dice-que-no-hay-sitio).

**Las ROM van aparte**, y se suben una sola vez:

1. Abre el juego en la consola. Todavía no las tiene, y enseña una página con los tres juegos, cada uno con **Not found**. Ve a **Exit**, abajo a la
   derecha, y pulsa **A**. ⚠ Esa primera vez es la que crea su carpeta: hasta entonces el portal no la enseña, y subir algo falla.
2. En el portal, **File explorer** → **LocalAppData** → la carpeta que empieza por `MarioPartyUltimate` → `LocalState`. Sube ahí los tres archivos de
   `C:\mpu\para-la-consola` tal cual, sin cambiarles el nombre ni meterlos en un `.zip`.
3. Abre el juego otra vez.

**Ha ido bien si** en vez de esa página sale el menú, con **Party**, **Minigames** y **Online**.

## 8. Jugar

La primera vez que se abre con las ROM, prepara los fondos de los tableros del primer juego, que tarda menos de un segundo, y enseña el menú. Está
en inglés, que es el único idioma que tiene.

- **Party** empieza una partida: jugadores, tablero —hay veinte, de los tres juegos—, turnos y reglas. **Minigames** es para jugarlos
  sueltos, todos seguidos o en torneo.
- **Hasta cuatro mandos.** Para decir cuál es de cada uno, **Options** → **Controls** → **Assign Players**, y cada jugador pulsa un botón del
  suyo.
- **Cuántas imágenes por segundo** se ve arriba, en el centro. Se quita en el menú principal, abajo a la derecha: **Show FPS and Delay**.
- **La partida se guarda sola** al empezar cada turno, desde el segundo. Se quedan las cinco más nuevas, en **Load Game**.
- **Salir con el botón Xbox** detiene el juego. Para seguir donde estaba, pulsa otra vez ese botón y elige ahí el juego: probado a los diez minutos.
  Si lo abres desde Dev Home, o has abierto otro juego, empieza de nuevo y **vuelve solo a la partida**, al principio del último turno guardado.
- **En línea**, con quien tenga también la 1.0.5, sea en otra Xbox, en Windows o en Linux: **Online** → **Host a Room**, y pasas el código que
  sale; o escribes el que te den en **Room code**, y **Join**. Para escribir, pulsa **A** sobre el campo: sale el teclado de la consola.

Los minijuegos dicen qué botón de la N64 hay que pulsar. De fábrica son estos, y se cambian en **Options** → **Controls**:

| En la N64 | Mando de Xbox | Teclado USB |
|---|---|---|
| Palanca | Palanca izquierda | `W` `A` `S` `D` |
| **A** | **A** | `Espacio` |
| **B** | **X** o **B** | `Mayús` izquierda |
| **Z** | **LT** | `Q` |
| **R** | **RT** | `R` |
| **L** | **LB** | `E` |
| **Start** | **Menú** | `Enter` |
| Botones **C** | Palanca derecha. También **Y** es C izquierda, y **RB**, C abajo | Las flechas |
| Cruceta | Cruceta | `I` `J` `K` `L` |
| El menú del juego, en mitad de una partida | **Vista** | `Esc` |

En los menús, **A** elige y **X** vuelve atrás.

## 9. Actualizarlo o quitarlo

**Un paquete nuevo**, con otras imágenes o porque esta receta ha cambiado: `git -C marioparty-ultimate-xbox pull`, y después otra vez los
pasos 2 (solo su última línea), 4 y 6, subiendo la versión cada vez: la consola no admite un paquete distinto con el mismo número, ni uno
más bajo. Cierra el juego e instálalo encima, como en el paso 7: las ROM, las partidas y los ajustes se quedan.

**Quitarlo de la consola**: en Dev Home, sobre el juego, el botón **Ver** y **Uninstall**. ⚠ Se lleva **tus partidas** y las ROM: están en
`LocalState`, y el **File explorer** del portal deja bajarlas antes, archivo por archivo.

**Del PC**: borra `C:\mpu`. Y el certificado, si no lo quieres para nada más: en `certmgr.msc`, dentro de **Personal**, y la copia que
Windows deja en **Entidades de certificación intermedias**.

## Si la consola dice que no hay sitio

La primera instalación de un programa pasa por una zona de la consola de solo 5 GB, que comparten todos los que instales. Si está casi
llena contesta `There is not enough space on the disk` (`0x80070070`), aunque quede sitio de sobra en el resto. Las actualizaciones
van a otro lado. Así que se instala primero un paquete mínimo, la **semilla**, y después el de verdad, que ya es una actualización:

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde `C:\mpu` (escribe antes `cd C:\mpu`).

```powershell
powershell -ExecutionPolicy Bypass -File marioparty-ultimate-xbox\tools\empaquetar.ps1 -Version 0.9.0.0 -Semilla
```

Instala `C:\mpu\paquetes\MarioPartyUltimate_0.9.0.0_x64-semilla.msix` como en el paso 7, no lo abras, y repite el paso 7 con el
paquete de verdad.

## Cuando algo sale mal

| Lo que ves | Lo que es |
|---|---|
| `A Visual Studio 2022 le falta: …` | Ese componente no está instalado: añádelo con el instalador de Visual Studio |
| `Falta Python 3.10 o más nuevo` | No hay Python, o es viejo. Un Windows nuevo trae un `python` que solo abre la Tienda: ese no vale |
| `La carpeta … lleva espacios`, o `La ruta … es larga` | Usa otra carpeta, como `C:\mpu` |
| Falla un paso que empieza por `preparar-` | No hay conexión, o se ha cortado. Vuelve a ejecutarlo |
| `… no es el archivo que se esperaba` | La descarga llegó mal: aparta ese archivo de `descargas\` y vuelve a ejecutar `preparar.ps1` |
| `FALTA Mario Party …` | Esa ROM no está en la carpeta, o es de otra región o está retocada |
| La consola rechaza el paquete, o lo instala y sigue siendo el de antes | La versión no ha subido: el paso 6 con un `-Version` más alto |
| El juego está instalado, y al abrirlo no hace nada | No hay ningún perfil iniciado en la consola: pasa después de cada reinicio |
| En el portal no está `LocalState`, o falla al subir las ROM | El juego aún no se ha abierto: su carpeta no existe hasta entonces. El final del paso 7 |
| Un juego dice **Not found** | Su ROM no está en `LocalState`, o se cambió su nombre: el final del paso 7 |
| `Different game files`, en una sala | No todos tienen la 1.0.5 |
