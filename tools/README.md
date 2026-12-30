# tools/

*(Español: [README.es.md](README.es.md))*

They are run in this order, as [`../docs/INSTALL.md`](../docs/INSTALL.md) says:

| | |
|---|---|
| `preparar.ps1` | Downloads the game's code and that of its libraries, puts the changes on them, and brings what comes already built for the console, and Zig |
| `roms.ps1 -Carpeta 'D:\ROMS'` | Looks there for your three ROMs and copies them with the names the game expects |
| `compilar.ps1` | Builds the game. If you change something, it only builds that again |
| `empaquetar.ps1 -Version 1.0.0.0` | Packages it and signs it with your certificate. With `-Semilla`, a minimal package, for when the console says there is no room |

These are the ones they use, and are not run on their own:

| | |
|---|---|
| `comun.ps1` | What the others share |
| `roms.py` | What `roms.ps1` does: telling each ROM by what is in it |
| `construir.py` | What `compilar.ps1` does: what is built, in what order and with which options |
| `gen_mp1_hvq.py` | Takes out of *Mario Party*'s code the thirteen functions that decompress its boards' backgrounds |
| `imagenes.ps1` | Draws the images missing from the package |

There is no path to edit: everything goes in the folder that contains this repository. Each step leaves all it says in
`registros\`, next to it. What the scripts say, and their comments, are in Spanish.

⚠ What you change by hand in `juego\` is lost when this recipe changes: `preparar.ps1` leaves it as it comes again.

`-Version` has to go up with every package. The console does not replace an installed package with one that has the same version, and the
failure makes you think it is the new build that is wrong.
