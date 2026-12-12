*********************************************************************
* YAHTZEE 99  -  a modern dice game for the TI-99/4A + PICO9918 (F18A)
*
* 16K banked cartridge (2 x 8K, bank 0 = code, bank 1 = raw graphics).  Requires a PICO9918 (or F18A) VDP:
*   - ECM2 tiles (4 colours/tile) with per-position palette attributes
*   - 32x32 pixel shaded dice built from four ECM2 16x16 sprites each
*   - 64 entry 12-bit palette, animated for shimmer / blink effects
* Keyboard: 1-5 hold dice, E/X (or FCTN+E/X) or joystick move, ENTER /
* SPACE / joystick fire = select.  FCTN+= quits.
*
* Build:  python3 tools/build.py        (or xas99.py -b -R src/yahtzee.asm)
*********************************************************************
       AORG >6000

* ---------------------------------------------------------------- equates
VDPRD  EQU  >8800
VDPSTA EQU  >8802
VDPWD  EQU  >8C00
VDPWA  EQU  >8C02
SNDPT  EQU  >8400
SNDT1  EQU  >7F00          bank-1 routines (see bank1code.inc)
HLPD   EQU  >7F70
BCV    EQU  >7FA0
BMV    EQU  >7FA8
CPAI   EQU  >6040

WS     EQU  >8300
STACK  EQU  >8340

NAMET  EQU  >0000
ATTRT  EQU  >3000
SATB   EQU  >1800

* palette quads (already shifted into the high byte)
QFELT  EQU  >0000
QGOLD  EQU  >0100
QPAPA  EQU  >0200
QPAPB  EQU  >0300
QP1A   EQU  >0400
QP1B   EQU  >0500
QP2A   EQU  >0600
QP2B   EQU  >0700
QCURS  EQU  >0800
QPANEL EQU  >0900
QDIE1  EQU  >0A00
QHELD  EQU  >0B00
QDIE2  EQU  >0C00
QALERT EQU  >0D00
QLOGO  EQU  >0E00
QTRAY  EQU  >0F00

* key bits produced by SCAN
K_UP   EQU  >0001
K_DOWN EQU  >0002
K_LEFT EQU  >0004
K_RIGHT EQU >0008
K_FIRE EQU  >0010
K_1    EQU  >0020
K_N    EQU  >0400
K_HELP EQU  >2000
K_Q    EQU  >4000
K_Y    EQU  >8000

* tiles
T_FELT EQU  96
T_HLINE EQU 97
T_PIPON EQU 98
T_PIPOFF EQU 99
T_FR   EQU  100
T_ARROW EQU 92

* layout
DIEY   EQU  152
DIEYH  EQU  144

* ------------------------------------------------- scratchpad variables
RNG    EQU  >8340
FRM    EQU  >8342
KHELD  EQU  >8344
KNEW   EQU  >8346
KREP   EQU  >8348
SNDP   EQU  >834A
SNDW   EQU  >834C
NPLAY  EQU  >834E
MODE   EQU  >8350
CURP   EQU  >8352
ROUND  EQU  >8354
ROLLS  EQU  >8356
CURS   EQU  >8358
HOLDM  EQU  >835A
PSTATE EQU  >835C
SHOWD  EQU  >835E
YB     EQU  >8360
JOKER  EQU  >8364
SUMD   EQU  >8366
MAXC   EQU  >8368
MASK   EQU  >836A
H2     EQU  >836C
H3     EQU  >836E
CNT    EQU  >8370
DICE   EQU  >837E
FACE   EQU  >8388
TIMER  EQU  >8392
DYV    EQU  >839C
DXV    EQU  >83A6
SCORES EQU  >83B0
FIRST  EQU  >83CA
NBUF   EQU  >83D4
DONE   EQU  >83D8
MSGT   EQU  >83DA
TMPW   EQU  >83DC
BFLG   EQU  >83DE
SCRN   EQU  >83CC          0 title, 1 menu, 2 game, 3 game over
VBUF   EQU  >83E0          32-byte VRAM copy buffer

* ------------------------------------------------- cartridge header
       BYTE >AA,>01,>00,>00
       DATA 0
       DATA PROG
       DATA 0,0
PROG   DATA 0
       DATA START
       BYTE 13
       TEXT 'YAHTZEE 99 VS'
       EVEN

       COPY "core.inc"
       COPY "score.inc"
       COPY "screens.inc"
       COPY "play.inc"
       COPY "pages.inc"
       COPY "data.inc"
       COPY "assets.inc"
CODEEND EQU $
       AORG >7FCC
       COPY "bcopy.inc"
       END
