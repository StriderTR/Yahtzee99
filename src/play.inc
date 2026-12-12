*********************************************************************
* play.inc  -  dice sprites, panel, turn logic
*********************************************************************
* DRAWDICE: five dice = 20 ECM2 16x16 sprites (4 per die).
*   uses FACE / DXV / DYV / HOLDM / CURP / SHOWD
DRAWDICE DECT R10
       MOV  R11,*R10
       LI   R0,SATB
       BL   @VWA
       MOV  @SHOWD,R1
       JEQ  DD9
       CLR  R4
DD1    MOV  @FACE(R4),R7
       DEC  R7
       SLA  R7,4
       SWPB R7
       MOV  @DYV(R4),R5
       DEC  R5
       SWPB R5
       MOV  @DXV(R4),R6
       SWPB R6
       MOV  @BITTAB(R4),R2
       MOV  @HOLDM,R3
       COC  R2,R3
       JNE  DD2
       LI   R1,QHELD
       JMP  DD4
DD2    LI   R1,QDIE1
       MOV  @CURP,R2
       JEQ  DD4
       LI   R1,QDIE2
DD4    MOVB R5,*R8
       MOVB R6,*R8
       MOVB R7,*R8
       MOVB R1,*R8
       AI   R6,>1000
       AI   R7,>0400
       MOVB R5,*R8
       MOVB R6,*R8
       MOVB R7,*R8
       MOVB R1,*R8
       AI   R5,>1000
       AI   R6,>F000
       AI   R7,>0400
       MOVB R5,*R8
       MOVB R6,*R8
       MOVB R7,*R8
       MOVB R1,*R8
       AI   R6,>1000
       AI   R7,>0400
       MOVB R5,*R8
       MOVB R6,*R8
       MOVB R7,*R8
       MOVB R1,*R8
       INCT R4
       CI   R4,10
       JNE  DD1
DD9    LI   R1,>D000
       MOVB R1,*R8
       MOV  *R10+,R11
       RT

* PANROW: R0=position of first cell (col 22)  R1,R2,R3 = left/middle/right tile
PANROW DECT R10
       MOV  R11,*R10
       MOV  R0,R7
       BL   @VWA
       MOVB R1,*R8
       LI   R4,8
PR1    MOVB R2,*R8
       DEC  R4
       JNE  PR1
       MOVB R3,*R8
       MOV  R7,R0
       AI   R0,ATTRT
       BL   @VWA
       LI   R4,10
       LI   R5,QPANEL
PR2    MOVB R5,*R8
       DEC  R4
       JNE  PR2
       MOV  *R10+,R11
       RT

* CLRPANEL: frame + empty interior of the side panel (cols 22-31, rows 1-17)
CLRPANEL DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       LI   R0,1*32+22
       LI   R1,T_FR*256
       LI   R2,(T_FR+1)*256
       LI   R3,(T_FR+2)*256
       BL   @PANROW
       LI   R13,2
CP1    MOV  R13,R0
       SLA  R0,5
       AI   R0,22
       LI   R1,(T_FR+3)*256
       LI   R2,>2000
       LI   R3,(T_FR+4)*256
       BL   @PANROW
       INC  R13
       CI   R13,17
       JNE  CP1
       LI   R0,17*32+22
       LI   R1,(T_FR+5)*256
       LI   R2,(T_FR+6)*256
       LI   R3,(T_FR+7)*256
       BL   @PANROW
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT

DRAWPANEL DECT R10
       MOV  R11,*R10
       BL   @CLRPANEL
       LI   R0,5*32+23
       LI   R1,S_ROUND
       LI   R2,QPANEL
       BL   @PUTS
       LI   R0,8*32+23
       LI   R1,S_ROLLS
       LI   R2,QPANEL
       BL   @PUTS
       LI   R0,13*32+23
       LI   R1,S_H1
       LI   R2,QPANEL
       BL   @PUTS
       LI   R0,14*32+23
       LI   R1,S_H2
       LI   R2,QPANEL
       BL   @PUTS
       LI   R0,15*32+23
       LI   R1,S_H3
       LI   R2,QPANEL
       BL   @PUTS
       MOV  *R10+,R11
       RT

