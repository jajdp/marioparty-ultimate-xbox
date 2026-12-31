# How it works

*(Español: [HOW-IT-WORKS.es.md](HOW-IT-WORKS.es.md))*

## The way, script by script

| Script | What it does |
|---|---|
| `preparar.ps1` | Brings the game's code and that of its libraries, each at its commit, and puts the patches on them: first those of the game's author and then those in `patches/`. It also downloads what already comes built for the console, and Zig |
| `roms.ps1` | Tells your three ROMs by what is in them and leaves them with the name the game looks for |
| `compilar.ps1` | Turns the ROM's code into C and compiles it (`construir.py`): first the game and its libraries, and then the program for the console, with the entry point in `src/main.cpp` |
| `empaquetar.ps1` | Puts together the program, the libraries and the menus, with your certificate's name and the version in the manifest; draws the images that are missing (`imagenes.ps1`), and packages and signs. The ROMs do not go in |

What they share is in `comun.ps1`: where each thing goes, how Visual Studio and Python are found, and how each step leaves its log.

## The pieces

A **recompilation** turns the machine code of a ROM into C, function by function, and compiles it like any other program. Mario Party Ultimate
starts from that of *Mario Party 3*. It reads the boards, the drawings and the music of the other two games from their ROMs, and it interprets the
code of their minigames as you play.

That is why all three are needed, and twice: on the PC, to build, and on the console, to play.

| Piece | What it does |
|---|---|
| **N64Recomp** | Turns the ROM's code into C |
| **N64ModernRuntime** | Does what the N64's system did: threads, timing, sound and saves |
| **RT64**, with **plume** | Draws what the ROM says to draw, with Direct3D 12 |
| **RecompFrontend**, with **RmlUi** | The menus, the settings and the controllers |
| **SDL2** and **libuwp** | The console's window, controller and sound |

The rest is what a Windows program takes for granted and the console does not do:

