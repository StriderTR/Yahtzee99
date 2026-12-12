*********************************************************************
* pages.inc - help pages, quit confirmation, restart
*********************************************************************
* VCOPY: copy R2 blocks of 32 bytes inside VRAM, R0 = source  R1 = destination
VCOPY  DECT R10
       MOV  R11,*R10
VC1    SWPB R0
       MOVB R0,*R9
       SWPB R0
       MOVB R0,*R9
       LI   R3,VBUF
       LI   R4,32
VC2    MOVB @VDPRD,*R3+
       DEC  R4
       JNE  VC2
       MOV  R1,R5
       SWPB R5
       MOVB R5,*R9
       SWPB R5
       ORI  R5,>4000
       MOVB R5,*R9
       LI   R3,VBUF
       LI   R4,32
VC3    MOVB *R3+,*R8
       DEC  R4
       JNE  VC3
       AI   R0,32
       AI   R1,32
       DEC  R2
       JNE  VC1
       MOV  *R10+,R11
       RT

* PAGEIN: save the screen (names, attributes, sprites) in spare VRAM, hide the sprites
PAGEIN DECT R10
       MOV  R11,*R10
       LI   R0,NAMET
       LI   R1,>0400
       LI   R2,24
       BL   @VCOPY
       LI   R0,ATTRT
       LI   R1,>3800
       LI   R2,24
       BL   @VCOPY
       LI   R0,SATB
       LI   R1,>3400
       LI   R2,4
       BL   @VCOPY
       LI   R0,SATB
       LI   R1,>D000
       LI   R2,1
       BL   @VFILL
       MOV  *R10+,R11
       RT

* PAGEOUT: put the saved screen back
PAGEOUT DECT R10
       MOV  R11,*R10
       LI   R0,>0400
       LI   R1,NAMET
       LI   R2,24
       BL   @VCOPY
       LI   R0,>3800
       LI   R1,ATTRT
       LI   R2,24
       BL   @VCOPY
       LI   R0,>3400
       LI   R1,SATB
       LI   R2,4
       BL   @VCOPY
       MOV  *R10+,R11
       RT

* DRAWPAGE: R7 = help page 0..2
DRAWPAGE DECT R10
       MOV  R11,*R10
       BL   @SNDBLIP
       LI   R0,NAMET
       BL   @VWA
       MOV  R7,R1
       SLA  R1,1
       MOV  @HPTAB(R1),R1
       BL   @FARCALL
       DATA HLPD
       MOV  R7,R1
       SLA  R1,3
       MOV  R7,R2
       SLA  R2,4
       A    R2,R1
       AI   R1,B1_HATT
       LI   R2,24
       LI   R3,VBUF
       BL   @BCOPYM
       CLR  R6
DPG1   LI   R0,VBUF
       A    R6,R0
       MOVB *R0,R1
       MOV  R6,R0
       SLA  R0,5
       AI   R0,ATTRT
       LI   R2,32
       BL   @VFILL
       INC  R6
       CI   R6,24
       JNE  DPG1
       MOV  *R10+,R11
       RT

* HELP: three-page help screen; any screen can call it (via SCAN, FCTN+7)
HELP   DECT R10
       MOV  R11,*R10
       AI   R10,-18
       MOV  R0,*R10
       MOV  R1,@2(R10)
       MOV  R2,@4(R10)
       MOV  R3,@6(R10)
       MOV  R4,@8(R10)
       MOV  R5,@10(R10)
       MOV  R6,@12(R10)
       MOV  R7,@14(R10)
       MOV  R12,@16(R10)
       BL   @PAGEIN
       CLR  R7
HLP1   BL   @DRAWPAGE
HLP2   BL   @VSYNC
       BL   @SCAN0
       BL   @SNDTICK
       MOV  @KNEW,R0
       ANDI R0,K_FIRE+K_HELP+K_Q
       JEQ  HLP2
       ANDI R0,K_HELP+K_Q
       JNE  HLP9
       INC  R7
       CI   R7,3
       JL   HLP1
HLP9   BL   @PAGEOUT
       BL   @SNDBLIP
       MOV  *R10,R0
       MOV  @2(R10),R1
       MOV  @4(R10),R2
       MOV  @6(R10),R3
       MOV  @8(R10),R4
       MOV  @10(R10),R5
       MOV  @12(R10),R6
       MOV  @14(R10),R7
       MOV  @16(R10),R12
       AI   R10,18
       MOV  *R10+,R11
       RT

* QUITASK: "quit to title?" confirmation during a game; Y leaves, N / Q returns
QUITASK DECT R10
       MOV  R11,*R10
       AI   R10,-18
       MOV  R0,*R10
       MOV  R1,@2(R10)
       MOV  R2,@4(R10)
       MOV  R3,@6(R10)
       MOV  R4,@8(R10)
       MOV  R5,@10(R10)
       MOV  R6,@12(R10)
       MOV  R7,@14(R10)
       MOV  R12,@16(R10)
       BL   @PAGEIN
       LI   R1,T_FELT*256
       BL   @CLRSCR
       LI   R0,8*32+3
       LI   R1,S_QA
       LI   R2,QGOLD
       BL   @PUTS
       LI   R0,11*32+8
       LI   R1,S_QB
       LI   R2,QFELT
       BL   @PUTS
       LI   R0,13*32+8
       LI   R1,S_QC
       LI   R2,QFELT
       BL   @PUTS
       BL   @SNDERR
QA1    BL   @VSYNC
       BL   @SCAN0
       BL   @SNDTICK
       MOV  @KNEW,R0
       ANDI R0,K_Y
       JNE  QYES
       MOV  @KNEW,R0
       ANDI R0,K_N+K_Q
       JEQ  QA1
       BL   @PAGEOUT
       MOV  *R10,R0
       MOV  @2(R10),R1
       MOV  @4(R10),R2
       MOV  @6(R10),R3
       MOV  @8(R10),R4
       MOV  @10(R10),R5
       MOV  @12(R10),R6
       MOV  @14(R10),R7
       MOV  @16(R10),R12
       AI   R10,18
       MOV  *R10+,R11
       RT
QYES   B    @RESTART

* RESTART: abandon whatever is running and go back to the title screen
RESTART LIMI 0
       LWPI WS
       LI   R10,STACK
       LI   R8,VDPWD
       LI   R9,VDPWA
       LI   R1,SND_NONE
       BL   @SNDPLAY
       CLR  @KNEW
       CLR  @SHOWD
       BL   @TITLESCR
       B    @MENU