* PANELDYN: player name, round number, roll pips
PANELDYN DECT R10
       MOV  R11,*R10
       LI   R1,S_PL1
       LI   R2,QP1A
       MOV  @CURP,R0
       JEQ  PD0
       LI   R1,S_PL2
       LI   R3,S_PL2C
       BL   @CSEL
       LI   R2,QP2A
PD0
       LI   R0,3*32+23
       BL   @PUTS
       LI   R0,6*32+23
       MOV  @ROUND,R1
       LI   R2,QPANEL
       LI   R3,48
       BL   @PUTNUM
       LI   R0,6*32+27
       LI   R1,S_OF13
       LI   R2,QPANEL
       BL   @PUTS
       LI   R0,9*32+23
       BL   @VWA
       CLR  R5
       MOV  @ROLLS,R6
PD1    LI   R1,T_PIPOFF*256
       C    R5,R6
       JHE  PD2
       LI   R1,T_PIPON*256
PD2    MOVB R1,*R8
       LI   R1,>2000
       MOVB R1,*R8
       INC  R5
       CI   R5,3
       JNE  PD1
       LI   R0,ATTRT+9*32+23
       LI   R1,QPANEL
       LI   R2,6
       BL   @VFILL
       MOV  *R10+,R11
       RT

* DRAWTRAY: felt tray under the scoreboard where the dice live
DRAWTRAY DECT R10
       MOV  R11,*R10
       LI   R0,19*32
       LI   R1,>2000
       LI   R2,5*32
       BL   @VFILL
       LI   R0,18*32
       LI   R1,T_HLINE*256
       LI   R2,32
       BL   @VFILL
       LI   R0,ATTRT+18*32
       LI   R1,QTRAY
       LI   R2,6*32
       BL   @VFILL
       MOV  *R10+,R11
       RT

* SETMSG: R1 = 8 char message string for the panel message line
SETMSG DECT R10
       MOV  R11,*R10
       LI   R2,QALERT
       CI   R1,S_MBLK
       JNE  SM1
       LI   R2,QPANEL
SM1    LI   R0,16*32+23
       BL   @PUTS
       MOV  *R10+,R11
       RT

* DRAWBTN: redraw the ROLL button (highlighted when the cursor is on it)
DRAWBTN DECT R10
       MOV  R11,*R10
       CLR  R1
       CLR  R2
       MOV  @CURS,R0
       JNE  DBT1
       INC  R2
DBT1   BL   @DRAWCURS
       MOV  *R10+,R11
       RT

* DRAWLABELS: key numbers / HOLD tags under the dice
DRAWLABELS DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       CLR  R13
DL1    MOV  @ROLLS,R0
       JEQ  DLB
       CI   R0,3
       JHE  DLB
       MOV  @PSTATE,R0
       JNE  DLB
       MOV  R13,R1
       SLA  R1,1
       MOV  @BITTAB(R1),R2
       MOV  @HOLDM,R3
       COC  R2,R3
       JNE  DLK
       LI   R1,S_HOLD
       LI   R2,QHELD
       JMP  DLF
DLK    MOV  R13,R1
       SLA  R1,1
       MOV  @KEYSTR(R1),R1
       LI   R2,QTRAY
       JMP  DLF
DLB    LI   R1,S_BLK4
       LI   R2,QTRAY
       JMP  DLP
DLF    MOV  @CURS,R0
       AI   R0,-14
       C    R0,R13
       JNE  DLP
       LI   R2,QCURS
DLP    MOV  R13,R0
       SLA  R0,2
       A    R13,R0
       AI   R0,23*32+4
       BL   @PUTS
       INC  R13
       CI   R13,5
       JNE  DL1
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT

* ---------------------------------------------------------------- cursor
* SETCURS: R1 = new cursor index
SETCURS DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R1,*R10
       MOV  @CURS,R2
       DECT R10
       MOV  R2,*R10
       MOV  R1,@CURS
       MOV  *R10+,R1
       CLR  R2
       BL   @DRAWCURS
       MOV  *R10+,R1
       LI   R2,1
       BL   @DRAWCURS
       MOV  *R10+,R11
       RT

