* ---------------------------------------------------------------- computer player (bank 2)
* CPAI: decide (clobbers R0-R7, R12-R15).  Out: R0 = best box for the dice now showing,
*   R1 = hold mask (bit n = hold die n; 31 = keep everything and score).
* For every way of holding dice it re-rolls the other dice 12 times and scores each result
* with the best OPEN box (points minus a par value for that box); the hold with the best
* average wins.  Boxes already filled are never counted.  The 12 re-rolls are the same for
* every hold, and each die shows every face exactly twice, so the comparison is fair.
VBUF   EQU  >83E0
VSMP   EQU  VBUF               12 sample words: 5 dice x 3 bits
CNT    EQU  >8370
MASK   EQU  >836A              (scratch: FH / SS / LS scores for EVAL)
CPAI   DECT R10
       MOV  R11,*R10
       AI   R10,-6             0 = total, 2 = sample pointer, 4 = box for the dice as they are
       LI   R13,31
       CLR  R7
       BL   @EVAL
       MOV  R0,@4(R10)
       LI   R15,31
       MOV  @ROLLS,R2
       CI   R2,3
       JHE  CA9
       MOV  R1,R0              stay value x 12
       SLA  R0,2
       SLA  R1,3
       A    R0,R1
       MOV  R1,R14
* build the samples: for each die, two shuffled sets of the faces 0..5
       LI   R6,VSMP
       LI   R7,12
CG0    CLR  *R6+
       DEC  R7
       JNE  CG0
       LI   R3,1               R3 = 1 << (3 x die)
       LI   R7,5
CG1    LI   R6,VSMP
       LI   R12,2
CG2    CLR  R2
       MOV  R6,R5
       LI   R4,6
CG3    BL   @RAND
       LI   R1,6
       MPY  R1,R0
       MOV  R0,R1
       SLA  R1,1
       MOV  @BITT(R1),R1
       COC  R1,R2
       JEQ  CG3
       SOC  R1,R2
       MPY  R3,R0
       A    R1,*R5+
       DEC  R4
       JNE  CG3
       AI   R6,12
       DEC  R12
       JNE  CG2
       SLA  R3,3
       DEC  R7
       JNE  CG1
       CLR  R13                hold mask 0..30
CA1    LI   R4,2               skip holds that keep equal dice in a different order
       LI   R6,DICE+2
CD1    COC  R4,R13
       JNE  CD4
       LI   R5,1
       LI   R7,DICE
CD2    C    R5,R4
       JEQ  CD4
       C    *R7+,*R6
       JNE  CD3
       COC  R5,R13
       JNE  CA5
CD3    SLA  R5,1
       JMP  CD2
CD4    SLA  R4,1
       INCT R6
       CI   R4,32
       JNE  CD1
       CLR  @0(R10)
       LI   R0,VSMP
       MOV  R0,@2(R10)
CA2    MOV  @2(R10),R1
       MOV  *R1+,R7
       MOV  R1,@2(R10)
       BL   @EVAL
       A    R1,@0(R10)
       MOV  @2(R10),R0
       CI   R0,VSMP+24
       JNE  CA2
       C    R14,@0(R10)
       JGT  CA5
       JEQ  CA5
       MOV  @0(R10),R14
       MOV  R13,R15
CA5    INC  R13
       CI   R13,31
       JNE  CA1
CA9    CI   R15,31
       JNE  CA9A
       MOV  @ROLLS,R0          scoring now: pick the box with no partial credit for Yahtzee
       MOV  R0,@0(R10)
       LI   R0,3
       MOV  R0,@ROLLS
       LI   R13,31
       CLR  R7
       BL   @EVAL
       MOV  R0,@4(R10)
       MOV  @0(R10),R0
       MOV  R0,@ROLLS
CA9A   MOV  @4(R10),R0
       MOV  R15,R1
       AI   R10,6
       MOV  *R10+,R11
       RT

