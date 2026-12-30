# Dependencies

*(Español: [DEPENDENCIES.es.md](DEPENDENCIES.es.md))*

## What the scripts bring, and in which version

`preparar.ps1` brings the game and its libraries at those exact commits, and checks Zig by its SHA-256.

| | Version |
|---|---|
| [Mario Party Ultimate](https://github.com/FuzzynessUK/MarioPartyUltimate), the game | 1.0.5, commit `4e11ae84`. GPL-3.0 |
| Its libraries, at the commits the game itself names | [RT64](https://github.com/rt64/rt64) `5473732a` · [N64ModernRuntime](https://github.com/N64Recomp/N64ModernRuntime) `cdf5abbd`, which brings [N64Recomp](https://github.com/N64Recomp/N64Recomp) `81213c18` · [RecompFrontend](https://github.com/N64Recomp/RecompFrontend) `b2c5c18d` · [mario-party-engine](https://github.com/n64hub/mario-party-engine) `637a8677` |
| The other two games, whose corrections are used | [mario-party-recomp](https://github.com/n64hub/mario-party-recomp) `86810375` · [mario-party-2-recomp](https://github.com/n64hub/mario-party-2-recomp) `8e4ef8b7` |
| The decompilations of the three, for the names of their functions | [marioparty](https://github.com/mariopartyrd/marioparty) `26dca4f3` · [marioparty2](https://github.com/mariopartyrd/marioparty2) `020a95ae` · [marioparty3](https://github.com/mariopartyrd/marioparty3) `00e1059e` |
| SDL2 2.28.5, dxcompiler, FreeType and libuwp, already built for the console | From [worleydl/uwp-dep](https://github.com/worleydl/uwp-dep), branch `rt64`, commit `ac41fe92`. Each with its license, in its `lic` folder; `dxil.dll` is Microsoft's, on Microsoft's terms |
| [Zig](https://ziglang.org), for the clang inside it. It does not go in the package | 0.14.1, with clang 19.1.7. SHA-256 `554f5378228923ffd558eac35e21af020c73789d87afeabf4bfd16f2e6feed2c` |

⚠ **With another version of Zig you could not play online with everybody else.** The game compares what comes out of that clang with what the
other players have, and it has to be identical: [Playing online](HOW-IT-WORKS.md#playing-online).

**With another version of the game**, what may not fit is `patches/`. Nobody has tried it here. Online, only those with the same version play
together: when its author publishes a new one, this recipe stays at 1.0.5 until it is brought up to date.

## What you bring

| | |
|---|---|
| Your three ROMs | The US ones. SHA-1: *Mario Party* `1159bd56730094bfc71be30113e1cfc8bacf34f3`, *Mario Party 2* `166eda1c05670d337e2c3f15a5db528ae1e5d6e3`, *Mario Party 3* `6beb80ff822b96bcf85dcdb512e8b2b7969d8259` |
| Visual Studio 2022 | With **Desktop development with C++**, **C++ Clang Compiler for Windows** and **Universal Windows Platform tools**. The compiler, CMake and Ninja, the console's libraries, and `makeappx` and `signtool` come from there |
| Git | Any recent version |
| Python | 3.10 or newer. Nothing is installed into it |
| PowerShell | The **5.1** that comes with Windows. The commands have `-ExecutionPolicy Bypass` because a fresh Windows does not run scripts |
| An Xbox | In **Developer Mode**, with a profile signed in |
