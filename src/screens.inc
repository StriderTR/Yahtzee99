*********************************************************************
* screens.inc  -  title, menus, game over
*********************************************************************
* TITLEANIM: bounce the five dice, shimmer the logo, blink the prompt
TITLEANIM DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       CLR  R13
TA1    MOV  @FRM,R0
       SRL  R0,1
       A    R13,R0
       A    R13,R0
       ANDI R0,15
       MOV  R0,R2
       MOVB @WAVE(R2),R1
       SRL  R1,8
       MOV  R1,R2
       SLA  R2,1
       A    R2,R1
       LI   R2,130
       S    R1,R2
       MOV  R2,@DYV(R13)
       MOV  @XBASE(R13),@DXV(R13)
       INCT R13
       CI   R13,10
       JNE  TA1
       MOV  @FRM,R0
       ANDI R0,31
       JNE  TA3
       CLR  R13
TA2    BL   @RAND6
       MOV  R0,@FACE(R13)
       INCT R13
       CI   R13,10
       JNE  TA2
TA3    BL   @DRAWDICE
       MOV  @FRM,R0
       ANDI R0,31
       JNE  TA6
       MOV  @FRM,R0
       ANDI R0,32
       JNE  TA4
       LI   R1,S_PRESS
       JMP  TA5
TA4    LI   R1,S_PRESSB
TA5    LI   R0,20*32+6
       LI   R2,QGOLD
       BL   @PUTS
TA6    MOV  @FRM,R0
       ANDI R0,1
       JNE  TA9
       MOV  @FRM,R3
       SRL  R3,1
       ANDI R3,7
       MOV  R3,R4
       SLA  R4,1
       MOV  @SHIM(R4),R2
       LI   R1,57
       BL   @SETPAL
       MOV  @FRM,R3
       SRL  R3,1
       AI   R3,3
       ANDI R3,7
       SLA  R3,1
       MOV  @SHIM2(R3),R2
       LI   R1,58
       BL   @SETPAL
TA9    MOV  *R10+,R13
       MOV  *R10+,R11
       RT

TITLESCR DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       DECT R10
       MOV  R14,*R10
       DECT R10
       MOV  R15,*R10
       LI   R1,T_FELT*256
       BL   @CLRSCR
       CLR  R13
       LI   R14,LOGOMAP
TS1    MOV  R13,R0
       AI   R0,4
       SLA  R0,5
       AI   R0,2
       MOV  R0,R15
       MOV  R14,R1
       LI   R2,28
       BL   @VWRITE
       MOV  R15,R0
       AI   R0,ATTRT
       LI   R1,QLOGO
       LI   R2,28
       BL   @VFILL
       AI   R14,28
       INC  R13
       CI   R13,3
       JNE  TS1
       LI   R0,9*32+2
       LI   R1,S_SUB1
       LI   R2,QGOLD
       BL   @PUTS
       LI   R0,11*32+2
       LI   R1,S_SUB2
       LI   R2,QFELT
       BL   @PUTS
       LI   R0,21*32+2
       LI   R1,S_CR1
       LI   R2,QGOLD
       BL   @PUTS
       LI   R0,22*32+8
       LI   R1,S_CR2
       LI   R2,QGOLD
       BL   @PUTS
       LI   R0,23*32+4
       LI   R1,S_CRED
       LI   R2,QFELT
       BL   @PUTS
       CLR  @SCRN
       CLR  @CURP
       CLR  @HOLDM
       LI   R0,1
       MOV  R0,@SHOWD
       LI   R1,SND_TITLE
       BL   @SNDPLAY
TS2    BL   @VSYNC
       BL   @SCAN
       BL   @SNDTICK
       BL   @TITLEANIM
       MOV  @KNEW,R0
       ANDI R0,K_FIRE
       JEQ  TS2
       CLR  @SHOWD
       BL   @DRAWDICE
       BL   @SNDSEL
       LI   R1,12
       BL   @WAITF
       MOV  *R10+,R15
       MOV  *R10+,R14
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT

* ASKMENU: R1 -> DATA title,item0,item1,help0,help1   returns R0 = 0/1
ASKMENU DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       DECT R10
       MOV  R14,*R10
       MOV  R1,R14
       LI   R1,T_FELT*256
       BL   @CLRSCR
       LI   R0,6*32+4
       MOV  *R14,R1
       LI   R2,QGOLD
       BL   @PUTS
       LI   R0,10*32+11
       MOV  @2(R14),R1
       LI   R2,QFELT
       BL   @PUTS
       LI   R0,13*32+11
       MOV  @4(R14),R1
       LI   R2,QFELT
       BL   @PUTS
       CLR  R13
