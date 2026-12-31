from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
rng=np.random.default_rng(23)
im=Image.new("RGB",(2048,2048),"#333534")
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def T(d,x,y,t,s,c,a="lt"):d.text((x,y),t,font=ImageFont.truetype(F,s),fill=c,anchor=a)
def cycle(d,x,y,s,frame,w):
    for k in(0,1.55):
        d.ellipse((x+(k-.5)*s,y-.5*s,x+(k+.5)*s,y+.5*s),outline="#23261f",width=w)
        for i in range(8):
            a=i*np.pi/8;d.line((x+k*s-np.cos(a)*s*.45,y-np.sin(a)*s*.45,x+k*s+np.cos(a)*s*.45,y+np.sin(a)*s*.45),fill="#5b5f4a",width=max(1,w//6))
    P=lambda a,b:(x+a*s,y-b*s)
    for a,b in(((0,0),(.5,.75)),((.5,.75),(1.25,.8)),((.5,.75),(.7,0)),((.7,0),(1.25,.8)),((0,0),(.7,0)),((1.2,1.),(1.55,0))):d.line((*P(*a),*P(*b)),fill=frame,width=w)
    d.line((*P(.45,1.),*P(.5,.75)),fill="#222",width=w//2);d.line((*P(.3,1.),*P(.65,1.)),fill="#222",width=w);d.line((*P(1.05,1.05),*P(1.35,1.1)),fill="#222",width=w)
# left column (1024 wide, whole height): the tall yellow hoarding; right column: the bills on the side wall
h=Image.new("RGB",(700,2048),"#f0cf25");d=ImageDraw.Draw(h)
l=Image.new("RGBA",(640,150));q=ImageDraw.Draw(l);q.rounded_rectangle((0,20,640,140),18,fill="#3b3a38");q.polygon([(120,30),(170,0),(260,30)],fill="#3b3a38")
for i in range(11):q.line((45+i*50,112,60+i*50,48),fill="#a9a797",width=9);q.line((60+i*50,48,78+i*50,100),fill="#a9a797",width=7)      # lettering can't be read in the photograph
l=l.rotate(38,expand=True);h.paste(l,(80,190),l)
for y in(640,900,1160):d.rectangle((455,y-105,670,y+105),fill="#eceadd");cycle(d,515,y+40,70,"#8f8c30",10)
d.ellipse((40,700,430,1500),fill="#f3efd0");d.ellipse((60,730,430,1490),fill="#6cc04a");d.ellipse((120,1330,330,1470),fill="#e9b52a")
for x,y,rx,ry in((130,1190,62,170),(320,1230,88,215)):
    d.ellipse((x-rx,y-ry,x+rx,y+ry),outline="#25241f",width=24)
    for a in range(6):b=a*np.pi/6;d.line((x-np.cos(b)*rx*.8,y-np.sin(b)*ry*.8,x+np.cos(b)*rx*.8,y+np.sin(b)*ry*.8),fill="#5b6a48",width=3)
for p,c,w in(((130,1190,215,1210),"#b9392c",20),((215,1210,180,985),"#b9392c",20),((215,1210,290,930),"#b9392c",28),((180,1000,285,935),"#b9392c",18),((290,930,320,1230),"#33312c",22),((290,930,275,760),"#33312c",16),((190,745,360,690),"#2b2a26",18),((180,985,172,900),"#2b2a26",14),((130,890,215,885),"#2b2a26",24)):d.line(p,fill=c,width=w)
d.rectangle((0,1560,700,2048),fill="#27231f");T(d,350,1650,"KASARAGOD",52,"#e9dcb8","mm");T(d,350,1740,"CYCLE COMPANY",66,"#f0cf25","mm");T(d,350,1830,"M.G. Road",40,"#e9dcb8","mm");cycle(d,300,1950,70,"#b9392c",9)
im.paste(h.resize((1024,2048)),(0,0))
C=["#7d3a2e","#2e4438","#c7b48b","#a78e3c","#34455c","#b9b3a2","#8a2f3c","#4f7467","#d0c9b4","#5d4a37","#c58f3a","#39393c"]
d=ImageDraw.Draw(im);k=0
for j in range(4):
    for i in range(4):
        x,y=1024+i*256,j*512;c=C[k%len(C)];d.rectangle((x,y,x+255,y+511),fill=c);e=C[(k*5+3)%len(C)]
        d.rectangle((x+18,y+24,x+238,y+110+(k%3)*60),fill=e)
        if k%4==1:d.ellipse((x+60,y+200,x+200,y+340),fill="#d9cfae");T(d,x+128,y+270,"25",90,"#8c2a22","mm")
        else:
            for q in range(3+k%3):d.rectangle((x+24,y+290+q*44,x+130+(k*37+q*51)%100,y+306+q*44),fill="#d8d0ba")
        k+=1
def noise(h,w):return np.asarray(Image.fromarray(rng.standard_normal((h,w)).astype("f")).resize((2048,2048)))[:,:,None]
A0=np.array(im,float);a=A0*(.9+noise(80,70)*.05+noise(2048,2048)*.03);a[:,:1024]=A0[:,:1024]*(.95+noise(6,5)[:,:1024]*.02);a[:,1024:]=a[:,1024:]*.66+18+np.clip(noise(30,26)[:,1024:]-.6,0,2)*55
Image.fromarray(a.clip(0,255).astype("uint8")).save("boards.jpg",quality=93)
g=noise(2048,2048)*7+noise(270,310)*7+noise(53,85)*8+noise(10,19)*9
def save(n,rgb,x):Image.fromarray((x*np.array(rgb)/255).clip(0,255).astype("uint8")).resize((1024,1024)).save("/tmp/"+n+".jpg",quality=91)
# old cement: black mould running down from the top edges, pale worn patches
mould=np.clip(noise(4,40)*.4+noise(9,14)*.55+noise(40,60)*.22,0,1.4)
save("t-cement",(178,172,160),235+g*1.2-mould*62);save("t-slab",(150,145,134),225+g-mould*75);save("t-floor",(168,140,124),225+g)
r=noise(5,9)*.6+noise(20,30)*.25;save("t-rust",(168,92,66),205+g+r*30);Image.fromarray(np.uint8(np.clip(np.where(r>1.1,1,0)*0+np.array((150,88,66))*(1+r*.2)+g*.5,0,255))).resize((1024,1024)).save("/tmp/t-rust.jpg",quality=91)
save("t-white",(228,226,216),238+g*.7-np.clip(noise(9,60)-.7,0,2)*42);save("t-green",(96,160,134),238+g-np.clip(noise(30,40)-.5,0,2)*38);save("t-brick",(176,88,58),225+g*1.6);save("t-board",(128,100,72),215+g*1.8+noise(90,3)*18)