* MOVECURS: R1 = +1 / -1.  Order: ROLL, boxes 1-13, dice (cursor 14-18).
*   Skips scored boxes, ROLL when no rolls left, dice when they can't be held.
MOVECURS DECT R10
       MOV  R11,*R10
       MOV  R1,R6
       MOV  @CURS,R7
       CI   R7,14
       JL   MC1
       LI   R7,-1             leaving the dice downward -> ROLL
       MOV  R6,R6
       JGT  MC1
       LI   R7,14             leaving the dice upward -> last box
MC1    A    R6,R7
       CI   R7,14
       JL   MC1A
       CLR  R7
       JMP  MC1D
MC1A   MOV  R7,R7
       JLT  MC1B
       JMP  MC2
MC1B   LI   R7,13
MC1D   MOV  @ROLLS,R0
       JEQ  MC2
       CI   R0,3
       JHE  MC2
       LI   R7,14
       JMP  MC5
MC2    MOV  R7,R7
       JNE  MC3
       MOV  @ROLLS,R0
       CI   R0,3
       JHE  MC1
       JMP  MC5
MC3    MOV  @CURP,R1
       BL   @SCADR
       A    R7,R0
       DEC  R0
       CLR  R1
       MOVB *R0,R1
       CI   R1,>FF00
       JNE  MC1
MC5    MOV  R7,R1
       BL   @SETCURS
       MOV  *R10+,R11
       RT

* ---------------------------------------------------------------- rolling
* TOGHOLD: R1 = die 0..4
TOGHOLD DECT R10
       MOV  R11,*R10
       MOV  @ROLLS,R2
       JEQ  THE
       CI   R2,3
       JHE  THE
       SLA  R1,1
       MOV  @BITTAB(R1),R2
       MOV  @HOLDM,R3
       XOR  R2,R3
       MOV  R3,@HOLDM
       COC  R2,R3
       JEQ  TH1
       LI   R4,DIEY
       MOV  R4,@DYV(R1)
       LI   R1,SND_UNHOLD
       JMP  TH2
TH1    LI   R4,DIEYH
       MOV  R4,@DYV(R1)
       LI   R1,SND_HOLD
TH2    BL   @SNDPLAY
       BL   @DRAWDICE
       BL   @DRAWLABELS
       JMP  THX
THE    BL   @SNDERR
THX    MOV  *R10+,R11
       RT

* STARTROLL: roll all dice that are not held, start the tumble animation
STARTROLL DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       INC  @ROLLS
       CLR  R13
SR1    MOV  @BITTAB(R13),R2
       MOV  @HOLDM,R3
       COC  R2,R3
       JEQ  SR3
       BL   @RAND6
       MOV  R0,@DICE(R13)
       MOV  R13,R0
       SLA  R0,2
       AI   R0,28
       MOV  R0,@TIMER(R13)
       JMP  SR4
SR3    CLR  @TIMER(R13)
SR4    INCT R13
       CI   R13,10
       JNE  SR1
* challenge mode: both players share the first roll of each round
       MOV  @ROLLS,R0
       CI   R0,1
       JNE  SR7
       MOV  @MODE,R0
       JEQ  SR7
       MOV  @CURP,R0
       JNE  SR5
       CLR  R0                P1: remember the roll (3 bits per die)
       LI   R3,DICE
       LI   R4,5
SR4A   SLA  R0,3
       A    *R3+,R0
       DEC  R4
       JNE  SR4A
       MOV  R0,@FIRST
       JMP  SR7
SR5    MOV  @FIRST,R0         P2: use P1's first roll
       LI   R3,DICE+10
       LI   R4,5
SR6    MOV  R0,R1
       ANDI R1,7
       DECT R3
       MOV  R1,*R3
       SRL  R0,3
       DEC  R4
       JNE  SR6
* resting positions / faces
SR7    CLR  R13
SR8    MOV  @DICE(R13),R0
       MOV  R0,@FACE(R13)
       MOV  @XBASE(R13),@DXV(R13)
       LI   R0,DIEY
       MOV  @BITTAB(R13),R2
       MOV  @HOLDM,R3
       COC  R2,R3
       JNE  SR9
       LI   R0,DIEYH
