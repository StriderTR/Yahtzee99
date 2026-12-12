*********************************************************************
* score.inc  -  dice evaluation, scoreboard drawing
*********************************************************************
* SCADR: R1 = player -> R0 = address of that player's 13 score bytes
SCADR  LI   R0,SCORES
       MOV  R1,R1
       JEQ  SCA1
       AI   R0,13
SCA1   RT

* CALCCNT: analyse DICE -> CNT[1..6], SUMD, MASK, MAXC, H2, H3, JOKER
CALCCNT DECT R10
       MOV  R11,*R10
       LI   R1,CNT
       LI   R2,7
CC0    CLR  *R1+
       DEC  R2
       JNE  CC0
       CLR  @SUMD
       CLR  @MASK
       CLR  @H2
       CLR  @H3
       CLR  @MAXC
       CLR  @JOKER
       LI   R3,DICE
       LI   R4,5
CC1    MOV  *R3+,R5
       A    R5,@SUMD
       SLA  R5,1
       INC  @CNT(R5)
       MOV  @BITTAB-2(R5),R6
       SOC  R6,@MASK
       DEC  R4
       JNE  CC1
       LI   R3,CNT+2
       LI   R4,6
CC3    MOV  *R3+,R5
       C    R5,@MAXC
       JLE  CC4
       MOV  R5,@MAXC
CC4    CI   R5,2
       JNE  CC5
       SETO @H2
CC5    CI   R5,3
       JNE  CC6
       SETO @H3
CC6    DEC  R4
       JNE  CC3
       MOV  @MAXC,R5
       CI   R5,5
       JNE  CC9
       MOV  @CURP,R1
       BL   @SCADR
       MOV  R0,R2
       CLR  R1
       MOVB @11(R2),R1
       CI   R1,>FF00
       JEQ  CC9
       SETO @JOKER            yahtzee already scored: joker rules apply
CC9    MOV  *R10+,R11
       RT

* SCOREOF: R0 = category 0..12 -> R0 = points for the current dice
*   0-5 ones..sixes  6 3-kind  7 4-kind  8 full house  9 small str
*   10 large str  11 yahtzee  12 chance           (clobbers R0-R3,R12)
SCOREOF CI  R0,6
       JHE  SO2
       INC  R0
       MOV  R0,R1
       SLA  R1,1
       MOV  @CNT(R1),R1
       MPY  R0,R1
       MOV  R2,R0
       RT
SO2    CI   R0,12
       JNE  SO3
       MOV  @SUMD,R0
       RT
SO3    CI   R0,6
       JEQ  SO3K
       CI   R0,7
       JEQ  SO4K
       CI   R0,8
       JEQ  SOFH
       CI   R0,9
       JEQ  SOSS
       CI   R0,10
       JEQ  SOLS
       MOV  @MAXC,R1
       CI   R1,5
       JNE  SOZ
       LI   R0,50
       RT
SO3K   MOV  @MAXC,R1
       CI   R1,3
       JL   SOZ
       MOV  @SUMD,R0
       RT
SO4K   MOV  @MAXC,R1
       CI   R1,4
       JL   SOZ
       MOV  @SUMD,R0
       RT
SOFH   MOV  @H2,R1
       JEQ  SOFH2
       MOV  @H3,R1
       JNE  SOFH5
SOFH2  MOV  @JOKER,R1
       JEQ  SOZ
SOFH5  LI   R0,25
       RT
SOSS   MOV  @JOKER,R1
       JNE  SOSS3
       MOV  @MASK,R12
       LI   R2,SSM
       LI   R3,3
SOSS1  MOV  *R2+,R1
       COC  R1,R12
       JEQ  SOSS3
       DEC  R3
       JNE  SOSS1
       JMP  SOZ
SOSS3  LI   R0,30
       RT
SOLS   MOV  @JOKER,R1
       JNE  SOLS4
       MOV  @MASK,R12
       LI   R1,>001F
       COC  R1,R12
       JEQ  SOLS4
       LI   R1,>003E
       COC  R1,R12
       JNE  SOZ
SOLS4  LI   R0,40
       RT
SOZ    CLR  R0
       RT
SSM    DATA >000F,>001E,>003C

