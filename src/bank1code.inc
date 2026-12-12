* bank 1 routines (called through FARCALL).  Fixed entry points: SNDT1 = >7F00, HLPD = >7F70
* SNDT1: one frame of the sound sequencer (same stream format as before)
SNDT1  MOV  @SNDP,R1
       JEQ  STX
       MOV  @SNDW,R2
       JEQ  ST1
       DEC  @SNDW
STX    RT
ST1    CLR  R2
       MOVB *R1+,R2
       CI   R2,>4000
       JL   STOUT
       CI   R2,>8000
       JHE  STOUT
       CI   R2,>7F00
       JEQ  STEND
       SRL  R2,8
       AI   R2,-64
       MOV  R2,@SNDW
       MOV  R1,@SNDP
       RT
STOUT  MOVB R2,@SNDPT
       JMP  ST1
STEND  CLR  @SNDP
       LI   R2,>9F00
       MOVB R2,@SNDPT
       LI   R2,>BF00
       MOVB R2,@SNDPT
       LI   R2,>DF00
       MOVB R2,@SNDPT
       LI   R2,>FF00
       MOVB R2,@SNDPT
       RT
SNDEND EQU  $
       AORG >7F70
* HLPD: R1 = RLE stream in bank 1, R8 = VDP data port.  token 0 = end,
*       1-127 = that many literal bytes, >80+n = repeat next byte n times
HLPD   CLR  R2
       MOVB *R1+,R2
       JEQ  HDX
       CI   R2,>8000
       JHE  HDR
       SRL  R2,8
HDL    MOVB *R1+,*R8
       DEC  R2
       JNE  HDL
       JMP  HLPD
HDR    ANDI R2,>7F00
       SRL  R2,8
       MOVB *R1+,R3
HDR1   MOVB R3,*R8
       DEC  R2
       JNE  HDR1
       JMP  HLPD
HDX    RT
       AORG >7FA0
* BCV: copy R2 bytes from R1 (bank 1) to the VDP data port (R8).   BMV: same, to CPU memory at R3.
BCV    MOVB *R1+,*R8
       DEC  R2
       JNE  BCV
       RT
       AORG >7FA8
BMV    MOVB *R1+,*R3+
       DEC  R2
       JNE  BMV
       RT
