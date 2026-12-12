*********************************************************************
* bcopy.inc - identical in ALL ROM banks, lives at >7FCC.  Bank-switch calls from bank 0.
* FARCALL:  BL @FARCALL  / DATA routine   run a routine in bank 1 (bank-select write to >6002)
* FARCALL2: BL @FARCALL2 / DATA routine   run a routine in bank 2 (>6004)
*   R10 = stack, R0 is clobbered.  The routine ends with RT; bank 0 is restored before returning.
*********************************************************************
FARCALL MOV *R11+,R0
       DECT R10
       MOV  R11,*R10
       CLR  @>6002
       BL   *R0
       JMP  FRET
FARCALL2 MOV *R11+,R0
       DECT R10
       MOV  R11,*R10
       CLR  @>6004
       BL   *R0
FRET   CLR  @>6000
       MOV  *R10+,R11
       RT
BOOT   CLR  @>6000             a loader that powers up in another bank is sent to bank 0
       B    @START