* SUMS: R1 = player -> R0 upper sum, R2 upper boxes filled, R3 lower sum
SUMS   LI   R0,SCORES
       MOV  R1,R1
       JEQ  SU0
       AI   R0,13
SU0    CLR  R4
       CLR  R5
       CLR  R6
       CLR  R7
SU1    CLR  R2
       MOVB *R0+,R2
       CI   R2,>FF00
       JEQ  SU5
       SRL  R2,8
       CI   R7,6
       JHE  SU3
       A    R2,R4
       INC  R5
       JMP  SU5
SU3    A    R2,R6
SU5    INC  R7
       CI   R7,13
       JNE  SU1
       MOV  R4,R0
       MOV  R5,R2
       MOV  R6,R3
       RT

* TOTALOF: R1 = player -> R0 grand total
TOTALOF DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R1,*R10
       BL   @SUMS
       MOV  R0,R6
       A    R3,R6
       CI   R0,63
       JL   TO1
       AI   R6,35
TO1    MOV  *R10+,R1
       SLA  R1,1
       MOV  @YB(R1),R4
       LI   R5,100
       MPY  R5,R4
       A    R5,R6
       MOV  R6,R0
       MOV  *R10+,R11
       RT

* PUTCELL: R4=player R5=screen row R1=value(>=>8000 blank) R3=digit base
PUTCELL DECT R10
       MOV  R11,*R10
       MOV  R5,R0
       SLA  R0,5
       AI   R0,13
       MOV  R4,R2
       JEQ  PC1
       AI   R0,4
PC1    SLA  R2,1
       MOV  R5,R6
       ANDI R6,1
       A    R6,R2
       AI   R2,4
       SWPB R2
       BL   @PUTNUM
       MOV  *R10+,R11
       RT

* DRAWCELL: R4=player R5=category -> draws that score cell
DRAWCELL DECT R10
       MOV  R11,*R10
       MOV  R5,R6
       CI   R5,6
       JL   DCE1
       INC  R6
DCE1   AI   R6,2
       MOV  R4,R1
       BL   @SCADR
       A    R5,R0
       CLR  R1
       MOVB *R0,R1
       CI   R1,>FF00
       JEQ  DCE2
       SRL  R1,8
       LI   R3,48
       JMP  DCE9
DCE2   MOV  @CURP,R0
       C    R4,R0
       JNE  DCEB
       MOV  @ROLLS,R0
       JEQ  DCEB
       MOV  R5,R0
       BL   @SCOREOF
       MOV  R0,R1
       LI   R3,160
       MOV  R5,R0
       INC  R0
       C    R0,@CURS
       JNE  DCE9
       LI   R3,170
       JMP  DCE9
DCEB   LI   R1,-1
       LI   R3,48
DCE9   MOV  R6,R5
       BL   @PUTCELL
       MOV  *R10+,R11
       RT

* DRAWEXTRA: R4=player -> upper bonus, yahtzee bonus and total rows
DRAWEXTRA DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R4,*R10
       MOV  R4,R1
       BL   @SUMS
       MOV  *R10,R4
       LI   R5,8
       CI   R0,63
       JL   DX1
       LI   R1,35
       LI   R3,48
       JMP  DX3
DX1    CI   R2,6
       JNE  DX2
       CLR  R1
       LI   R3,48
       JMP  DX3
DX2    MOV  R2,R2
       JEQ  DX2B
       MOV  R0,R1
       LI   R3,160
       JMP  DX3
DX2B   LI   R1,-1
       LI   R3,48
DX3    BL   @PUTCELL
       MOV  *R10,R4
       MOV  R4,R1
       SLA  R1,1
       MOV  @YB(R1),R1
       JEQ  DX4
       LI   R2,100
       MPY  R2,R1
       MOV  R2,R1
       JMP  DX5
DX4    LI   R1,-1
DX5    LI   R3,48
       LI   R5,16
       BL   @PUTCELL
       MOV  *R10,R4
       MOV  R4,R1
       BL   @TOTALOF
       MOV  R0,R1
       MOV  *R10,R4
       LI   R5,17
       LI   R3,48
       BL   @PUTCELL
       INCT R10
       MOV  *R10+,R11
       RT

