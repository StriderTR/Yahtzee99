# Yahtzee 99

A modern take on the 1979 dice classic for the Texas Instruments TI-99/4A, made for the PICO9918 and F18A.

<p align="center"><img src="https://stridertr.github.io/ClassicGeekSoftware/yahtzee99.jpg" alt="Yahtzee 99 screenshot"></p>

## Download

**[Get the latest release](https://github.com/StriderTR/Yahtzee99/releases/latest)**

Please see the PDF manual for detailed instructions.

Looking for the NES version? See [Yahtzee 99 NES Edition](https://github.com/StriderTR/Yahtzee99NES).

## Ways to play

- **Solo:** beat your own best score
- **Vs. Computer:** take on the computer player
- **Two players:** take turns, with an optional Challenge mode where both get the same first roll

## Requirements

- A Texas Instruments TI-99/4A with a PICO9918 or F18A
- A ROM loader such as PicoPEB or FinalGROM99

The game is a single 32K banked cartridge image, `YAHTZEEVS9-8.bin`. Keep the `-8` in the file name.

This build is confirmed on a PicoPEB with a PICO9918 and FinalGROM 99.

## Controls

| Action | Control |
|---|---|
| Roll / Score | Joystick fire or ENTER |
| Hold a die | Keys 1-5 |
| Move | E / X or joystick |
| Help | FCTN+7 |
| Back to title | Q |
| Exit to TI screen | FCTN+= |

## The computer player

For each way of holding the dice, the computer tries a set of sample re-rolls, scores each result against the open boxes and keeps the hold with the best average. In simulated solo games it averages about 236 points. Several different play styles for the computer were tested in simulation using a C simulator created by Claude, over 300,000 in fact, to make playing the computer as challenging as possible for the platform. This makes the game more challenging than the 1979 classic.

## Building from source

You need Python 3 with NumPy and Pillow. From the project folder, run:

```
python3 tools/build.py
```

This writes `out/yahtzee99.bin`, the 32K cartridge image.

| Folder | Contents |
|---|---|
| `src/` | TMS9900 assembly source |
| `tools/` | Build script, assembler, emulator, tests and manual generator |
| `man/` | Screenshots used in the manual |

| Bank | Source | Contents |
|---|---|---|
| 0 | `src/yahtzee.asm` | Program, game logic, text, computer-turn control |
| 1 | `src/bank1.asm` | Graphics, sounds, help pages |
| 2 | `src/bank2.asm`, `bank2ai.inc` | Computer player |
| 3 | `src/bank3.asm` | Spare |

`tools/mkmanual_vs.py` builds the manual and also needs ReportLab.

## Credits

Created by **The Classic Geek** and Claude (Claude Sonnet 5.5), 2026.

Visit [The Classic Geek blog](https://theclassicgeek.blogspot.com) and the [Software Repository](https://stridertr.github.io/ClassicGeekSoftware/).

## License

Yahtzee 99 is 100% freeware and open source, for anyone to do with as they please. I only ask that you link back to [The Classic Geek blog](https://theclassicgeek.blogspot.com) for as long as it exists.
