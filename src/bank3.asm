*********************************************************************
* YAHTZEE 99 VS - ROM bank 3: spare (room for future features).  Header and boot only.
*********************************************************************
       COPY "b0start.inc"
       AORG >6000
       BYTE >AA,>01,>00,>00
       DATA 0,PROG,0,0
PROG   DATA 0,BOOT
       BYTE 13
       TEXT 'YAHTZEE 99 VS'
       EVEN
       AORG >7FCC
       COPY "bcopy.inc"
       END
