"""The lighthouse's own boards, typed again from the photographs (facts only). -> tex/lh-signs.jpg"""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
O=Path(__file__).resolve().parent/'tex';F='/System/Library/Fonts/Supplemental/';fo=lambda n,s:ImageFont.truetype(F+n,s)
im=Image.new('RGB',(2048,2048),(40,40,40));D=ImageDraw.Draw(im);NB='Arial Narrow Bold.ttf';AB='Arial Bold.ttf'
def mid(t,x,y,f,c):D.text((x-D.textlength(t,font=f)/2,y),t,font=f,fill=c)
def frame(x,y,w,h,bg):D.rectangle((x,y,x+w,y+h),fill=(108,58,32));D.rectangle((x+7,y+7,x+w-7,y+h-7),fill=(140,82,46));D.rectangle((x+24,y+24,x+w-24,y+h-24),fill=bg)
frame(0,0,760,1240,(17,18,20));g=(212,180,96);D.ellipse((330,60,430,160),outline=g,width=5);D.polygon([(372,150),(376,85),(384,85),(388,150)],fill=g);mid('VYPIN LIGHTHOUSE',380,185,fo(NB,66),g);mid('(F 0698)',380,258,fo(NB,36),g)
for i,(a,b) in enumerate([('1. LOCATION',"9° 59.82' N  76° 13.34' E"),('2. ENERGY SOURCE','LOCAL MAINS 440 VOLTS'),('3. SPEED OF REVOLUTION','3 RPM'),('4. CHARACTER','FL (4) WHITE 20 SEC.'),('5. SIZE OF OPTIC','375 mm (THIRD ORDER)'),('6. NUMBER OF PANEL','4'),('7. OPTICAL AREA','4552 Sq Cm'),('8. ILLUMINANT','METAL HALIDE LAMP'),('9. BEAM INTENSITY','19,38,000 CANDELAS'),('10. GEOGRAPHICAL RANGE','18.70 Nm'),('11. LUMINOUS RANGE','27.00 Nm'),('12. LANTERN DIAMETER','2.40 m'),('13. HEIGHT OF TOWER','46.00 m'),('14. ELEVATION ABOVE MSL','49.00 m'),('15. COMMISSIONED','10.10.1979')]):D.text((50,330+i*57),a,font=fo(NB,30),fill=g);D.text((410,330+i*57),b,font=fo(NB,30),fill=g)
frame(780,0,620,900,(24,36,48));f=fo(NB,34);mid('LIGHTHOUSE',1090,70,fo(NB,62),g)
for i,t in enumerate(['VISITING TIME','10 AM TO 1 PM','2 PM TO 6 PM','','ENTRY FEES','ADULT   Rs. 20/-','CHILDREN   Rs. 10/-','','MONDAY HOLIDAY']):mid(t,1090,190+i*66,f,g)
D.rectangle((1420,0,2047,470),fill=(196,193,182));D.rectangle((1440,20,2027,450),outline=(90,88,80),width=4)
for i,(t,s) in enumerate([('GOVT OF INDIA',50),('MINISTRY OF SHIPPING AND TRANSPORT',29),('DEPT. OF LIGHTHOUSES AND LIGHTSHIPS',29),('COCHIN LIGHTHOUSE',52),('INAUGURATED ON',32),('15TH NOVEMBER 1979',40)]):mid(t,1733,45+i*64,fo(NB,s),(48,46,42))
D.rectangle((1420,490,2047,600),fill=(28,48,104));mid('स्वागत',1733,482,ImageFont.truetype('/System/Library/Fonts/Supplemental/DevanagariMT.ttc',44),'white');mid('WELCOME',1733,548,fo(AB,42),'white')
D.rectangle((1420,620,2047,730),fill=(190,30,32));mid('SECURITY NOTICE',1733,640,fo(AB,58),'white')
for i,c in enumerate([(255,140,40),(245,245,245),(20,130,50)]):D.rectangle((1420,750+i*70,1800,820+i*70),fill=c)
D.ellipse((1585,830,1635,880),outline=(20,30,120),width=4)
D.rectangle((1820,750,2047,960),fill=(214,208,190))
for i in range(7):D.line((1840,775+i*26,2025-(i%3)*30,775+i*26),fill=(80,80,80),width=6)
D.rectangle((780,980,2047,1240),fill=(214,212,230));f=fo('Arial Black.ttf',200);D.text((800,965),'I',font=f,fill=(40,120,190));[D.ellipse((x,1050,x+108,1158),fill=(40,150,200)) for x in(945,1047)];D.polygon([(957,1135),(1143,1135),(1050,1220)],fill=(40,150,200));D.text((1190,965),'INDIA',font=f,fill=(40,120,190))
D.rectangle((0,1260,1023,1700),fill=(26,62,140));mid('VYPIN LIGHTHOUSE',512,1290,fo(AB,92),'white')
im.crop((0,0,2048,1720)).save(O/'lh-signs.jpg',quality=90)
