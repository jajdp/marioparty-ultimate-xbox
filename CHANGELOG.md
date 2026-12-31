# Changelog

## 1.0.2 — 2026-12-30

The menus go where you press. Nothing else changes in the game.

- **Up, down, left and right go to the button that is there.** In the list of **Free Play**, down went to the next column and back, and up, out of the
  list, to the first button of the row above.
- **The list scrolls with what is chosen.** From the sixth row on, there was no seeing which one it was.
- **When a page opens, its first button is already chosen.** The first presses were spent on the page before, out of sight.

It was found playing the game with a controller, on a Series S, and it has been played there again with this version: the menus and the game work
well. The fault comes from the game itself, and happens on a PC too. To put this on, [update](docs/INSTALL.md#9-updating-it-or-removing-it): the
ROMs, the saves and the settings stay.

## 1.0.1 — 2026-12-30

The guide had a step missing. The game, its patches and the package are the same as in 1.0.0.

- **Step 7 of the guide now says to open the game once before uploading the ROMs.** That is what creates its folder: until then the portal does not
  show it, and uploading fails. It was followed again on a console without the game.
- It also says what leaving with the Xbox button does. The game stops, and coming back to it from the guide goes on where it was: tried after ten
  minutes. It used to say that the console closed it after a while.
- The scripts work too from a `cmd` or a Git Bash that was itself opened from PowerShell 7. Windows PowerShell could not find some of its own
  commands there, and they stopped.

## 1.0.0 — 2026-12-30

First release, on Mario Party Ultimate 1.0.5.

- Four scripts that go from an empty folder and your three ROMs to a signed package for an Xbox Series X or Series S in Developer Mode.
- 60 FPS at 1080p on both consoles, with the 20 boards and the 188 minigames of the game.
- The corrections of the game come out identical to those in its author's Windows program, which is what the game compares to play online.
- The antialiasing leaves no specks or lines at the seams of what is drawn, as it did on the console.
- The party goes on from the last turn saved when the console has closed the game.
- The backgrounds of the *Mario Party* boards are made inside the game, without another program.
- The console's keyboard comes up to type a room's code or a name, and a USB one works too.
- It does not look for new versions: on the console, only the system can change an app's files.