SR9    MOV  R0,@DYV(R13)
       INCT R13
       CI   R13,10
       JNE  SR8
       LI   R0,1
       MOV  R0,@SHOWD
       MOV  R0,@PSTATE
       BL   @DRAWLABELS
       BL   @PANELDYN
       LI   R1,S_MBLK
       BL   @SETMSG
       LI   R1,SND_RATTLE
       BL   @SNDPLAY
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT

* ANIM: one frame of the dice tumble (called while PSTATE=1)
ANIM   DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       DECT R10
       MOV  R14,*R10
       DECT R10
       MOV  R15,*R10
       BL   @RAND
       CLR  R14
       CLR  R15
       CLR  R13
AN1    MOV  @TIMER(R13),R4
       JEQ  AN9
       DEC  R4
       MOV  R4,@TIMER(R13)
       JEQ  AN5
       INC  R15
       MOV  R4,R0
       ANDI R0,1
       JNE  AN2
       BL   @RAND6
       MOV  R0,@FACE(R13)
       MOV  @TIMER(R13),R4
AN2    MOV  R4,R2
       ANDI R2,7
       MOVB @ARC(R2),R1
       SRL  R1,8
       CI   R4,8
       JHE  AN3
       SRL  R1,2
       JMP  AN4
AN3    CI   R4,16
       JHE  AN4
       SRL  R1,1
AN4    LI   R2,DIEY
       S    R1,R2
       MOV  R2,@DYV(R13)
       MOV  @RNG,R0
       ANDI R0,3
       DEC  R0
       A    @XBASE(R13),R0
       MOV  R0,@DXV(R13)
       JMP  AN9
AN5    MOV  @DICE(R13),R0
       MOV  R0,@FACE(R13)
       LI   R0,DIEY
       MOV  R0,@DYV(R13)
       MOV  @XBASE(R13),@DXV(R13)
       SETO R14
AN9    INCT R13
       CI   R13,10
       JNE  AN1
       BL   @DRAWDICE
       MOV  R14,R14
       JEQ  AN10
       LI   R1,SND_CLACK
       BL   @SNDPLAY
       JMP  AN11
AN10   MOV  @SNDP,R0
       JNE  AN11
       MOV  R15,R15
       JEQ  AN11
       LI   R1,SND_RATTLE
       BL   @SNDPLAY
AN11   MOV  R15,R15
       JNE  ANX
       CLR  @PSTATE
       BL   @ROLLDONE
ANX    MOV  *R10+,R15
       MOV  *R10+,R14
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT

* ROLLDONE: all dice have landed
ROLLDONE DECT R10
       MOV  R11,*R10
       BL   @CALCCNT
       MOV  @MAXC,R0
       CI   R0,5
       JNE  RD1
       LI   R1,SND_YAHTZEE
       BL   @SNDPLAY
       LI   R1,S_MYZ
       BL   @SETMSG
RD1    BL   @DRAWLABELS
       BL   @PANELDYN
       MOV  @ROLLS,R0
       CI   R0,3
       JL   RD2
       MOV  @CURS,R0
       JNE  RD2
       LI   R1,1
       BL   @MOVECURS
       MOV  @MAXC,R0
       CI   R0,5
       JEQ  RD2
       LI   R1,S_MPICK
       BL   @SETMSG
RD2    MOV  @CURP,R1
       BL   @DRAWCOL
       BL   @DRAWBTN
       MOV  *R10+,R11
       RT

* ---------------------------------------------------------------- turns
* COMMIT: R1 = category 0..12 -> score the current dice there
COMMIT DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       MOV  R1,R13
       CLR  @BFLG
       MOV  @CURP,R1
       BL   @SCADR
       A    R13,R0
       MOV  R0,@TMPW
       MOV  @MAXC,R1
       CI   R1,5
       JNE  CM2
       MOV  @CURP,R1
       BL   @SCADR
       MOV  R0,R2
       CLR  R1
       MOVB @11(R2),R1
       CI   R1,>3200
       JNE  CM2
       MOV  @CURP,R1
       SLA  R1,1
       INC  @YB(R1)
       SETO @BFLG
CM2    MOV  R13,R0
       BL   @SCOREOF
       MOV  @TMPW,R2
       MOV  R0,R3
       SWPB R3
       MOVB R3,*R2
       LI   R1,SND_SCORE
       MOV  R0,R0
       JNE  CM3
       LI   R1,SND_ZERO
