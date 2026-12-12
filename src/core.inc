*********************************************************************
* core.inc  -  boot, VDP helpers, input, random, sound
* Conventions: R8=VDPWD  R9=VDPWA  R10=stack ptr  R11=link
*              R0-R7,R12 scratch; R13-R15 callee-saved (push if used)
*********************************************************************
START  LIMI 0
       LWPI WS
       LI   R10,STACK
       LI   R8,VDPWD
       LI   R9,VDPWA
       BL   @F18INIT
       MOV  R0,R0
       JEQ  START1
       B    @NOF18
START1 BL   @LOADGFX
       BL   @DISPON
       LI   R0,>ACE1
       MOV  R0,@RNG
       CLR  @SNDP
       CLR  @KHELD
       CLR  @MSGT
       LI   R0,1
       MOV  R0,@NPLAY
       BL   @TITLESCR
MENU   BL   @MENUSCR
       BL   @PLAYGAME
       BL   @GAMEOVER
       JMP  MENU

* ---------------------------------------------------------------- VDP
* VWA: set VRAM write address from R0 (R0 preserved)
VWA    SWPB R0
       MOVB R0,*R9
       SWPB R0
       ORI  R0,>4000
       MOVB R0,*R9
       ANDI R0,>3FFF
       RT

* VFILL: R0=addr  R1=byte (high)  R2=count
VFILL  DECT R10
       MOV  R11,*R10
       BL   @VWA
VF1    MOVB R1,*R8
       DEC  R2
       JNE  VF1
       MOV  *R10+,R11
       RT

* VWRITE: R0=addr  R1=source  R2=count
VWRITE DECT R10
       MOV  R11,*R10
       BL   @VWA
VW1    MOVB *R1+,*R8
       DEC  R2
       JNE  VW1
       MOV  *R10+,R11
       RT

* SETPAL: R1=palette index (0-63)  R2=colour word >0RGB
SETPAL SWPB R1
       ORI  R1,>8000
       MOVB R1,*R9
       LI   R3,>AF00
       MOVB R3,*R9
       MOVB R2,*R8
       SWPB R2
       MOVB R2,*R8
       RT

* F18INIT: unlock the enhanced registers and detect.  R0=0 if found.
F18INIT LI  R1,>1CB9
       MOVB R1,*R9
       SWPB R1
       MOVB R1,*R9
       SWPB R1
       MOVB R1,*R9
       SWPB R1
       MOVB R1,*R9
       LI   R1,>018F          R15 = 1 (select status S1)
       MOVB R1,*R9
       SWPB R1
       MOVB R1,*R9
       MOVB @VDPSTA,R2
       ANDI R2,>E000          keep ID bits 7-5 only
       LI   R1,>008F          R15 = 0
       MOVB R1,*R9
       SWPB R1
       MOVB R1,*R9
       LI   R0,1
       CI   R2,>E000          ID=111: F18A or PICO9918
       JNE  F18X
       CLR  R0
* program the register table
       LI   R1,REGTAB
F181   MOVB *R1+,*R9
       MOVB *R1+,*R9
       CI   R1,REGEND
       JNE  F181
F18X   RT

REGTAB BYTE >00,>80           R0  graphics I
       BYTE >82,>81           R1  display off, 16x16 sprites
       BYTE >00,>82           R2  name table >0000
       BYTE >C0,>83           R3  attribute table >3000 (chip rounds R3<<6 down to 2K)
       BYTE >01,>84           R4  tile patterns >0800 (+>0800 plane 1)
       BYTE >30,>85           R5  sprite attributes >1800
       BYTE >04,>86           R6  sprite patterns >2000 (+>0800 plane 1)
       BYTE >00,>87           R7  backdrop = palette entry 0 (dark felt green), as GeoClock
       BYTE >00,>98           R24 palette bank 0
       BYTE >00,>99           R25-R28 scroll / page registers cleared (as GeoClock)
       BYTE >00,>9A
       BYTE >00,>9B
       BYTE >00,>9C
       BYTE >00,>9D           R29 plane spacing >0800
       BYTE >10,>9E           R30 16 sprites per scanline
       BYTE >00,>9F           R31 bitmap layer off
       BYTE >00,>A0           R32-R36 bitmap geometry cleared
       BYTE >00,>A1
       BYTE >00,>A2
       BYTE >00,>A3
       BYTE >00,>A4
       BYTE >00,>AF           R47 palette port off
       BYTE >01,>B0           R48 VRAM auto-increment = 1
       BYTE >22,>B1           R49 tiles ECM2, sprites ECM2
       BYTE >02,>B2           R50 per-position tile attributes
