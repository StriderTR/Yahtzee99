*********************************************************************
* YAHTZEE 99 VS - ROM bank 1: raw graphics, sound streams, help pages (RLE),
* the sound-tick and help-decode routines, and the shared bank-switch window.
*********************************************************************
       COPY "b0start.inc"
SNDPT  EQU  >8400
SNDP   EQU  >834A
SNDW   EQU  >834C
       AORG >6000
       COPY "bank1.inc"
       AORG >7F00
       COPY "bank1code.inc"
       AORG >7FCC
       COPY "bcopy.inc"
       END