CM3    MOV  @BFLG,R2
       JEQ  CM4
       LI   R1,SND_BONUS
CM4    BL   @SNDPLAY
       CLR  @ROLLS
       MOV  @CURP,R1
       BL   @DRAWCOL
       BL   @DRAWLABELS
       LI   R1,S_MBLK
       BL   @SETMSG
       LI   R1,50
       BL   @WAITF
       BL   @ENDTURN
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT

ENDTURN DECT R10
       MOV  R11,*R10
       MOV  @NPLAY,R0
       CI   R0,1
       JEQ  ET1
       MOV  @CURP,R0
       JNE  ET2
       LI   R0,1
       MOV  R0,@CURP
       JMP  ET3
ET2    CLR  @CURP
ET1    INC  @ROUND
ET3    MOV  @ROUND,R0
       CI   R0,14
       JL   ET4
       SETO @DONE
       JMP  ETX
ET4    BL   @BEGINTURN
ETX    MOV  *R10+,R11
       RT

BEGINTURN DECT R10
       MOV  R11,*R10
       CLR  @ROLLS
       CLR  @HOLDM
       CLR  @SHOWD
       CLR  @PSTATE
       BL   @DRAWDICE
       CLR  R1
       BL   @SETCURS
       BL   @DRAWLABELS
       BL   @PANELDYN
       BL   @DRAWBTN
       MOV  @CURP,R1
       BL   @DRAWCOL
       LI   R1,S_MROLL
       BL   @SETMSG
       MOV  *R10+,R11
       RT

NEWGAME DECT R10
       MOV  R11,*R10
       LI   R0,SCORES
       LI   R1,>FFFF
       LI   R2,13
NG1    MOV  R1,*R0+
       DEC  R2
       JNE  NG1
       CLR  @YB
       CLR  @YB+2
       CLR  @CURP
       CLR  @DONE
       CLR  @CURS
       CLR  @ROLLS
       CLR  @HOLDM
       CLR  @SHOWD
       CLR  @PSTATE
       LI   R0,1
       MOV  R0,@ROUND
       LI   R1,>2000
       BL   @CLRSCR
       BL   @DRAWBOARD
       BL   @DRAWPANEL
       BL   @DRAWTRAY
       LI   R1,SND_START
       BL   @SNDPLAY
       CLR  R1
       BL   @DRAWCOL
       MOV  @NPLAY,R0
       CI   R0,1
       JEQ  NG2
       LI   R1,1
       BL   @DRAWCOL
NG2    BL   @BEGINTURN
       MOV  *R10+,R11
       RT

* BLINK: pulse the colour of the cursor row's preview numbers
BLINK  DECT R10
       MOV  R11,*R10
       MOV  @FRM,R0
       ANDI R0,15
       JNE  BLX
       LI   R2,>0D31
       MOV  @FRM,R0
       ANDI R0,16
       JEQ  BL1
       LI   R2,>0321
BL1    LI   R4,19
       MOV  @CURP,R0
       JEQ  BL2
       LI   R4,27
BL2    MOV  R2,R5
       MOV  R4,R1
       BL   @SETPAL
       MOV  R4,R1
       AI   R1,4
       MOV  R5,R2
       BL   @SETPAL
BLX    MOV  *R10+,R11
       RT

* ACTION: fire / enter pressed while idle
ACTION DECT R10
       MOV  R11,*R10
       MOV  @CURS,R1
       CI   R1,14
       JL   AC1
       AI   R1,-14
       BL   @TOGHOLD
       JMP  ACX
AC1    MOV  R1,R1
       JNE  AC2
       MOV  @ROLLS,R0
       CI   R0,3
       JHE  ACERR
       BL   @STARTROLL
       JMP  ACX
AC2    MOV  @ROLLS,R0
       JEQ  ACE2
       DEC  R1
       BL   @COMMIT
       JMP  ACX
ACE2   LI   R1,S_MFIRST
       BL   @SETMSG
ACERR  BL   @SNDERR
ACX    MOV  *R10+,R11
       RT

* IDLE: keys while waiting for the player
IDLE   DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       DECT R10
       MOV  R14,*R10
       CLR  R13
       LI   R14,K_1