REGEND EQU  $

* LOADGFX: palette, clear VRAM, unpack tile+sprite patterns
LOADGFX DECT R10
       MOV  R11,*R10
       LI   R0,>C0AF          R47 = palette write, auto increment, idx 0
       MOVB R0,*R9
       SWPB R0
       MOVB R0,*R9
       LI   R1,B1_PAL
       LI   R2,B1_PALL
       BL   @BCOPY
       LI   R0,NAMET
       LI   R1,>2000
       LI   R2,768
       BL   @VFILL
       LI   R0,ATTRT
       CLR  R1
       LI   R2,768
       BL   @VFILL
       LI   R0,SATB
       LI   R1,>D000
       LI   R2,1
       BL   @VFILL
       LI   R4,ATAB
LG2    MOV  *R4+,R0
       JEQ  LG3
       BL   @VWA
       MOV  *R4+,R1
       MOV  *R4+,R2
       BL   @BCOPY
       JMP  LG2
LG3    MOV  *R10+,R11
       RT

* DISPON: switch the display on (R1 = >C2: 16K, display, 16x16 sprites)
DISPON LI   R1,>C281
       MOVB R1,*R9
       SWPB R1
       MOVB R1,*R9
       RT

* VSYNC: wait for the frame flag
VSYNC  MOVB @VDPSTA,R0
       JLT  VSY1
       JMP  VSYNC
VSY1   INC  @FRM
       RT

* WAITF: R1 = frames to wait (sound keeps running)
WAITF  DECT R10
       MOV  R11,*R10
       DECT R10
       MOV  R13,*R10
       DECT R10
       MOV  R1,*R10
WF1    BL   @VSYNC
       BL   @SNDTICK
       DEC  *R10
       JNE  WF1
       INCT R10
       MOV  *R10+,R13
       MOV  *R10+,R11
       RT

* CLRSCR: R1 = tile (high byte) for the whole name table, attributes 0
CLRSCR DECT R10
       MOV  R11,*R10
       LI   R0,NAMET
       LI   R2,768
       BL   @VFILL
       LI   R0,ATTRT
       CLR  R1
       LI   R2,768
       BL   @VFILL
       MOV  *R10+,R11
       RT

* PUTS: R0=position (row*32+col)  R1=zero-terminated string  R2=attr (high)
PUTS   DECT R10
       MOV  R11,*R10
       MOV  R0,R3
       BL   @VWA
       MOV  R1,R4
PUT1   MOVB *R4+,R5
       JEQ  PUT2
       MOVB R5,*R8
       JMP  PUT1
PUT2   S    R1,R4
       DEC  R4
       JEQ  PUT4
       MOV  R3,R0
       AI   R0,ATTRT
       BL   @VWA
PUT3   MOVB R2,*R8
       DEC  R4
       JNE  PUT3
PUT4   MOV  *R10+,R11
       RT

* PUTNUM: R0=position  R1=value (>=>8000 means blank)  R2=attr  R3=digit tile
*         base (48 normal, 160 preview, 170 cursor).  4 cells, right aligned.
PUTNUM DECT R10
       MOV  R11,*R10
       MOV  R0,@TMPW
       CI   R1,>8000
       JHE  PNBLK
       MOV  R1,R7
       LI   R12,10
       LI   R5,4
       LI   R4,NBUF+4
