from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table, TableStyle,
                                PageBreak, KeepTogether, NextPageTemplate)
from reportlab.platypus.flowables import HRFlowable
from PIL import Image as PI

FELT = colors.Color(17/255, 102/255, 51/255)
GOLD = colors.HexColor('#F2A81D')
NAVY = colors.HexColor('#1C2B5A')
CREAM = colors.HexColor('#FFF4D6')
INK = colors.HexColor('#222222')
W, H = letter
M = 0.8 * inch

base = ParagraphStyle('b', fontName='Helvetica', fontSize=10.5, leading=15, textColor=INK, spaceAfter=6)
h1 = ParagraphStyle('h1', parent=base, fontName='Helvetica-Bold', fontSize=20, leading=24, textColor=FELT, spaceBefore=6, spaceAfter=8, keepWithNext=1)
h2 = ParagraphStyle('h2', parent=base, fontName='Helvetica-Bold', fontSize=13, leading=17, textColor=NAVY, spaceBefore=10, spaceAfter=4, keepWithNext=1)
cap = ParagraphStyle('cap', parent=base, fontSize=8.5, leading=11, textColor=colors.HexColor('#555555'), alignment=TA_CENTER, spaceAfter=10)
bul = ParagraphStyle('bul', parent=base, leftIndent=14, bulletIndent=2, spaceAfter=3)
cell = ParagraphStyle('cell', parent=base, fontSize=9.5, leading=12.5, spaceAfter=0)
cellb = ParagraphStyle('cellb', parent=cell, fontName='Helvetica-Bold')
note = ParagraphStyle('note', parent=base, fontSize=9.5, leading=13, textColor=NAVY, backColor=CREAM, borderPadding=(6, 8, 6, 8),
                      spaceBefore=6, spaceAfter=12)


def P(t, s=base): return Paragraph(t, s)
def B(t): return Paragraph(t, bul, bulletText='•')


def shot(name, w=3.3 * inch):
    iw, ih = PI.open('man/%s.png' % name).size
    return Image('man/%s.png' % name, width=w, height=w * ih / iw)


def pair(a, ca, b, cb_, w=3.25 * inch):
    t = Table([[shot(a, w), shot(b, w)], [P(ca, cap), P(cb_, cap)]], colWidths=[(W - 2 * M) / 2] * 2)
    t.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    return t


def grid(rows, widths, head=True):
    data = []
    for i, r in enumerate(rows):
        data.append([P(c, cellb if (i == 0 and head) else cell) if isinstance(c, str) else c for c in r])
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#BBBBBB')),
          ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
          ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F6F1E4')])]
    if head:
        st += [('BACKGROUND', (0, 0), (-1, 0), GOLD)]
    t.setStyle(TableStyle(st))
    return t


