"""Pack the 1k Poly Haven material downloads in the directory given on the command line."""
from PIL import Image
import sys
from pathlib import Path
from PIL.ImageOps import mirror, flip
out=Path('assets/textures/streets')
out.mkdir(exist_ok=True)
for layer in ('Diffuse','arm','nor_gl'):
 atlas=Image.new('RGB',(2048,1024))
 for i,name in enumerate('brick_wall_001 concrete_block_wall brushed_concrete granite_tile rusted_shutter anti_skid_tiles'.split()):
  tile=Image.open(Path(sys.argv[1])/(name+layer+'.jpg')).convert('RGB').resize((496,496),Image.Resampling.LANCZOS)
  x,y=(i%4)*512+8,(i//4)*512+8
  for dx in (-496,0,496):
   for dy in (-496,0,496):
    a,b=max(0,-dx-8),max(0,-dy-8)
    atlas.paste(tile.crop((a,b,min(496,504-dx),min(496,504-dy))),(x+dx+a,y+dy+b))
 atlas.save(out/(layer+'.jpg'),quality=92,subsampling=0)
