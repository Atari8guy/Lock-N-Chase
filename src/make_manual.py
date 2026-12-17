"""Generate printable 6 x 8.5 inch instruction booklet (ReportLab)."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from pathlib import Path
W,H=432,612; M=32; BW=W-2*M
paper='#F8F2E5'; ink='#171B2C'; blue='#193DAB'; red='#D4514D'; gold='#EEC456'; green='#207C46'; muted='#65646B'
c=canvas.Canvas('locknchase_v1_0_manual.pdf',pagesize=(W,H));c.setTitle("Lock 'n' Chase - Atari 8-bit instruction manual");c.setAuthor('Atari 8-bit fan conversion project')
def fill(col):c.setFillColor(HexColor(col))
def rect(x,y,w,h,col):fill(col);c.rect(x,y,w,h,fill=1,stroke=0)
def txt(s,x,y,size=11,font='Helvetica',col=ink):fill(col);c.setFont(font,size);c.drawString(x,y,s)
def right(s,x,y,size=10,font='Helvetica',col=ink):fill(col);c.setFont(font,size);c.drawRightString(x,y,s)
def para(s,y,x=M,w=BW,size=11,leading=15,col=ink):
 p=Paragraph(s,ParagraphStyle('p',fontName='Helvetica',fontSize=size,leading=leading,textColor=HexColor(col),spaceAfter=0));_,h=p.wrap(w,1000);p.drawOn(c,x,y-h);return y-h-11

def page(n,section,title):
 rect(0,0,W,H,paper);rect(0,H-12,W,12,blue);txt('LOCK N CHASE  /  ATARI 8-BIT',M,574,9,'Courier-Bold',blue);right(section,W-M,574,9,'Courier-Bold',blue)
 txt(title,M,535,25,'Helvetica-Bold');rect(M,519,BW,2,red);txt('INSTRUCTION MANUAL  |  V1.0',M,21,8,'Courier-Bold',muted);right(f'{n:02}',W-M,21,9,'Courier-Bold',blue)
 return 505

def head(s,y):txt(s,M,y-12,13,'Helvetica-Bold',blue);return y-23

def table(headers,rows,y,widths,rowh=24):
 x=M;rect(M,y-rowh,BW,rowh,blue)
 for h,w in zip(headers,widths):txt(h,x+7,y-rowh+8,9,'Helvetica-Bold','#FFFFFF');x+=w
 y-=rowh
 for i,row in enumerate(rows):
  rect(M,y-rowh,BW,rowh,'#E8E4DC' if i%2==0 else '#F3EDE0');x=M
  for j,(val,w) in enumerate(zip(row,widths)):
   txt(str(val),x+7,y-rowh+8,10,'Helvetica-Bold' if j==0 else 'Helvetica');x+=w
  y-=rowh
 return y-12
# Cover
rect(0,0,W,H,'#10162B');rect(0,590,W,22,gold);txt('ATARI  400 / 800 / XL / XE',M,568,12,'Courier-Bold',gold)
txt('LOCK',M,498,70,'Helvetica-Bold','#F8F2E5');txt("'N' CHASE",M,430,56,'Helvetica-Bold','#F8F2E5');rect(M,405,BW,3,red)
txt('RAID THE VAULT.  OUTSMART THE COPS.',M,383,11,'Courier-Bold',gold)
c.drawImage('manual_board.png',M,102,BW,BW*0.7,mask='auto');txt('Final game artwork  /  screen-memory reconstruction',M,87,8,'Helvetica', '#C0C9DF')
txt('INSTRUCTION MANUAL',M,51,18,'Helvetica-Bold','#F8F2E5');right('V1.0',W-M,51,13,'Courier-Bold',gold);txt('Unofficial fan conversion  |  November 2026',M,29,9,'Helvetica','#C0C9DF');c.showPage()
# 2
y=page(2,'GETTING STARTED','Enter the vault')
y=para('You are the thief. Collect all <b>92 gold coins</b>, dodge four pursuing police officers and escape through either vault exit. Lock doors behind you to create breathing room. Keep collecting loot as the vaults get tougher.',y)
y=head('Load the game',y);y=para('<b>XEX:</b> boot with an executable loader or Atari DOS-compatible loader; on XL/XE, disable BASIC if needed. In Altirra, open the XEX directly. <b>Cartridge:</b> insert or mount the standard 16 KB CAR image and cold boot. No DOS is needed for cartridge play.',y)
y=head('Title screen controls',y);y=table(['Control','Action'],[('START or fire','Start the game'),('SELECT','Cycle the four speeds'),('OPTION','Toggle 1 / 2 players')],y,[112,256],22)
y=head('During play',y);y=table(['Control','Action'],[('Joystick','Move or turn the thief'),('Fire','Close the last threshold crossed'),('START','Restart the match'),('OPTION','Return to title')],y,[112,256],22)
y=para('The silent demonstration starts after about ten seconds on the title screen. START or fire begins a real game. Demo scores do not affect the high score.',y,size=10,leading=13);assert y>38,y;c.showPage()
# 3
y=page(3,'THE MAZE','Make your escape')
c.drawImage('manual_gates.png',M,253,BW,BW*.7);txt('Example board: solid green automatic and red manual doors.',M,240,9,'Helvetica',muted)
y=227;y=para('<b>White wall markings</b> identify doorways. Cross a threshold, then press fire to close it behind you. Up to two manual red locks may be closed at once. A flashing lock warns that it will soon reopen; it still blocks movement.',y,size=10.5,leading=14)
y=para('<b>Green doors</b> close randomly at horizontal thresholds, for about two seconds. They block thief and police alike, do not use your manual lock allowance, and cannot replace a red lock.',y,size=10.5,leading=14)
y=para('The side tunnel alternates with each vault. Both thief and police can use it. When the last coin is collected, the two yellow exit gates open. Leave through either exit.',y,size=10.5,leading=14);assert y>38,y;c.showPage()
# 4
y=page(4,'STRATEGY','Outsmart the police')
y=para('You begin with five thieves. Red and green officers start on the left side of the vault; blue and yellow start on the right. The thief enters at the bottom. Use the two-second head start to reach a useful corridor. Later vaults give you three seconds on entry.',y)
y=head('Trap them!',y);y=para('Close a manual red door through an officer to immobilize him until the lock opens. More than one officer can be caught in the same lock. This tactic alone earns no points.',y)
y=para('Close two doors around one of the four corner areas to earn a trapping bonus. Watch the reopening warning and move away before the officers are released.',y)
y=table(['Police trapped together','Bonus'],[('1','100'),('2','300'),('3','1,000'),('4','2,000')],y,[246,122],24)
y=head('Money buys time',y);y=para('The dollar sign appears in the centre enclosure. Collect it to stop the police for about three seconds. Stunned officers turn purple and can be passed safely. Red locks may temporarily share that purple colour due to the Atari palette.',y,size=10.5,leading=14)
y=para('If caught, lose one thief and restart at the bottom entrance, keeping collected coins and your score. The last loss ends your game.',y,size=10.5,leading=14);assert y>38,y;c.showPage()
# 5
y=page(5,'SCORING','Collect the loot')
y=para('Each gold coin is worth <b>20 points</b>. Money bags and treasures appear after collecting the following numbers of coins; grab them before they disappear.',y,size=10.5,leading=14)
y=table(['Coins collected','Bonus'],[('20 / 45 / 65 / 85','Money bag'),('30 / 50 / 80','Treasure'),('92','Both exits open')],y,[160,208],21)
y=para('Money bags are worth 500, 1,000, 2,000 and 4,000 points in collection order within each vault. Treasures appear directly below the money location, in the next uninterrupted horizontal corridor.',y,size=10.5,leading=14)
y=head('The ten vault treasures',y)
names=['Hat','Crown','Briefcase','Phone','Clock','Camera','Glasses','Lamp','Key','Heart'];vals=[200,300,500,100,800,1000,2000,400,3000,5000]
for i,(name,v) in enumerate(zip(names,vals)):
 x=M+(i%2)*(BW/2); yy=y-(i//2)*34;rect(x,yy-29,BW/2-5,29,'#E8E4DC');c.drawImage(f'treasure_{i+1}.png',x+5,yy-25,22,22);txt(f'{i+1}. {name}',x+33,yy-12,10,'Helvetica-Bold');right(f'{v:,}',x+BW/2-12,yy-24,10,'Helvetica')
y-=5*34+7
y=para('The right edge stacks vault icons as you progress. After vault 10, the heart vault repeats indefinitely. Your current vault icon appears even before collecting its treasure.',y,size=10,leading=13);assert y>38,y;c.showPage()
# 6
y=page(6,'SPEED & PLAYERS','Choose your challenge')
y=para('The coloured indicator in the upper-right corner shows the current speed. The green setting is the default. Police speed also varies by vault; it does not rise uniformly.',y)
y=table(['Speed','Red lock','Warning starts','Loot visible'],[('1 Blue','25 sec','15 sec','12 sec'),('2 Green','21 sec','13 sec','10 sec'),('3 Red','17 sec','10 sec','8 sec'),('4 White','13 sec','5 sec','6 sec')],y,[94,86,100,88],24)
y=head('Scoring milestones',y);y=table(['Points','Event'],[('20,000','One extra thief; police whistle'),('100,000','Whistle; speed 4 for that player'),('300,000','Displayed score rolls over')],y,[100,268],23)
y=para('Rollover counts are retained internally for score comparisons. The high score is kept in memory until a fresh boot; there is no disk save.',y,size=10.5,leading=14)
y=head('Two-player games',y);y=para('Players take turns after capture, with separate coins, vaults, lives, score and gate states. Either joystick can be used by either player. Player 1 is red on the left; Player 2 is blue on the right. High score is green at centre. Play continues until both players are out of thieves.',y,size=10.5,leading=14);assert y>38,y;c.showPage()
# 7
y=page(7,'REFERENCE','About this edition')
y=head('System requirements',y);y=para('Atari 8-bit computer with ANTIC, GTIA, one POKEY and 48 KB RAM recommended. The XEX was confirmed by the project tester on an Atari 800 configuration with OS-B and 48 KB. XL/XE and PAL/NTSC are targets. No VBXE, U1MB or stereo POKEY required. The cartridge uses a standard 16 KB mapper; 32 KB RAM is a theoretical minimum, not a confirmed configuration.',y,size=10.5,leading=14)
y=head('About the conversion',y);y=para('A 6502 assembly recreation inspired by the Intellivision edition, with Atari-native graphics, hardware sprites, raster colours and POKEY sound. This is a fan conversion, not an official release or a byte-for-byte port. Timing, AI, palette and artwork are adapted to Atari hardware.',y,size=10.5,leading=14)
y=head('Credits',y);y=para('<b>Original game:</b> Data East; original Intellivision edition by Mattel Electronics. <b>Atari project:</b> project owner, direction, reference captures, audio references and extensive playtesting; ChatGPT, assembly development, build tools, testing and documentation assistance.',y,size=10.5,leading=14)
y=para('<b>Behavioural reference:</b> Dale Hoffman, <i>Intellivision Lock n Chase Text Game Instructions and Strategy Guide</i>, v1.0, July 12, 2024; original Intellivision instruction manual; gameplay captures and audio supplied during development.',y,size=10,leading=13)
y=para('All original names, marks, music and game designs remain the property of their respective rights holders. No affiliation or endorsement is implied. Public distribution requires appropriate rights clearance.',y,size=9.5,leading=13,col=muted);assert y>38,y;c.showPage()
# Back cover / quick-reference card
rect(0,0,W,H,'#10162B');rect(0,H-22,W,22,gold)
txt('QUICK REFERENCE',M,540,25,'Helvetica-Bold','#F8F2E5')
y=510
for title,desc in [('MOVE','Joystick'),('LOCK','Fire after crossing a doorway'),('SPEED','SELECT on title screen'),('PLAYERS','OPTION on title screen'),('RESTART','START during play'),('TITLE','OPTION during play')]:
 txt(title,M,y,11,'Courier-Bold',gold);txt(desc,M+99,y,11,'Helvetica','#F8F2E5');y-=30
rect(M,y-8,BW,2,red);y-=32
y=para('92 coins. Two red locks. Four cops. Five thieves. One way out? Actually, two.',y,size=16,leading=22,col='#F8F2E5')
c.drawImage('manual_board.png',M,63,BW,160);txt('ATARI 8-BIT  /  V1.0  /  UNOFFICIAL FAN CONVERSION',M,32,8,'Courier-Bold',gold);c.showPage()
c.save()