PN1    DEC  R4
       MOV  R7,R0
       CLR  R6
       DIV  R12,R6
       A    R3,R7
       SWPB R7
       MOV  R0,R0
       JNE  PN2
       CI   R5,4
       JEQ  PN2
       LI   R7,>2000
PN2    MOVB R7,*R4
       MOV  R6,R7
       DEC  R5
       JNE  PN1
       JMP  PN3
PNBLK  LI   R7,>2020
       MOV  R7,@NBUF
       MOV  R7,@NBUF+2
PN3    MOV  @TMPW,R0
       BL   @VWA
       LI   R4,NBUF
       MOVB *R4+,*R8
       MOVB *R4+,*R8
       MOVB *R4+,*R8
       MOVB *R4+,*R8
       MOV  @TMPW,R0
       AI   R0,ATTRT
       BL   @VWA
       MOVB R2,*R8
       MOVB R2,*R8
       MOVB R2,*R8
       MOVB R2,*R8
       MOV  *R10+,R11
       RT

* ---------------------------------------------------------------- input
* SCAN: reads keyboard + both joysticks.
*   KHELD = keys down now, KNEW = keys newly pressed this frame
SCAN0  LI   R12,>0024
       SBZ  3                 alpha lock off (needed for joystick up/down)
       CLR  R5
       LI   R2,KEYTAB
       CLR  R3
SC1    MOV  R3,R1
       SWPB R1
       LDCR R1,3              select keyboard column
       LI   R0,6
       DEC  R0
       JNE  $-2
       LI   R12,>0006
       STCR R4,8              read the eight row bits
       LI   R12,>0024
SC2    MOV  *R2+,R0
       JEQ  SC4
       MOV  *R2+,R1
       CZC  R0,R4
       JNE  SC2
       SOC  R1,R5
       JMP  SC2
SC4    INC  R3
       CI   R3,8
       JNE  SC1
       MOV  R5,R0
       ANDI R0,>1800          FCTN + '=' = QUIT
       CI   R0,>1800
       JNE  SC5
       B    @QUIT
SC5    MOV  R5,R0
       ANDI R0,>3000          FCTN + 7 = help
       CI   R0,>3000
       JEQ  SC5A
       ANDI R5,>DFFF
SC5A   ANDI R5,>E7FF          drop the FCTN / = helper bits
       MOV  R5,R1
       SZC  @KHELD,R1
       MOV  R5,R0
       ANDI R0,K_UP+K_DOWN
       JEQ  SC6
       MOV  @KHELD,R2
       COC  R0,R2
       JNE  SC6
       INC  @KREP             auto-repeat for up / down
       MOV  @KREP,R2
       CI   R2,15
       JL   SC7
       ANDI R2,3
       JNE  SC7
       SOC  R0,R1
       JMP  SC7
SC6    CLR  @KREP
SC7    MOV  R1,@KNEW
       MOV  R5,@KHELD
       MOV  R1,R1
       JEQ  SC8
       MOV  @RNG,R0           stir the random seed with key timing
       A    @FRM,R0
       ORI  R0,1
       MOV  R0,@RNG
SC8    RT

* SCAN: keyboard/joystick scan plus the global keys (help, quit)
SCAN   DECT R10
       MOV  R11,*R10
       BL   @SCAN0
       MOV  @KNEW,R0
       ANDI R0,K_HELP
       JEQ  SCW1
       BL   @HELP
       CLR  @KNEW
SCW1   MOV  @KNEW,R0
       ANDI R0,K_Q
       JEQ  SCW9
       MOV  @SCRN,R0
       JEQ  SCW9              title screen: Q does nothing
       CI   R0,2
       JEQ  SCWQ
       B    @RESTART          menu / game over: straight to the title
SCWQ   BL   @QUITASK
       CLR  @KNEW
SCW9   MOV  *R10+,R11
       RT