* EVAL: score one set of five dice.  In: R13 = hold mask (held dice keep their value in DICE),
*   R7 = sample word (the other dice, 3 bits each).  Out: R0 = best open box (player 2),
*   R1 = its score - par.  Clobbers R0-R7, R12 and the game's CNT / MASK scratch words.
EVAL   LI   R1,CNT+2
       CLR  *R1+
       CLR  *R1+
       CLR  *R1+
       CLR  *R1+
       CLR  *R1+
       CLR  *R1+
       LI   R6,DICE
       LI   R4,5
       CLR  R5                 R5 = sum of the dice
       MOV  R13,R3
EV0    MOV  R7,R0
       ANDI R0,7
       INC  R0
       SRL  R7,3
       SRL  R3,1
       JNC  EV0A
       MOV  *R6,R0
EV0A   INCT R6
       A    R0,R5
       MOV  R0,R1
       SLA  R1,1
       INC  @CNT(R1)
       DEC  R4
       JNE  EV0
       LI   R3,CNT+2
       LI   R4,6
       CLR  R2                 R2 = biggest group
       CLR  R6                 R6 = faces present (bit n = face n+1)
       CLR  R7                 R7 = number of different faces
       LI   R12,1
EV1    MOV  *R3+,R1
       JEQ  EV2
       SOC  R12,R6
       INC  R7
       C    R1,R2
       JLE  EV2
       MOV  R1,R2
EV2    SLA  R12,1
       DEC  R4
       JNE  EV1
       CLR  @MASK              full house
       CI   R2,3
       JNE  EV3
       CI   R7,2
       JNE  EV3
       LI   R1,25
       MOV  R1,@MASK
EV3    CLR  @MASK+2            small straight
       LI   R1,15
       COC  R1,R6
       JEQ  EV4
       LI   R1,30
       COC  R1,R6
       JEQ  EV4
       LI   R1,60
       COC  R1,R6
       JNE  EV5
EV4    LI   R1,30
       MOV  R1,@MASK+2
EV5    CLR  @MASK+4            large straight
       LI   R1,31
       COC  R1,R6
       JEQ  EV6
       LI   R1,62
       COC  R1,R6
       JNE  EV7
EV6    LI   R1,40
       MOV  R1,@MASK+4
EV7    LI   R3,SCORES+13
       CLR  R4                 R4 = box
       LI   R12,-999           R12 = best value, R7 = its box
EE1    CLR  R1
       MOVB *R3+,R1
       CI   R1,>FF00
       JNE  EE9
       CI   R4,6
       JHE  EE2
       MOV  R4,R1
       SLA  R1,1
       MOV  @CNT+2(R1),R0
       MOV  R4,R1
       INC  R1
       MPY  R1,R0
       MOV  R1,R0
       JMP  EE8
EE2    CI   R4,8
       JL   EE3
       CI   R4,11
       JHE  EE5
       MOV  R4,R1
       SLA  R1,1
       MOV  @MASK-16(R1),R0
       JMP  EE8
EE3    MOV  R4,R1
       AI   R1,-3
       C    R2,R1
       JL   EEZ
       MOV  R5,R0
       JMP  EE8
EE5    MOV  R5,R0
       CI   R4,12
       JEQ  EE8
       CI   R2,5
       JNE  EEY
       LI   R0,50
       JMP  EE8
EEY    MOV  @ROLLS,R0          rolls left: count the biggest group as partial credit for Yahtzee
       CI   R0,3
       JHE  EEZ
       MOV  R2,R0
       MPY  R2,R0
       SRL  R1,1
       MOV  R1,R0
       JMP  EE8
EEZ    CLR  R0
EE8    CLR  R1
       MOVB @CPAR(R4),R1
       SRL  R1,8
       S    R1,R0
       C    R12,R0
       JGT  EE9
       MOV  R0,R12
       MOV  R4,R7
EE9    INC  R4
       CI   R4,13
       JNE  EE1
       MOV  R7,R0
       MOV  R12,R1
       RT
BITT   DATA 1,2,4,8,16,32
CPAR   BYTE 3,6,9,12,15,18,20,13,17,20,20,12,22
       EVEN
RAND   MOV  @RNG,R0
       MOV  R0,R1
       SLA  R1,7
       XOR  R1,R0
       MOV  R0,R1
       SRL  R1,9
       XOR  R1,R0
       MOV  R0,R1
       SLA  R1,8
       XOR  R1,R0
       MOV  R0,@RNG
       RT