def cover(c, d):
    c.saveState()
    c.setFillColor(FELT); c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(colors.Color(0, 0, 0, 0.12)); c.setFillAlpha(0.12)
    for x in range(0, int(W), 12):
        for y in range(0, int(H), 12):
            c.circle(x + (6 if (y // 12) % 2 else 0), y, 0.9, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFillAlpha(1)
    lw = 6.6 * inch
    c.drawImage('man/logo.png', (W - lw) / 2, H - 3.3 * inch, width=lw, height=lw * 384 / 2784)
    c.setFillColor(GOLD); c.setFont('Helvetica-Bold', 17)
    c.drawCentredString(W / 2, H - 3.75 * inch, 'VS COMPUTER EDITION  •  USER MANUAL')
    c.setFillColor(colors.white); c.setFont('Helvetica', 12)
    c.drawCentredString(W / 2, H - 4.1 * inch, 'A dice game for the TI-99/4A  •  Enhanced for the PICO9918 / F18A')
    sw = 4.6 * inch
    c.drawImage('man/title.png', (W - sw) / 2, 2.35 * inch, width=sw, height=sw * 576 / 768)
    c.setStrokeColor(GOLD); c.setLineWidth(2)
    c.rect((W - sw) / 2 - 2, 2.35 * inch - 2, sw + 4, sw * 576 / 768 + 4, stroke=1, fill=0)
    c.setFillColor(GOLD); c.setFont('Helvetica-Bold', 11)
    c.drawCentredString(W / 2, 1.5 * inch, 'Created By: The Classic Geek and Claude 2026')
    c.setFillColor(colors.white); c.setFont('Helvetica', 10)
    c.drawCentredString(W / 2, 1.2 * inch, 'Freeware  •  Open Source')
    c.restoreState()


def later(c, d):
    c.saveState()
    c.setFillColor(FELT); c.rect(0, H - 0.45 * inch, W, 0.45 * inch, stroke=0, fill=1)
    c.setFillColor(GOLD); c.setFont('Helvetica-Bold', 10)
    c.drawString(M, H - 0.29 * inch, 'YAHTZEE 99 VS')
    c.setFillColor(colors.white); c.setFont('Helvetica', 9)
    c.drawRightString(W - M, H - 0.29 * inch, 'User Manual')
    c.setFillColor(colors.HexColor('#777777')); c.setFont('Helvetica', 8.5)
    c.drawCentredString(W / 2, 0.45 * inch, 'Page %d' % (d.page - 1))
    c.restoreState()


doc = BaseDocTemplate('out/release/YAHTZEEVS_Manual.pdf', pagesize=letter, leftMargin=M, rightMargin=M,
                      topMargin=0.85 * inch, bottomMargin=0.8 * inch, title='YAHTZEE 99 VS User Manual',
                      author='The Classic Geek and Claude', subject='TI-99/4A Yahtzee for PICO9918 / F18A')
fr = Frame(M, 0.8 * inch, W - 2 * M, H - 1.65 * inch, id='f', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
fr0 = Frame(0, 0, 100, 100, id='f0', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate('cover', frames=[fr0], onPage=cover), PageTemplate('body', frames=[fr], onPage=later)])

S = [NextPageTemplate('body'), PageBreak()]
CW = W - 2 * M

# ---- contents / intro
S += [P('Contents', h1)]
toc = [('1', 'Introduction'), ('2', 'What You Need'), ('3', 'The Files and How to Load Them'), ('4', 'Starting a Game'),
       ('5', 'The Game Screen'), ('6', 'How to Play'), ('7', 'Controls'), ('8', 'Scoring'),
       ('9', 'Help, Quit and Exit'), ('10', 'Sound'), ('11', 'Tested On'), ('12', 'Troubleshooting'),
       ('13', 'Credits and License')]
half = (len(toc) + 1) // 2
rows = [[toc[i][0] + '.  ' + toc[i][1], (toc[i + half][0] + '.  ' + toc[i + half][1]) if i + half < len(toc) else ''] for i in range(half)]
S += [grid(rows, [CW / 2, CW / 2], head=False), Spacer(1, 6)]

S += [P('1. Introduction', h1),
      P('YAHTZEE 99 VS is the same game as YAHTZEE 99 with one addition: a <b>One Player vs. Computer</b> mode. It is a modern take on the 1979 Milton Bradley / Gamevision Yahtzee cartridge for the TI-99/4A. '
        'It keeps the classic game: five dice, three rolls per turn, thirteen rounds, one or two players, and the '
        'Regular and Challenge modes, plus a computer opponent for the lone player. It adds a richer picture and sound by using the enhanced graphics of the '
        '<b>PICO9918</b> or <b>F18A</b> video card: shaded dice, tumbling dice animation, a striped score card, a '
        'large title logo, a remixed theme tune and sound effects.'),
      P('The game is controlled from the keyboard or a joystick. The joystick fire button works as the Enter key, '
        'so the whole game can be played with just a joystick. Dice can be held with the number keys 1 to 5 or, on a joystick, by moving the cursor down to the dice.'),
      P('<b>Freeware and open source.</b> YAHTZEE 99 is free to use and share, and the complete source code '
        'is available. See Section 13.', note)]

S += [P('2. What You Need', h1),
      P('YAHTZEE 99 VS is not a plain TI-99/4A game: it needs the enhanced video chip. Without it, the game shows a '
        'message saying a PICO9918 is required and stops.'),
      grid([['Item', 'Requirement'],
            ['Computer', 'TI-99/4A (or a compatible system such as a modern replacement console).'],
            ['Video', '<b>PICO9918</b> or <b>F18A</b> video card (required). The game uses its enhanced colour tile and sprite modes and its programmable palette.'],
            ['Memory', 'Nothing extra. No 32K expansion, SAMS or disk drive is needed.'],
            ['Cartridge loader', 'A device that can present a banked 32 KB cartridge image, such as a PicoPEB, a FinalGROM99, or an emulator (see Section 3). The game is not made for a real cartridge.'],
            ['Input', 'The TI keyboard, and optionally a joystick (single fire button).'],
            ['Display / Sound', 'Normal TI video and sound output (the sound chip is the standard SN76489).']],
           [1.4 * inch, CW - 1.4 * inch]),
      Spacer(1, 8)]

S += [PageBreak(), P('3. The Files and How to Load Them', h1),
      P('The game is larger than a single 8 KB cartridge bank, so it comes as one <b>banked cartridge</b> image of 32 KB (four 8 KB banks):'),
      grid([['File', 'What it is'],
            ['<b>YAHTZEEVS9-8.bin</b>', 'The whole game as a single 32 KB banked cartridge image, for the <b>PicoPEB</b>, the <b>FinalGROM99</b> and other loaders. '
             'Bank 0 holds the program and game logic, bank 1 the pictures, sounds and help pages, bank 2 the computer player, and bank 3 is spare.']],
           [1.8 * inch, CW - 1.8 * inch]),
      Spacer(1, 6),
      P('<b>Keep the "-8" at the end of the file name.</b> Some loaders, the FinalGROM99 among them, use the end of the name to decide how to load a file.'),
      P('<b>Note:</b> earlier versions of YAHTZEE 99 VS came as a pair of 8 KB files (YAHTZEEVSC.bin and YAHTZEEVSD.bin). This version needs the single 32 KB file instead; the old pair does not contain the new computer player.'),
      P('Loading', h2),
      B('<b>PicoPEB:</b> copy YAHTZEEVS9-8.bin to the card or folder the PEB loads cartridge images from, and load it like any other ROM file.'),
      B('<b>FinalGROM99:</b> copy YAHTZEEVS9-8.bin to the FinalGROM\'s card and select the game from its menu.'),
      B('<b>Other loaders:</b> use the loader\'s normal way of running a banked cartridge image.'),
      B('<b>JS99\'er (online emulator):</b> load the cartridge image from the emulator\'s cartridge / load-from-file options, and '
        'select one of its PICO9918 video options so the enhanced graphics are available. <b>If the cursor or joystick seems stuck on up or down, '
        'open the emulator\'s Keyboard tab and click the Alpha Lock key with the mouse to turn it off.</b>'),
      P('Once loaded, the game appears in the TI master selection list as <b>YAHTZEE 99 VS</b>. Press its number key '
        '(or the number shown) to start it.'),
      Spacer(1, 2)]

# ---- starting
S += [PageBreak(), P('4. Starting a Game', h1),
      P('The title screen shows the logo, tumbling dice and the credits. Press <b>FIRE</b> or <b>ENTER</b> to continue. '
        'FCTN+7 shows the help pages at any time.'),
      pair('title', 'Title screen with the animated dice', 'menu_players', 'Choose the number of players'),
      P('<b>Players.</b> Choose <b>1 PLAYER</b> or <b>2 PLAYERS</b> ("take turns, high total wins"). '
        'Move the cursor with E / X, FCTN+E / FCTN+X or the joystick up and down, then press ENTER or FIRE. '
        'You can also just press the 1 or 2 key.'),
      P('<b>One player: Solo or VS Computer.</b> Choosing 1 PLAYER opens a second menu:'),
      B('<b>Solo:</b> the classic game. Beat your own best score.'),
      B('<b>VS Computer:</b> you play against the computer. You are the <b>YOU</b> column and the computer is the <b>COM</b> column. Press 1 or 2 here too, or move the cursor and press ENTER or FIRE.'),
      pair('menu_solo', 'One player: Solo or VS Computer', 'vs_pick', 'Your turn against the computer'),
      P('<b>Game mode (2 players).</b> With two players you also choose a mode:'),
      B('<b>Regular:</b> each player rolls their own dice.'),
      B('<b>Challenge:</b> both players start every round with the <i>same</i> first roll, so the contest is about decisions, not luck.'),
      pair('menu_mode', 'Choose Regular or Challenge', 'rolled', 'The first turn of a new game')]

# ---- game screen
S += [PageBreak(), P('5. The Game Screen', h1),
      P('In VS Computer mode the panel on the right reads <b>COMPUTER</b> during its turn. The computer rolls and holds dice on screen like a person, so you can watch it play, and its turn then ends with a box filled in. '
        'You can still use FCTN+7 (help) or Q (quit) while it is playing.'),
      P('The left side shows the score card with a column for each player, and the right panel shows whose turn it is, '
        'the round number (1 to 13), the three roll lamps, the ROLL button and a reminder of the keys. '
        'Your five dice are along the bottom, numbered 1 to 5.'),
      shot('held', 5.2 * inch), P('Dice 1 and 3 are being held (light green with HOLD underneath). The roll lamps show how many rolls you have used.', cap),
      grid([['Area', 'Meaning'],
            ['Score card', 'Thirteen scoring boxes plus UPPER BONUS, YZ BONUS and TOTAL, one column per player. '
                           'Filled boxes show the points you took. In the box under the cursor, a blinking number previews what that box would score right now.'],
            ['Roll lamps', 'Three lamps. One fills in with each roll; after the third roll you must pick a box.'],
            ['ROLL button', 'Highlighted when you can roll. Shown as ---- when you must score instead.'],
            ['Dice', 'Held dice turn light green and show HOLD. Unheld dice are cream and show their key number.'],
            ['Message line', 'Short prompts: ROLL 1ST, ROLL!, PICK ONE, YAHTZEE!']],
           [1.3 * inch, CW - 1.3 * inch])]

# ---- how to play
S += [PageBreak(), P('6. How to Play', h1),
      P('<b>VS Computer.</b> You and the computer alternate turns for 13 rounds, as in the two-player game, each with a column on the score card. The highest total wins; the Game Over screen shows YOU WIN!, COM WINS or a tie.'),
      P('<b>How the computer plays.</b> Before each roll decision, the computer tries every way of holding its dice and imagines a dozen different re-rolls of the rest. '
        'It scores each imagined result in the best box that is <i>still open</i> (comparing each score with what that box usually gives), and picks the hold with the best average. '
        'So it keeps its eye on what it still needs: it goes for a Yahtzee with four of a kind when that is worth the risk, chases straights and full houses when those boxes are open, and does not waste turns on boxes it has already filled. '
        'It may take a second or two to think. It plays a strong game, but luck still decides a lot, and it can be beaten.', base),
      P('The goal is to score the most points over <b>13 rounds</b>. Each round you take one turn and fill in exactly one box on your score card, '
        'so by the end of the game every box is used once.'),
      P('Your turn', h2),
      B('<b>Roll.</b> Press ENTER or FIRE with the ROLL button highlighted. The five dice tumble and settle.'),
      B('<b>Hold.</b> Press <b>1</b> to <b>5</b> to hold or release a die. Held dice are kept; the others are re-rolled on your next roll. '
        'With a joystick, move the cursor down past the last score box to the dice, use Left / Right to pick a die and press FIRE to hold or release it. '
        'Up or Down moves back to the score card or the ROLL button.'),
      B('<b>Roll again.</b> You may roll up to <b>three times</b> in a turn. You can stop early.'),
      B('<b>Score.</b> Move the cursor (E / X or joystick) to a box and press ENTER or FIRE. The blinking preview shows the points that box would give. '
        'You <i>must</i> fill a box after your final roll: if nothing fits, take a 0 in a box you can spare.'),
      B('Each box can be used only once. Then it is the next player\'s turn, or the next round if you are playing alone.'),
      P('Strategy in brief', h2),
      B('Go for the upper-section bonus: three of each number in the Ones to Sixes boxes adds up to 63 points, which earns a 35 bonus.'),
      B('Keep the big prizes (Yahtzee, Large Straight, Full House) in mind from the first roll, but do not be afraid of a 0 in Yahtzee late in the game.'),
      B('Chance is a safe box for a poor roll. Save it for when you need it.'),
      P('The game ends after round 13. The Game Over screen shows the totals (and who won, or a tie). Press FIRE for a new game.'),
      pair('held', 'Holding dice with keys 1 to 5', 'rolled', 'A fresh turn: press ENTER or FIRE to roll')]

# ---- controls
S += [PageBreak(), P('7. Controls', h1),
      grid([['Action', 'Keyboard', 'Joystick'],
            ['Move up / down through ROLL, the score card and the dice', 'E / X (or FCTN+E / FCTN+X)', 'Up / Down'],
            ['Select / roll / score / next page', 'ENTER or SPACE', 'FIRE'],
            ['Hold or release a die', '1, 2, 3, 4, 5', 'Down to the dice, Left / Right to pick one, FIRE to hold or release'],
            ['Choose 1 or 2 players, then Solo or VS Computer', '1 or 2', 'Up / Down, then FIRE'],
            ['Help pages', 'FCTN+7', '—'],
            ['Quit to the title screen', 'Q (then Y to confirm)', '—'],
            ['Exit to the TI master title screen', 'FCTN+= (QUIT)', '—']],
           [2.4 * inch, 2.7 * inch, CW - 5.1 * inch])]

# ---- scoring
S += [P('8. Scoring', h1),
      P('Upper section', h2),
      grid([['Box', 'Score'],
            ['Ones, Twos, Threes, Fours, Fives, Sixes', 'Add up only the dice showing that number.'],
            ['Upper Bonus', '<b>35 points</b> if your six upper boxes total <b>63 or more</b> (that is, an average of three of each number).']],
           [2.8 * inch, CW - 2.8 * inch]),
      P('Lower section', h2),
      grid([['Box', 'You need', 'Score'],
            ['3 of a Kind', 'At least three dice alike', 'Total of all five dice'],
            ['4 of a Kind', 'At least four dice alike', 'Total of all five dice'],
            ['Full House', 'Three of one number and two of another', '25'],
            ['Small Straight', 'Four dice in sequence (e.g. 2-3-4-5)', '30'],
            ['Large Straight', 'Five dice in sequence (1-2-3-4-5 or 2-3-4-5-6)', '40'],
            ['Yahtzee', 'All five dice alike', '50'],
            ['Chance', 'Anything', 'Total of all five dice']],
           [1.5 * inch, 3.3 * inch, CW - 4.8 * inch]),
      P('Extra Yahtzees', h2),
      P('If you have already scored 50 in the Yahtzee box, each further Yahtzee earns a <b>YZ BONUS of 100 points</b>. '
        'An extra Yahtzee can also be used as a <b>joker</b>: it may be scored in the Full House, Small Straight or Large Straight boxes for their full value.')
      ,P('<b>Totals.</b> TOTAL = all thirteen boxes + Upper Bonus + YZ Bonus. A box that does not fit can still be taken for 0. The highest total wins; equal totals are a tie.')]

# ---- help / quit
S += [PageBreak(), P('9. Help, Quit and Exit', h1),
      P('<b>Help (FCTN+7).</b> Press FCTN+7 on any screen for a three-page help: how to play and the controls, the scoring rules and '
        'extra Yahtzees, and an About page. Press FIRE to go to the next page; after the third page you return exactly where you were.'),
      pair('help1', 'Help page 1: how to play', 'help2', 'Help page 2: scoring'),
      P('<b>Quit (Q).</b> During a game, Q asks "QUIT TO THE TITLE SCREEN?" Press <b>Y</b> to quit or <b>N</b> to keep playing. '
        'On the menus and Game Over screen Q goes straight back to the title screen.'),
      P('<b>Exit to the TI screen (FCTN+=).</b> Leaves the game, switches the video chip back to its normal TI state and restores the standard '
        'TI colours, so you can load something else without a power cycle.'),
      P('10. Sound', h1),
      P('The title screen plays an original remix of the classic Yahtzee theme tune (F major, about 150 beats per minute, with a bouncy melody, '
        'bass line, harmony and snare). In the game, sound effects play for dice rattling and landing, holding a die, moving the cursor, scoring, '
        'bonuses, a Yahtzee, a zero score, errors and game over. The sound is the standard TI SN76489 chip, with nothing extra needed.')]

# ---- tested
S += [P('11. Tested On', h1),
      P('YAHTZEE 99 VS adds the VS Computer mode to the original game. This 32 KB version of YAHTZEE 99 VS, with the stronger computer player, has been played on a real <b>PicoPEB</b> with a PICO9918. The other platforms below were confirmed with the original 16 KB YAHTZEE 99, whose game code is shared; the 32 KB VS image has not been tried on them yet:'),
      grid([['Platform', 'Notes'],
            ['TI-99/4A with <b>PicoPEB</b> + <b>PICO9918</b>', 'Primary development system. Loads as the single 32 KB file; display, controls, joystick, sound and exit confirmed, including VS Computer mode.'],
            ['TI-99/4A with a real <b>F18A</b>', 'Confirmed on real F18A hardware, with the game running correctly.'],
            ['<b>FinalGROM99</b>', 'Confirmed with the original game, using its combined 16 KB image. The 32 KB image has not been tried yet.'],
            ['<b>JS99\'er</b> online emulator', 'Confirmed on two versions, js99er.visrealm.au and www.js99er.net, using the PICO9918 video options (including the V9938 options).']],
           [2.8 * inch, CW - 2.8 * inch]),
      Spacer(1, 4),
      P('The scoring logic was also checked against a reference for all 7,776 possible dice rolls in all 13 categories.', base)]

S += [P('12. Troubleshooting', h1),
      grid([['Problem', 'What to try'],
            ['A "needs PICO9918 / F18A" message appears', 'The enhanced video chip was not found. Fit a PICO9918 or F18A, or choose a PICO9918 video option in your emulator.'],
            ['The game will not load', 'Use the single 32 KB file YAHTZEEVS9-8.bin (not the old C and D pair), and make sure the "-8" is still on the end of the name.'],
            ['Garbled or mirrored graphics', 'Make sure the video card firmware is up to date and that nothing else is writing to the video chip. Power cycle and try again.'],
            ['Leftover graphics after leaving', 'Always leave with FCTN+= (QUIT), which restores the video chip, rather than resetting the video card mid-game.'],
            ['JS99\'er: cursor or joystick acts as if up or down is held down', 'The emulator may have its <b>Alpha Lock</b> turned on. Open the <b>Keyboard</b> tab and click the Alpha Lock key with the mouse so it is off. This applies to both js99er.visrealm.au and www.js99er.net (alpha lock on the real TI-99/4A also makes joystick up read as held).'],
            ['No sound', 'Check the console\'s sound output and the volume of your emulator or monitor.']],
           [2.2 * inch, CW - 2.2 * inch])]

# ---- credits
S += [P('13. Credits and License', h1),
      Table([[P('<font color="#F2A81D"><b>Created By: The Classic Geek and Claude 2026</b></font><br/>'
                '<font color="white">Enhanced for PICO9918 / F18A • A dice game for the TI-99/4A</font>',
                ParagraphStyle('cr', parent=base, alignment=TA_CENTER, leading=17))]], colWidths=[CW],
            style=TableStyle([('BACKGROUND', (0, 0), (-1, -1), FELT), ('TOPPADDING', (0, 0), (-1, -1), 12),
                              ('BOTTOMPADDING', (0, 0), (-1, -1), 12)])),
      Spacer(1, 8),
      P('<b>Freeware and open source.</b> YAHTZEE 99 is freeware: it is free to download, play and share, and it may not be sold. '
        'The complete source code (TMS9900 assembly, plus the tools used to build and test it) is included and open for anyone to study, '
        'modify and build upon. If you share a modified version, please credit the original authors.'),
      P('The game is a fan-made tribute to the original 1979 Yahtzee cartridge. YAHTZEE is a trademark of its respective owner, and this project '
        'is not affiliated with or endorsed by them. Thanks to the TI-99/4A community, and to the makers of the PICO9918, F18A, PicoPEB, '
        'FinalGROM99 and JS99\'er.')]

# cover is page 1: build with a cover-only first flowable
story = [Spacer(1, 1), NextPageTemplate('body'), PageBreak()] + S[2:]
doc.build(story)