* per column: (row mask << 8, output bit) pairs, 0 ends the column
KEYTAB DATA >0100,>0800,>0200,K_FIRE,>0400,K_FIRE,>1000,>1000,0
       DATA >2000,K_LEFT,>8000,K_DOWN,>1000,>0040,0
       DATA >2000,K_RIGHT,>4000,K_UP,>1000,>0080,0
       DATA >1000,>0100,>0800,K_HELP,0
       DATA >1000,>0200,>0400,K_Y,>0100,K_N,0
       DATA >1000,K_1,>4000,K_Q,0
       DATA >0100,K_FIRE,>0200,K_LEFT,>0400,K_RIGHT,>0800,K_DOWN,>1000,K_UP,0
       DATA >0100,K_FIRE,>0200,K_LEFT,>0400,K_RIGHT,>0800,K_DOWN,>1000,K_UP,0

* ---------------------------------------------------------------- random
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

* RAND6: R0 = 1..6
RAND6  DECT R10
       MOV  R11,*R10
       BL   @RAND
       LI   R1,6
       MPY  R1,R0
       INC  R0
       MOV  *R10+,R11
       RT

* ---------------------------------------------------------------- sound
* streams: bytes <>40 or >=>80 go to the SN76489; >40..>7E = wait n-63 frames; >7F end
SNDERR LI   R1,SND_ERROR
       JMP  SNDPLAY
SNDSEL LI   R1,SND_SELECT
       JMP  SNDPLAY
SNDBLIP LI  R1,SND_BLIP
SNDPLAY MOV R1,@SNDP
       CLR  @SNDW
       RT

SNDTICK DECT R10
       MOV  R11,*R10
       BL   @FARCALL
       DATA SNDT1
       MOV  *R10+,R11
       RT

* BCOPY: copy R2 bytes from bank-1 ROM at R1 to the VDP data port (R8)
BCOPY  DECT R10
       MOV  R11,*R10
       BL   @FARCALL
       DATA BCV
       MOV  *R10+,R11
       RT
* BCOPYM: copy R2 bytes from bank-1 ROM at R1 to CPU memory at R3
BCOPYM DECT R10
       MOV  R11,*R10
       BL   @FARCALL
       DATA BMV
       MOV  *R10+,R11
       RT

* ---------------------------------------------------------------- no F18A
NOF18  LI   R1,NFREGS
NF1    MOVB *R1+,*R9
       MOVB *R1+,*R9
       CI   R1,NFEND
       JNE  NF1
       LI   R0,>0800
       BL   @VWA
       LI   R1,B1_P0
       LI   R2,B1_P0L
       BL   @BCOPY
       LI   R0,NAMET
       LI   R1,>2000
       LI   R2,768
       BL   @VFILL
       LI   R0,>0380
       LI   R1,>F400
       LI   R2,32
       BL   @VFILL
       LI   R0,11*32+4
       LI   R1,S_NF1
       CLR  R2
       BL   @PUTS
       LI   R1,>C081
       MOVB R1,*R9
       SWPB R1
       MOVB R1,*R9
       JMP  $
NFREGS BYTE >00,>80,>80,>81,>00,>82,>0E,>83,>01,>84,>7F,>85,>00,>86,>04,>87
NFEND  EQU  $

* QUIT: hand the video chip back cleanly, then reset to the TI title screen
QUIT   LI   R1,>C0AF          palette write, auto-increment from entry 0
       MOVB R1,*R9
       SWPB R1
       MOVB R1,*R9
       LI   R1,STDPAL
       LI   R2,32
QU1    MOVB *R1+,*R8
       DEC  R2
       JNE  QU1
       LI   R1,>80B2          R50 bit 7: re-lock F18A, restore register defaults
       MOVB R1,*R9
       SWPB R1
       MOVB R1,*R9
       LI   R1,>0081          R1 = 0 (display blanked)
       MOVB R1,*R9
       SWPB R1
       MOVB R1,*R9
       BLWP @0
STDPAL DATA >0000,>0000,>02C3,>05D6,>054F,>076F,>0D54,>04EF
       DATA >0F54,>0F76,>0DC3,>0ED6,>02B2,>0C5C,>0CCC,>0FFF
