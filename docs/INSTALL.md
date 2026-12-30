# Building and installing it

*(Español: [INSTALL.es.md](INSTALL.es.md))*

From an empty folder to the game on the console. It was followed that way, with the commands on this page, before publishing it. On a fast
PC it took a quarter of an hour, nearly all of it downloads: some 400 MB.

## 1. What you need

| | |
|---|---|
| **Your three ROMs** | *Mario Party*, *Mario Party 2* and *Mario Party 3*, **the US ones**. There is none here, and nothing about where to get them |
| **Windows** | 10 or 11, 64-bit, and some 3 GB free on the drive you build on |
| **[Git](https://git-scm.com/downloads/win)** | Any recent version |
| **[Python](https://www.python.org/downloads/windows/)** | 3.10 or newer |
| **[Visual Studio 2022](https://visualstudio.microsoft.com/vs/older-downloads/)** | Community is enough, and free. In its installer: the **Desktop development with C++** workload, and under **Individual components**, **C++ Clang Compiler for Windows** and **Universal Windows Platform tools** (`Microsoft.VisualStudio.ComponentGroup.UWP.Support`), which its search box finds by name |

If something is missing, the scripts stop at once and say what. What they say is in Spanish.

**All the commands on this page go in the same place:**

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From the folder made for this, `C:\mpu`.

## 2. Downloading everything

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. These lines make the folder, `C:\mpu`, and go into it.

```powershell
mkdir C:\mpu
cd C:\mpu
git clone https://github.com/jajdp/marioparty-ultimate-xbox
powershell -ExecutionPolicy Bypass -File marioparty-ultimate-xbox\tools\preparar.ps1
```

The folder can be another one, as long as its path is **very short** and **has no spaces**: there are very deep folders inside.

`preparar.ps1` brings the game's code and that of its libraries, and puts the changes on them: first those of the game's author and then
ours. It also brings SDL2 and the rest already built for the console, and Zig, because there is a clang inside it that can make N64 code.

**It went well if** it ends with a green line, `todo listo en C:\mpu`. If it is cut short, run it again: what is already there
stays as it is.

## 3. Your ROMs

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From `C:\mpu` (type `cd C:\mpu` first). Change `D:\ROMS` to the folder where you have them.

```powershell
powershell -ExecutionPolicy Bypass -File marioparty-ultimate-xbox\tools\roms.ps1 -Carpeta 'D:\ROMS'
```

It also looks in the folders inside and in the `.zip` files, and tells them by what is in them: it makes no difference what they are
called, or whether they are `.z64`, `.n64` or `.v64`. It copies the three to `C:\mpu\para-la-consola`; yours are not touched.

**It went well if** it names all three. If it says `FALTA`, that one is not the US one, or it has been altered.

## 4. Building the game

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From `C:\mpu` (type `cd C:\mpu` first).

```powershell
powershell -ExecutionPolicy Bypass -File marioparty-ultimate-xbox\tools\compilar.ps1
```

It turns the code in the *Mario Party 3* ROM into C, and compiles it with that of the game and its libraries: some three minutes on a PC
with many cores, and quite a bit longer on a modest one.

**It went well if** the last line starts with `listo: C:\mpu\compilado\MarioPartyUltimate.exe`.

## 5. The certificate

A console only installs signed packages, and the signature is yours. **Once and never again**, make a certificate:

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From any folder.

```powershell
New-SelfSignedCertificate -Type Custom -Subject 'CN=My Xbox packages' -FriendlyName 'My Xbox packages' `
    -KeyUsage DigitalSignature -CertStoreLocation 'Cert:\CurrentUser\My' -NotAfter (Get-Date).AddYears(5) `
    -TextExtension @('2.5.29.37={text}1.3.6.1.5.5.7.3.3', '2.5.29.19={text}')
```

It stays in your Windows user, and the console does not need a copy. If you already made one for another game, the same one will do.

## 6. The package

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From `C:\mpu` (type `cd C:\mpu` first).

```powershell
powershell -ExecutionPolicy Bypass -File marioparty-ultimate-xbox\tools\empaquetar.ps1 -Version 1.0.0.0
```

**It went well if** it ends with `listo: C:\mpu\paquetes\MarioPartyUltimate_1.0.0.0_x64.msix`. Next to it it leaves
`Microsoft.VCLibs.x64.14.00.appx`, Microsoft's C++ libraries, which the console asks for. If you already had other certificates of
yours, it stops and lists them: choose one with `-Certificado 'CN=My Xbox packages'`.

⚠ The program has code of the games inside, taken from your ROMs: the package is for your consoles, not to be shared.

The package comes out with plain images, a die on a purple background. To use your own, see [ASSETS.md](ASSETS.md).

## 7. Installing it

The console has to be in **Developer Mode** ([how to turn it on](https://learn.microsoft.com/en-us/windows/uwp/xbox-apps/devkit-activation)),
**with a profile signed in** and its portal on: in **Dev Home**, on the **Home** tab, **Remote Access Settings**, tick
**Enable Xbox Device Portal** and set a user name and a password. Dev Home itself shows the address there.

1. On the PC, open that address in a browser: `https://`, the console's numbers and `:11443` at the end. The browser warns that the
   site is not trusted, because the certificate is the console's own: go on, and type that user name and that password.
2. On **Home**, under **My games & apps**, press **Add**.
3. Choose `C:\mpu\paquetes\MarioPartyUltimate_1.0.0.0_x64.msix` and press **Next**.
4. As a dependency, choose `C:\mpu\paquetes\Microsoft.VCLibs.x64.14.00.appx`, and press **Start**.

**It went well if** **Mario Party Ultimate** shows up in that list. If the console says there is no room, see
[that section](#if-the-console-says-there-is-no-room).

**The ROMs go separately**, and are uploaded only once:

1. Open the game on the console. It does not have them yet, and it shows a page with the three games, each one with **Not found**. Go to **Exit**,
   at the bottom right, and press **A**. ⚠ That first time is what creates its folder: until then the portal does not show it, and uploading fails.
2. In the portal, **File explorer** → **LocalAppData** → the folder that starts with `MarioPartyUltimate` → `LocalState`. Upload there the three
   files in `C:\mpu\para-la-consola` as they are, without changing their names and not inside a `.zip`.
3. Open the game again.

**It went well if** instead of that page the menu comes up, with **Party**, **Minigames** and **Online**.

## 8. Playing

The first time it is opened with the ROMs it gets the backgrounds of the first game's boards ready, which takes less than a second, and shows the
menu.

- **Party** starts a game: players, board —there are twenty, from the three games—, turns and rules. **Minigames** is for playing them one
  by one, all in a row or as a tournament.
- **Up to four controllers.** To say which one is whose, **Options** → **Controls** → **Assign Players**, and each player presses a button on
  theirs.
- **How many frames per second** is at the top, in the middle. It goes away in the main menu, at the bottom right: **Show FPS and Delay**.
- **The game saves itself** at the start of every turn, from the second one on. The five newest are kept, in **Load Game**.
- **Leaving with the Xbox button** stops the game. To go on where it was, press that button again and choose the game there: tried after ten minutes.
  If you open it from Dev Home, or have opened another game, it starts again and **goes back to the party by itself**, at the start of the last
  turn saved.
- **Online**, with anybody who also has 1.0.5, be it on another Xbox, on Windows or on Linux: **Online** → **Host a Room**, and you give out the
  code that comes up; or you type the one you are given in **Room code**, and **Join**. To type, press **A** on the field: the console's
  keyboard comes up.

The minigames say which N64 button to press. These are the ones it comes with, and they are changed in **Options** → **Controls**:

| On the N64 | Xbox controller | USB keyboard |
|---|---|---|
| Stick | Left stick | `W` `A` `S` `D` |
| **A** | **A** | `Space` |
| **B** | **X** or **B** | Left `Shift` |
| **Z** | **LT** | `Q` |
| **R** | **RT** | `R` |
| **L** | **LB** | `E` |
| **Start** | **Menu** | `Enter` |
| **C** buttons | Right stick. Also, **Y** is C left, and **RB**, C down | The arrows |
| D-pad | D-pad | `I` `J` `K` `L` |
| The game's own menu, in the middle of a game | **View** | `Esc` |

In the menus, **A** chooses and **X** goes back.

## 9. Updating it or removing it

**A new package**, with other images or because this recipe has changed: `git -C marioparty-ultimate-xbox pull`, and then steps 2 (only its
last line), 4 and 6 again, raising the version every time: the console does not take a different package with the same number, nor a lower
one. Close the game and install it on top, as in step 7: the ROMs, the saved games and the settings stay.

**Removing it from the console**: in Dev Home, on the game, the **View** button and **Uninstall**. ⚠ It takes **your saved games** and the
ROMs with it: they are in `LocalState`, and the portal's **File explorer** lets you download them first, file by file.

**From the PC**: delete `C:\mpu`. And the certificate, if you do not want it for anything else: in `certmgr.msc`, under **Personal**,
and the copy that Windows leaves in **Intermediate Certification Authorities**.

## If the console says there is no room

The first installation of a program goes through a part of the console of only 5 GB, shared by everything you install. If it is almost
full it answers `There is not enough space on the disk` (`0x80070070`), though there is plenty of room everywhere else. Updates go
somewhere else. So a minimal package is installed first, the **seed**, and then the real one, which is already an update:

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From `C:\mpu` (type `cd C:\mpu` first).

```powershell
powershell -ExecutionPolicy Bypass -File marioparty-ultimate-xbox\tools\empaquetar.ps1 -Version 0.9.0.0 -Semilla
```

Install `C:\mpu\paquetes\MarioPartyUltimate_0.9.0.0_x64-semilla.msix` as in step 7, do not open it, and repeat step 7 with the
real package.

## When something goes wrong

| What you see | What it is |
|---|---|
| `A Visual Studio 2022 le falta: …` | That component is not installed: add it with the Visual Studio installer |
| `Falta Python 3.10 o más nuevo` | There is no Python, or it is old. A new Windows comes with a `python` that only opens the Store: that one will not do |
| `La carpeta … lleva espacios`, or `La ruta … es larga` | Use another folder, such as `C:\mpu` |
| A step whose name starts with `preparar-` fails | There is no connection, or it was cut. Run it again |
| `… no es el archivo que se esperaba` | The download arrived damaged: move that file out of `descargas\` and run `preparar.ps1` again |
| `FALTA Mario Party …` | That ROM is not in the folder, or it is from another region, or it has been altered |
| The console rejects the package, or installs it and it is still the old one | The version did not go up: step 6 with a higher `-Version` |
| The game is installed, and opening it does nothing | No profile is signed in on the console: it happens after every restart |
| `LocalState` is not in the portal, or uploading the ROMs fails | The game has not been opened yet: its folder does not exist until then. The end of step 7 |
| A game says **Not found** | Its ROM is not in `LocalState`, or its name was changed: the end of step 7 |
| `Different game files`, in a room | Not everybody has 1.0.5 |