* DRAWCOL: R1 = player -> whole column
DRAWCOL DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       DECT R10
       MOV  R14,*R10
       MOV  R1,R14
       CLR  R13
DCL1   MOV  R14,R4
       MOV  R13,R5
       BL   @DRAWCELL
       INC  R13
       CI   R13,13
       JNE  DCL1
       MOV  R14,R4
       BL   @DRAWEXTRA
       MOV  *R10+,R14
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT

* DRAWCURS: R1 = cursor index (0 = ROLL button, 1..13 = category)  R2 = on flag
DRAWCURS DECT R10
       MOV  R11,*R10
       CI   R1,14
       JL   DCU00
       BL   @DRAWLABELS       die focus is shown by its label
       JMP  DCUX
DCU00  MOV  R1,R1
       JNE  DCU2
       MOV  R2,R2
       JEQ  DCU0
       LI   R1,S_BTNON
       LI   R2,QCURS
       JMP  DCU1
DCU0   LI   R1,S_BTNOFF
       LI   R2,QPANEL
DCU1   MOV  @ROLLS,R3
       CI   R3,3
       JL   DCU1A
       LI   R1,S_BTNDIS
       LI   R2,QPANEL
DCU1A  LI   R0,11*32+23
       BL   @PUTS
       JMP  DCUX
DCU2   MOV  R1,R5
       DEC  R5
       MOV  R5,R6
       CI   R5,6
       JL   DCU3
       INC  R6
DCU3   AI   R6,2
       MOV  R6,R7
       SLA  R7,5
       MOV  R6,R3
       ANDI R3,1
       SWPB R3
       AI   R3,QPAPA
       MOV  R2,R2
       JEQ  DCU4
       LI   R3,QCURS
DCU4   MOV  R7,R0
       AI   R0,ATTRT
       MOV  R3,R1
       LI   R2,13
       BL   @VFILL
       MOV  R7,R0
       LI   R1,>2000
       CI   R3,QCURS
       JNE  DCU5
       LI   R1,T_ARROW*256
DCU5   LI   R2,1
       BL   @VFILL
       MOV  @CURP,R4
       BL   @DRAWCELL
DCUX   MOV  *R10+,R11
       RT

* DRAWBOARD: static scoreboard (labels, stripes, column headers)
DRAWBOARD DECT R10
       MOV  R11,*R10
       LI   R0,1
       LI   R1,S_TITLE
       LI   R2,QGOLD
       BL   @PUTS
       LI   R0,33
       LI   R1,S_CATEG
       LI   R2,QGOLD
       BL   @PUTS
       LI   R0,32+13
       LI   R1,S_HP1
       LI   R3,S_HP1C
       BL   @CSEL
       LI   R2,QP1A
       BL   @PUTS
       MOV  @NPLAY,R0
       CI   R0,1
       JEQ  DBL
       LI   R0,32+17
       LI   R1,S_HP2
       LI   R3,S_HP2C
       BL   @CSEL
       LI   R2,QP2A
       BL   @PUTS
DBL    CLR  R6
DB1    MOV  R6,R0
       AI   R0,2
       SLA  R0,5
       MOV  R0,R7
       MOV  R6,R3
       ANDI R3,1
       SWPB R3
       MOV  R3,R4
       AI   R4,QPAPA
       MOV  R7,R0
       LI   R1,>2000
       LI   R2,21
       BL   @VFILL
       MOV  R7,R0
       AI   R0,ATTRT
       MOV  R4,R1
       LI   R2,13
       BL   @VFILL
       MOV  R7,R0
       AI   R0,ATTRT+13
       MOV  R3,R1
       AI   R1,QP1A
       LI   R2,4
       BL   @VFILL
       MOV  R7,R0
       AI   R0,ATTRT+17
       MOV  R3,R1
       AI   R1,QP2A
       MOV  @NPLAY,R2
       CI   R2,1
       JNE  DB2
       CLR  R1
DB2    LI   R2,4
       BL   @VFILL
       MOV  R7,R0
       INC  R0
       MOV  R6,R1
       SLA  R1,1
       MOV  @ROWTAB(R1),R1
       MOV  R4,R2
       BL   @PUTS
       INC  R6
       CI   R6,16
       JNE  DB1
       MOV  *R10+,R11
       RT
