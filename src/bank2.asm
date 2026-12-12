*********************************************************************
* YAHTZEE 99 VS - ROM bank 2: the computer player.  Self-contained: it only touches
* scratchpad variables, so it never has to call back into bank 0.
*********************************************************************
       COPY "b0start.inc"
RNG    EQU  >8340
ROLLS  EQU  >8356
DICE   EQU  >837E
SCORES EQU  >83B0
       AORG >6000
       BYTE >AA,>01,>00,>00
       DATA 0,PROG,0,0
PROG   DATA 0,BOOT
       BYTE 13
       TEXT 'YAHTZEE 99 VS'
       EVEN
       AORG >6040
       COPY "bank2ai.inc"
       AORG >7FCC
       COPY "bcopy.inc"
       END