| The game expects | On the console | What is done |
|---|---|---|
| The `main()` to be its own | It belongs to the system | Its own changes name, and it is called from `src/main.cpp` |
| To read and write next to the program | That folder is read-only | The ROMs, the settings and the saves go to `LocalState`, which the portal shows |
| To open other programs | It cannot be done | What they did is done inside: [the *Mario Party* backgrounds](#the-mario-party-backgrounds) |
| To pick the ROM with the Windows file window | There is none | The console's own picker, and the ROM chosen is copied to `LocalState` |
| A keyboard that is always there | You have to ask for its own, and until you do SDL2 does not pass on what a USB one types either | It comes up when **A** is pressed on a text field, and what a USB one types always gets through. While it is up, the controller belongs to the keyboard: the menus do not move |
| To turn SDL2 on all at once | The console's has no rumble, and when asked for it, it turns nothing on, not even the controllers | Its parts, one by one, and not the rumble |
| 4 GB of addresses for the N64's memory | That is nearly all a game has | 512 MB, which is more than enough |
| What it writes to be seen | There is nowhere | It goes to files: [What it leaves on the console](#what-it-leaves-on-the-console) |
| GameCube controller adapters, over USB | An app cannot talk to them | They are left out, and so are the Switch 2 controllers |

## The corrections go first

The game's author writes many functions of the original game again: the wide screen, the boards of the other games, the menus. Those are the
**corrections**. They are compiled for the N64's processor, turned into C like the rest of the ROM, and **they have the same names as the functions
they replace**. On a PC the linker swaps them because they go first. Here everything is a library, and from a library the linker only takes what it
is missing: some functions stayed in their old version, and the game closed as it started with
`setjmp: called outside the process scheduler's patches`.

So that library goes first and whole (`/wholearchive`), and at the end `construir.py` looks in the linker's map to see that all 668 are in their
new version. If one is missing, it stops.

## The *Mario Party* backgrounds

On a PC, the first time the game is opened, another program —the recompilation of *Mario Party*— unpacks the backgrounds of its eight boards and
keeps them in a file. An app on the console cannot open another program. `tools/gen_mp1_hvq.py` takes out of that recompilation only the thirteen
functions that unpack, and `src/mp1_backgrounds.cpp` runs them with a memory of their own. Out comes **the same file, byte by byte**: 105
backgrounds, in a quarter of a second on a Series S. It is done once, and kept in `LocalState\mp1_backgrounds2.bin`.

## The shaders

RT64 draws every new thing with a shader that is good for everything, while it compiles a tailor-made one on another thread. On the console three
things had to change:

- **The one that is good for everything did not get through the console's compiler.** Daniel Worley rewrote it for their version of RT64, and
  that is the one used here.
- **Whole scenes in black.** That shader throws away the sides of the triangles that are not seen, and on the console the value that tells them
  apart, `SV_IsFrontFace`, comes the other way round: it was throwing away the ones that are seen. Now it throws none away.
- **One scene stopped the game for 200 seconds.** A texture with several sizes (*mipmaps*) that repeat in different ways asked for a shader with
  every case in it, and that one takes minutes to compile. On the console the way of the first size is used for all of them, and the ordinary one is
  enough, which takes 0.3 s. All that changes is how the smaller sizes repeat.

## The antialiasing

To smooth the edges, RT64 looks at two points of each pixel, and it chooses where: both down and to the right of the center, at 2/16 and 6/16 of a
pixel, so that the flat drawings of the N64 fall where they should. The console lets them be chosen but, from what was measured, when it shares out
the triangles over the screen it only looks as far as its usual pattern goes, which is 4/16. If the second point was all that a triangle covered of a
piece of the screen, that point was left unpainted: specks on the characters, dashes in the sky and, depending on where the camera stopped, a dark
line right across the board. It does not happen on a PC.

The two points are now at 0/16 and 4/16, the same distance apart. In the same scene, the specks went from about 1,300 to 25, the same as on a PC,
which belong to the drawing. With **4X** in **Options** → **Graphics** the same happened, by 1/16, and it is fixed in the same way.

## The focus of the menus

RecompFrontend decides by itself which button comes next, from where each one is on the screen. In **Free Play**, choosing a minigame, that went
wrong in four ways. They are the game's own, on a PC too, so the change is not only for the console:

| What happened | Why | Now |
|---|---|---|
| Down went diagonally, to the next column, and the next one came back | The distance was measured between opposite edges: two buttons in the same column came out 444 apart, their width, and the one in the next column, 12 | Those that share a column are at zero: it goes to the next row, to the one below |
| Up, out of the list, went to the first button of the row above | Going into another row, they all came out at the same distance, and the first one won | It goes to the one in line |
| From the sixth row on, what was chosen could not be seen | Nothing scrolled the list | The list goes with it |
| When a page opened no button was lit, and the first presses did nothing | The focus stayed on the page before, already hidden | It goes to the first button of the page, once the one that opened it is let go |

Pressing at random in that list, 519 of 1,076 moves went to the wrong button before; now, none of 1,318.

It waits for the button to be let go because, held down, it repeats twenty times a second: it would choose on the new page too. The corrections of
the game are not touched, so online it is still the same version.

## Playing online

It works, between an Xbox and a PC too. It was tried between a Series X and the Windows program built from this same code, inside one home network
and with a script pressing the players' buttons: whole turns on a board and a four-player minigame, without the two sides ever drifting apart.
On a Series S a room was opened and the PC came into it, without going on to play. **Over the real internet it has not been tried**, nor against the
program its author publishes.

The game only puts together people with **the same version**, and it does not trust the number: it compares what is in the corrections once they are
compiled. Compiled with another clang they work the same, but they are not the same, and for everyone else it would be another version. With the
clang 19.1.7 that comes in Zig 0.14.1 they come out **identical, byte by byte**, to those in the Windows program its author publishes: 936,368
bytes. That is why it is that version of Zig, and no other.

When its author publishes the next one, this recipe will stay on 1.0.5 until it is brought up to date, and until then it will not be able to play with
whoever has the new one.

What it sends, according to its author: the players find each other with encrypted messages that go through [ntfy.sh](https://ntfy.sh), and by asking
a public server of Google or Cloudflare what their own address is. After that they connect to each other. Once in the game, nobody's address
is shown. The times of the speedrun (**Speedrun**) are only sent if you ask for it.

What this version does not do is look for new versions: on the console, only the system can change an app's files.

## Going back to where you were, and starting again

Leaving with the Xbox button stops the game, and coming back to it from the guide goes on where it was. The console ends it when another game is
opened, or this same one from Dev Home. When it is opened again, the console says how it ended the time before: if the console closed it, and there
was a party under way, the game loads it and goes on from the start of the last turn saved. If the player closed it from the guide, it starts at the
menu. SDL does not pass that notice on, as it comes before SDL does, and so `src/main.cpp` stands in front to hear it.

**Restart Now**, on the ROMs page, needs the game to close and open again. A program on the console cannot open itself: the system is asked to do
it. As the system then says, too, that it was the one that closed it, the request carries a mark, so as not to take it for the case above.

## How it runs

Measured on 2026-12-30, at 1920×1080, with four players of the game's own:

| | Xbox Series S | Xbox Series X |
|---|---|---|
| In the minigames, on average | 59.8 FPS | 59.3 FPS |
| On the boards, on average | 59.3 FPS | 59.3 FPS |
| The frame that took the longest, once under way | 484 ms | 328 ms |
| Memory, at most, of the 5 GB the console gives | 2.0 GB | 2.2 GB |

What brings the average down are pauses when going from one screen to another: one to three tenths of a second, and up to half a second when a
board loads. While playing, it runs at 60.

## What it leaves on the console

In `LocalState`, which the portal's **File explorer** shows:

| | |
|---|---|
| `marioparty.us.z64`, `marioparty2.us.z64` and `marioparty3.n64.us.1.0.z64` | Your ROMs |
| `ultimate_saves\` | Your saved games, the five newest |
| `general.json`, `graphics.json`, `sound.json`, `controls.json` and `ultimate_menu.txt` | The settings |
| `mp1_backgrounds2.bin` | The backgrounds of the *Mario Party* boards. It can be removed: they are made again |
| `arranque.txt` and `arranque-anterior.txt` | The start step by step, and the crashes, with the place in the code |
| `ritmo.txt` and `ritmo-anterior.txt` | Every 10 seconds, how many frames per second it was running at, how long the longest one took and how much memory it used |
| `salida.txt` and `errores.txt`, and those of the time before | What the game writes for whoever programs it |

The places that come up in `arranque.txt` (`MarioPartyUltimate.exe+0x…`) are looked up in `compilado\MarioPartyUltimate.map`.

## Switches for testing

Two text files in `LocalState`. Without them, everything is the way it should be:

- `argumentos.txt`, with an option of the game on each line.
- `entorno.txt`, with variables, one per line, like `NAME=value`.

The game brings its own for playing by itself: `tools/boards.ps1` and `tools/sweep.ps1`, in its code, say which ones.

## How it was checked

**The recipe.** The guide was followed from an empty folder, with the PowerShell that comes with Windows, and so was the part about updating. The package
that came out was installed on a Series S, the seed first and then the game; it was opened, it played by itself, and it was removed. With this
version it was followed again, up to the package. The program is the same one that has been played on the consoles: in the linker's maps, its 45,096
code symbols have the same name and are in the same place.

**The game**, with four players of its own and the options its author uses for testing it, at normal speed:

| Test | Detail |
|---|---|
| The 156 minigames for several players | One after another, without the game ever closing: the 98 of *Mario Party* and *Mario Party 2* on the Series X, and the 58 of *Mario Party 3* on the Series S, these with the package before this one, which differs only in the antialiasing |
| The 32 for one player | All of them seen on the Series S, with a script pressing **A** now and then, without the game ever closing |
| Parties | Eleven minutes on a board of each game, on both consoles, with their minigames; and on the Series S, also, a short party of each game through to the final table |
| The first start | Without the ROMs: it shows the page that asks for them, and **Choose ROM** opens the console's own picker. Until it is opened once, there is no folder to upload them to; with the three in their place and opened again, the menu |
| The lines the antialiasing used to leave ([further up](#the-antialiasing)) | None in 529 photos at 1080p, of 98 minigames and of three boards |
| The menus | 17 pages. Choosing a minigame, down, up and sideways, eighteen rows and back, on both consoles; and on a PC, some 25,000 presses at random in 33 of the menus: none went to the wrong button, and the chosen one was always in sight |
| Typing | Pressing **A** on the field brings up the console's keyboard, and what is typed stays |
| Leaving with the Xbox button | In the middle of a party, and back from the guide after ten minutes: it goes on where it was |
| Going back to the party | Closed from the portal, which for the game is the same as the console closing it, and also opened the way Dev Home does while it was stopped: it goes on from the last turn. With **Restart Now**, the menu |
| Online | Against a PC, inside one home network: [further up](#playing-online) |
| Updating | A package with a higher version, installed on top: the ROMs, the saves and the settings stay |

**With a controller**, one person has played it on the Series S, and it works well. That is how the fault in [the menus](#the-focus-of-the-menus)
came up, and played again with this version, they go where they should.

**Not tested on the console:** a whole party played by people, several real controllers at once, the sound compared with the PC game's, playing online
over the internet, the speedrun, choosing a ROM by hand, mods, and closing the game from the guide. Nor, on the Series X, a real controller.