ID1    MOV  @KNEW,R5
       COC  R14,R5
       JNE  ID2
       MOV  R13,R1
       BL   @TOGHOLD
ID2    SLA  R14,1
       INC  R13
       CI   R13,5
       JNE  ID1
       MOV  @KNEW,R5
       ANDI R5,K_UP
       JEQ  ID3
       LI   R1,-1
       BL   @MOVECURS
       BL   @SNDBLIP
ID3    MOV  @KNEW,R5
       ANDI R5,K_DOWN
       JEQ  ID4
       LI   R1,1
       BL   @MOVECURS
       BL   @SNDBLIP
ID4    MOV  @CURS,R1
       CI   R1,14
       JL   ID6
       MOV  @KNEW,R5
       ANDI R5,K_LEFT+K_RIGHT
       JEQ  ID6
       ANDI R5,K_LEFT
       JEQ  ID5R
       DEC  R1
       CI   R1,14
       JHE  ID5B
       LI   R1,18
       JMP  ID5B
ID5R   INC  R1
       CI   R1,19
       JL   ID5B
       LI   R1,14
ID5B   BL   @SETCURS
       BL   @SNDBLIP
ID6    MOV  @KNEW,R5
       ANDI R5,K_FIRE
       JEQ  IDX
       BL   @ACTION
IDX    MOV  *R10+,R14
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT

* PLAYGAME: one complete game
PLAYGAME DECT R10
       MOV  R11,*R10
       BL   @NEWGAME
       LI   R0,2
       MOV  R0,@SCRN
PG1    BL   @VSYNC
       BL   @SCAN
       BL   @SNDTICK
       BL   @BLINK
       MOV  @PSTATE,R0
       JNE  PG2
       MOV  @NPLAY,R0
       CI   R0,3
       JNE  PG2A
       MOV  @CURP,R0
       JEQ  PG2A
       BL   @CPUTURN
       JMP  PG3
PG2A   BL   @IDLE
       JMP  PG3
PG2    BL   @ANIM
PG3    MOV  @DONE,R0
       JEQ  PG1
       MOV  *R10+,R11
       RT

* ---------------------------------------------------------------- computer player
* CSEL: R1 = normal string, R3 = vs-computer string -> R1 (clobbers R4)
CSEL   MOV  @NPLAY,R4
       CI   R4,3
       JNE  CSX
       MOV  R3,R1
CSX    RT

* CPUTURN: the computer plays one whole turn (player 2 in 1-player-vs-computer mode)
CPUTURN DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       DECT R10
       MOV  R14,*R10
       DECT R10
       MOV  R15,*R10
       LI   R1,30
       BL   @WAITF
CPT1   BL   @STARTROLL
CPT2   BL   @VSYNC
       BL   @SCAN
       BL   @SNDTICK
       BL   @BLINK
       BL   @ANIM
       MOV  @PSTATE,R0
       JNE  CPT2
       LI   R1,35
       BL   @WAITF
       BL   @FARCALL2         bank 2: R0 = best box for these dice, R1 = hold mask (31 = stop)
       DATA CPAI
       MOV  R0,R13
       MOV  R1,R14
       BL   @CALCCNT          (the computer's thinking used the analysis words as scratch)
       MOV  R14,R1
       CI   R1,31
       JEQ  CPT5
       BL   @CPHOLD
       LI   R1,35
       BL   @WAITF
       JMP  CPT1
CPT5   MOV  R13,R1
       INC  R1
       BL   @SETCURS
       LI   R1,40
       BL   @WAITF
       MOV  R13,R1
       BL   @COMMIT
       MOV  *R10+,R15
       MOV  *R10+,R14
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT

* CPHOLD: R1 = hold mask (bit n = die n): hold those dice, raise them, redraw
CPHOLD DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       MOV  R1,@HOLDM
       CLR  R13
CPH1   LI   R4,DIEY
       MOV  @BITTAB(R13),R2
       COC  R2,R1
       JNE  CPH3
       LI   R4,DIEYH
CPH3   MOV  R4,@DYV(R13)
       INCT R13
       CI   R13,10
       JNE  CPH1
       LI   R1,SND_HOLD
       BL   @SNDPLAY
       BL   @DRAWDICE
       BL   @DRAWLABELS
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT
