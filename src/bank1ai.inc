* ---------------------------------------------------------------- computer player (bank 1)
* CPAI: decide (clobbers R0-R7, R12-R15).  Out: R0 = best box for the dice now showing, R1 = hold mask
*   (bit n = hold die n; 31 = keep everything and score).
* For every way of holding dice it re-rolls the rest 10 times (the same 10 random re-rolls
* for every choice), scores each result with the best OPEN box (points minus a par value),
* and takes the choice with the best average.  Filled boxes are never counted.
VBUF   EQU  >83E0
VSMP   EQU  VBUF               10 sample words: 5 dice x 3 bits
VWD    EQU  VBUF+20            5-word work dice
CNT    EQU  >8370
MASK   EQU  >836A              (scratch: FH / SS / LS scores for EVAL)
CPAI   DECT R10
       MOV  R11,*R10
       AI   R10,-6             0 = acc, 2 = sample pointer, 4 = box for the dice as they are
       LI   R1,DICE
       LI   R2,VWD
       LI   R3,5
CA0    MOV  *R1+,*R2+
       DEC  R3
       JNE  CA0
       BL   @EVAL
       MOV  R0,@4(R10)
       LI   R15,31
       MOV  @ROLLS,R2
       CI   R2,3
       JHE  CA9
       MOV  R1,R0              stay value x 10
       SLA  R0,1
       SLA  R1,3
       A    R0,R1
       MOV  R1,R14
* ten random re-rolls, packed 3 bits per die
       LI   R6,VSMP
       LI   R7,10
CG1    CLR  R5
       LI   R4,5
CG2    BL   @NEARCALL
       DATA RAND
       LI   R1,6
       MPY  R1,R0
       SLA  R5,3
       A    R0,R5
       DEC  R4
       JNE  CG2
       MOV  R5,*R6+
       DEC  R7
       JNE  CG1
       CLR  R13                hold mask 0..30
CA1    CLR  @0(R10)
       LI   R0,VSMP
       MOV  R0,@2(R10)
CA2    MOV  @2(R10),R1
       MOV  *R1+,R4
       MOV  R1,@2(R10)
       MOV  R13,R5
       LI   R6,DICE
       LI   R7,VWD
CA3    MOV  R4,R0
       ANDI R0,7
       INC  R0
       SRL  R4,3
       SRL  R5,1
       JNC  CA4
       MOV  *R6,R0
CA4    MOV  R0,*R7+
       INCT R6
       CI   R7,VWD+10
       JNE  CA3
       BL   @EVAL
       A    R1,@0(R10)
       MOV  @2(R10),R0
       CI   R0,VSMP+20
       JNE  CA2
       C    R14,@0(R10)
       JGT  CA5
       JEQ  CA5
       MOV  @0(R10),R14
       MOV  R13,R15
CA5    INC  R13
       CI   R13,31
       JNE  CA1
CA9    BL   @NEARCALL          the game's dice analysis was used as scratch: redo it
       DATA CALCCNT
       MOV  @4(R10),R0
       MOV  R15,R1
       AI   R10,6
       MOV  *R10+,R11
       RT

* EVAL: score the 5 dice in VWD.  Out: R0 = best open box (player 2), R1 = its score - par.
*   Clobbers R0-R7, R12 and the game's CNT / MASK / H2 / H3 scratch words.
EVAL   LI   R1,CNT+2
       CLR  *R1+
       CLR  *R1+
       CLR  *R1+
       CLR  *R1+
       CLR  *R1+
       CLR  *R1+
       LI   R3,VWD
       LI   R4,5
       CLR  R5                 R5 = sum of the dice
EV0    MOV  *R3+,R1
       A    R1,R5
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
       JNE  EEZ
       LI   R0,50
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
