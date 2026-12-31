# Mario Party Ultimate on Xbox — a UWP port

How to take [Mario Party Ultimate](https://github.com/FuzzynessUK/MarioPartyUltimate) 1.0.5, which puts the three Nintendo 64 *Mario Party*
games together in one, with their 20 boards and their 188 minigames, and run it **on an Xbox Series X or Series S in Developer Mode**.

*(Español: [README.es.md](README.es.md))*

It is not an emulator. It is its author's own program, built for the console. It runs at 60 FPS at 1080p on both.

**You need your own ROMs of the three games**, the US ones. There is none here, and nothing about where to get them.

**To build it and install it: [docs/INSTALL.md](docs/INSTALL.md)**, from an empty folder to the game on the console.

## Which console it was tested on

**On an Xbox Series X and on an Xbox Series S**, both in Developer Mode. The game can play by itself, with four players of its own, and that is
how, on the consoles, it went through all 156 minigames for several players and through parties on boards of the three games. **It has also been
played with a controller, on the Series S, and it works well.** What is tested and what is not is in
[how it was checked](docs/HOW-IT-WORKS.md#how-it-was-checked).

If you play it, [say here how it went](https://github.com/jajdp/marioparty-ultimate-xbox/issues).

## What is here

| | |
|---|---|
| `tools/` | Four scripts that go from an empty folder to a signed package: they download, find your ROMs, build and package, with everything at the exact version this was tested with. And the ones they use |
| `patches/` | What changes in the game and in its libraries, one patch for each. Every patch starts by saying what it does and whose it is |
| `src/` | The entry point for the console, and what gets the backgrounds of the *Mario Party* boards ready |
| `package/` | The manifest. There is nothing to edit |
| `docs/` | [The step by step](docs/INSTALL.md), [how it works](docs/HOW-IT-WORKS.md), [the exact versions](docs/DEPENDENCIES.md) and [the package's images](docs/ASSETS.md), in English and in Spanish |

## What is **not** here

No ROM, nothing taken out of one, no built program, no package, no artwork, no signing certificate, and none of the libraries that go in the
package: the scripts bring them from where their authors publish them. See [`NOTICE.md`](NOTICE.md).

## What you need first

| | |
|---|---|
| A PC | With Windows 10 or 11, Git, Python 3 and Visual Studio 2022. [INSTALL.md](docs/INSTALL.md) says which parts of it |
| Your three ROMs | *Mario Party*, *Mario Party 2* and *Mario Party 3*, the US ones. The scripts tell them by what is in them |
| An Xbox | Series X or Series S, in Developer Mode |

## What had to be solved

This is what took the time. The recipe already takes care of all of it:

| | Symptom | Fix |
|---|---|---|
| 1 | The console only opens UWP apps, and the game is a Windows program | It is built as libraries, and an entry point of our own opens it, with SDL2 and Direct3D 12 |
| 2 | It closes as soon as it starts: `setjmp: called outside the process scheduler's patches` | The game's corrections have the same names as the functions they replace, and when linking, the old ones won. They go first and whole, and it is checked that they are all there |
| 3 | The *Mario Party* boards have no background | Another program gets them ready the first time, and an app on the console cannot open another one. They are made inside the game itself: 105 backgrounds in a quarter of a second |
| 4 | Whole scenes in black | The console's shader compiler has it the wrong way round about which side of each triangle is seen (`SV_IsFrontFace`) |
| 5 | One scene stops the game for 200 seconds | Some textures asked for a huge shader. They are drawn with the ordinary one |
| 6 | Specks, dashes and dark lines at the seams of what is drawn | The antialiasing looks at two points of each pixel, and the second one was farther from the center than the console looks: at times nothing painted it. Now both fit |
| 7 | No controller answers | The console's SDL2 has no rumble, and asking for it turns the controllers off too |
| 8 | The console closes the game when you open another one, and the party is lost | When you open it again, it goes on from the last turn saved |
| 9 | Changing a ROM asks to start again, and the game stays closed | A program on the console cannot open itself: the system is asked to |
| 10 | Playing online, the ones on a PC are “another version” | The game compares its corrections once compiled. With the same compiler its author uses they come out the same, byte by byte |
| 11 | Nothing can be typed in the menus, neither a room's code nor a name | The game never asks for the console's keyboard. Now it comes up when you press **A** on the field, and a USB keyboard works too |
| 12 | In the menus, down goes sideways, up goes back to the first button, or no button looks chosen | The game's own fault, on a PC too: it measured between the wrong edges of the buttons, did not scroll the lists, and left the focus on the page before. Now it goes to the button that is there |
| 13 | The package does not fit, though there is room | The first installation goes through a small part of the console. A minimal package goes in first, and the real one after it, as an update |

[HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md) has the detail.

## Credits and license

**Almost nothing of what makes this work is ours.** This repository is a recipe that puts together other people's work; without any one of
these pieces there would be no port.

| What it does | Who made it | License |
|---|---|---|
| **[Mario Party Ultimate](https://github.com/FuzzynessUK/MarioPartyUltimate)** — the game: the three in one, its menus, the tournament, the costumes and playing online | **Fuzzyness**, with Claude Code. The new costumes are inspired by those of **DarkDiddyKong** and **Tiquono** | GPL-3.0 |
| **[Mario Party 3](https://github.com/n64hub/mario-party-3-recomp)**, **[Mario Party 2](https://github.com/n64hub/mario-party-2-recomp)** and **[Mario Party: Recompiled](https://github.com/n64hub/mario-party-recomp)**, and **[mario-party-engine](https://github.com/n64hub/mario-party-engine)** — what it starts from | **n64hub**: AmazingAlek, Fridolin86, clintosfan and contributors | GPL-3.0 |
| **[The decompilations of the three games](https://github.com/mariopartyrd)**, and **[the first recompilation of Mario Party 3](https://github.com/Rainchus/MarioParty3-Recomp)** | **Rainchus**, PartyPlanner64, zestydevy, mrshigure, M0liusX and Mr-Wiseguy | each one, its own |
| **What it takes for the console**: [uwp-dep](https://github.com/worleydl/uwp-dep), with SDL2 and the rest already built, and their own versions of [RT64](https://github.com/worleydl/rt64-dev), [plume](https://github.com/worleydl/plume-uwp), [N64ModernRuntime](https://github.com/worleydl/N64ModernRuntime-dev) and [RecompFrontend](https://github.com/worleydl/RecompFrontend-dev), where nearly all that our patches change in them comes from | **Daniel Worley** | that of each project; libuwp's is zlib |
| **[N64Recomp](https://github.com/N64Recomp/N64Recomp)** — turns a ROM's code into C | **Wiseguy** and contributors | MIT |
| **[N64ModernRuntime](https://github.com/N64Recomp/N64ModernRuntime)** and **[RecompFrontend](https://github.com/N64Recomp/RecompFrontend)** — they stand in for the N64's own system, and bring the menus and the controllers | **Wiseguy** and contributors | GPL-3.0 |
| **[RT64](https://github.com/rt64/rt64)** and **[plume](https://github.com/renderbag/plume)** — they draw | **Dario** and contributors | MIT |
| **[RmlUi](https://github.com/mikke89/RmlUi)**, **[LunaSVG](https://github.com/sammycage/lunasvg)** and **[FreeType](https://freetype.org)** — the pages, the drawings and the letters of the menus | the **RmlUi team**; **Samuel Ugochukwu**; the **FreeType project** | MIT; MIT; FTL |
| **[SDL](https://github.com/libsdl-org/SDL)** — controllers, sound and window | **Sam Lantinga** and the SDL contributors | zlib |
| **[Lilita One](https://fonts.google.com/specimen/Lilita+One)**, **[Fredoka](https://fonts.google.com/specimen/Fredoka)** and **[PromptFont](https://shinmera.com/promptfont/)** — the letters and the pictures of the buttons | **Juan Montoreano**; **The Fredoka Project Authors**; **Yukari “Shinmera” Hafner** | OFL |
| **[Zig](https://ziglang.org)** — it brings the clang that compiles for the N64. It does not go in the package | the **Zig Software Foundation**, and the LLVM contributors | MIT, and LLVM's |

**The entry point for the console, the scripts and this documentation** are by **Recompilaciones**, under the same license as the game, the
[GPL-3.0](LICENSE).

None of these people made this version for the Xbox. If something fails on the console,
[say it here](https://github.com/jajdp/marioparty-ultimate-xbox/issues), and not to them.

*Mario Party* is © Nintendo / Hudson Soft. This project is not affiliated with them, nor with Microsoft, nor with the authors of the projects
above, and it distributes nothing that belongs to them: see [`NOTICE.md`](NOTICE.md). Rights holders can write to **jajdpmail@gmail.com**.