AM1    LI   R0,10*32+9
       LI   R1,T_ARROW*256
       MOV  R13,R13
       JEQ  AM2
       LI   R1,>2000
AM2    LI   R2,1
       BL   @VFILL
       LI   R0,13*32+9
       LI   R1,>2000
       MOV  R13,R13
       JEQ  AM3
       LI   R1,T_ARROW*256
AM3    LI   R2,1
       BL   @VFILL
       MOV  R13,R3
       SLA  R3,1
       A    R14,R3
       MOV  @6(R3),R1
       LI   R0,17*32
       MOV  R1,R4
       LI   R1,T_FELT*256
       LI   R2,32
       BL   @VFILL
       LI   R0,ATTRT+17*32
       CLR  R1
       LI   R2,32
       BL   @VFILL
       MOV  R4,R1
       LI   R0,17*32+1
       LI   R2,QFELT
       BL   @PUTS
AM4    BL   @VSYNC
       BL   @SCAN
       BL   @SNDTICK
       MOV  @KNEW,R5
       MOV  R5,R0
       ANDI R0,K_UP+K_DOWN
       JEQ  AM5
       LI   R0,1
       XOR  R0,R13
       BL   @SNDBLIP
       JMP  AM1
AM5    MOV  @KNEW,R5
       MOV  R5,R0
       ANDI R0,K_1
       JEQ  AM6
       CLR  R13
       JMP  AM9
AM6    MOV  R5,R0
       ANDI R0,>0040
       JEQ  AM7
       LI   R13,1
       JMP  AM9
AM7    ANDI R5,K_FIRE
       JEQ  AM4
AM9    BL   @SNDSEL
       LI   R1,14
       BL   @WAITF
       MOV  R13,R0
       MOV  *R10+,R14
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT

MENUSCR DECT R10
       MOV  R11,*R10
       LI   R0,1
       MOV  R0,@SCRN
       LI   R1,MENU1
       BL   @ASKMENU
       INC  R0
       MOV  R0,@NPLAY
       CLR  @MODE
       CI   R0,2
       JNE  MS3
       LI   R1,MENU2
       BL   @ASKMENU
       MOV  R0,@MODE
       JMP  MS9
MS3    LI   R1,MENU3
       BL   @ASKMENU
       MOV  R0,R0
       JEQ  MS9
       LI   R0,3              1 player vs computer
       MOV  R0,@NPLAY
MS9    MOV  *R10+,R11
       RT

* GAMEOVER: final scores, winner, wait for fire
GAMEOVER DECT R10
       MOV  R11,*R10
       LI   R0,3
       MOV  R0,@SCRN
       DECT R10
       MOV  R13,*R10
       DECT R10
       MOV  R14,*R10
       CLR  @SHOWD
       BL   @DRAWDICE
       CLR  R1
       BL   @TOTALOF
       MOV  R0,R13
       LI   R1,1
       BL   @TOTALOF
       MOV  R0,R14
       BL   @CLRPANEL
       LI   R0,3*32+23
       LI   R1,S_GO
       LI   R2,QALERT
       BL   @PUTS
       LI   R0,6*32+23
       LI   R1,S_P1
       LI   R3,S_P1C
       BL   @CSEL
       LI   R2,QPANEL
       BL   @PUTS
       LI   R0,6*32+26
       MOV  R13,R1
       LI   R2,QPANEL
       LI   R3,48
       BL   @PUTNUM
       LI   R1,S_SOLO
       MOV  @NPLAY,R0
       CI   R0,1
       JEQ  GO3
       LI   R0,8*32+23
       LI   R1,S_P2
       LI   R3,S_P2C
       BL   @CSEL
       LI   R2,QPANEL
       BL   @PUTS
       LI   R0,8*32+26
       MOV  R14,R1
       LI   R2,QPANEL
       LI   R3,48
       BL   @PUTNUM
       C    R13,R14
       JH   GOW1
       JL   GOW2
       LI   R1,S_TIE
       JMP  GO3
GOW1   LI   R1,S_WIN1
       LI   R3,S_WIN1C
       JMP  GO2
GOW2   LI   R1,S_WIN2
       LI   R3,S_WIN2C
GO2    BL   @CSEL
GO3    LI   R0,11*32+23
       LI   R2,QCURS
       BL   @PUTS
       LI   R0,14*32+23
       LI   R1,S_AGAIN
       LI   R2,QPANEL
       BL   @PUTS
       LI   R1,SND_OVER
       BL   @SNDPLAY
GO4    BL   @VSYNC
       BL   @SCAN
       BL   @SNDTICK
       MOV  @KNEW,R0
       ANDI R0,K_FIRE
       JEQ  GO4
       BL   @SNDSEL
       LI   R1,10
       BL   @WAITF
       MOV  *R10+,R14
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT
