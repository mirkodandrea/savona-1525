# colori e rilievi della sporta: ritagli delle texture gia' in uso (tela, cuoio, ferro, legno), solo accostati e tinti in modo uniforme
from PIL import Image
import numpy as np
import os; W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','web','tex','')
def ap(f,m='RGB'): return Image.open(W+f).convert(m)
def tinta(a,k): return Image.fromarray((np.asarray(a).astype(float)*np.array(k)).clip(0,255).astype('uint8'))
def comp(tela,cuoio,ferro,legno,out,q=92):
    s=Image.new('RGB',(1024,1024)); s.paste(tela.crop((0,128,1024,896)),(0,0)); s.paste(cuoio.resize((640,640)).crop((0,0,640,256)),(0,768)); s.paste(ferro.resize((192,192)).resize((192,256)),(640,768)); s.paste(legno.crop((0,300,192,556)),(832,768)); s.save(out,quality=q)
comp(tinta(ap('tela_diff.webp'),(.76,.66,.50)),tinta(ap('i_cuoio_diff.webp'),(.62,.60,.62)),tinta(ap('i_ferro_diff.webp'),(1.5,1.45,1.4)),tinta(ap('i_pertica_diff.webp'),(.62,.50,.38)),'colore.jpg')
comp(ap('tela_nor.jpg'),ap('i_cuoio_nor.jpg'),ap('i_ferro_nor.jpg'),ap('i_pertica_nor.jpg'),'normali.jpg',95)
u=lambda r,g,b:Image.new('RGB',(1024,1024),(r,g,b)); lana=ap('i_lana_arm.webp').resize((1024,1024)); comp(tinta(lana,(1,.95,0)),ap('i_cuoio_arm.webp'),ap('i_ferro_arm.webp'),u(255,190,0),'arm.jpg')
