"""Photo, Blender render and in-game view side by side for each reference photograph."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[3]/'runs/kasaragod/reconstruction';F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',30)
for name,ks in dict(malabar=['malabar-1'],outfit=['outfit-2','outfit-1'],bismi=['bismi-2','bismi-1'],krishna=['krishna-1','krishna-3'],sbi=['sbi-1'],cycle=['cycle-1','cycle-3'],reflex=['reflex-1','reflex-2']).items():
    o=Image.new('RGB',(2400,600*len(ks)));d=ImageDraw.Draw(o)
    for i,k in enumerate(ks):
        a=Image.open(R/f'reports/{k}-side-by-side.jpg');w=a.width//2
        for j,(t,m) in enumerate((('Street photo',a.crop((0,0,w,a.height))),('Blender model',a.crop((w,0,2*w,a.height))),('Inside the game',Image.open(R/f'game/{k}.png').convert('RGB')))):
            o.paste(m.resize((800,600)),(j*800,i*600))
            if j==2:d.rectangle((j*800,i*600,j*800+250,i*600+40),fill=(20,20,20));d.text((j*800+8,i*600+5),t,font=F,fill='white')
    o.save(R/f'{name}-photo-blender-game.jpg',quality=88)
