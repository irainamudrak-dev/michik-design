"""Примерка логотипа «Мичик» на цветных флаконах. python3 make_mockup.py фото.jpg"""
import sys, math, pathlib
import numpy as np
from PIL import Image, ImageOps, ImageFilter
HERE=pathlib.Path(__file__).parent
L=Image.open(HERE/"logo-michik-beliy.png").convert("RGBA").getchannel("A")
def trim(i): return i.crop(i.point(lambda v:255*(v>20)).getbbox())
icon=trim(L.crop((0,0,240,L.height))); word=trim(L.crop((240,0,L.width,L.height)))
# знак над словом: на узкой грани так логотип крупнее и читается
W=word.width; iw=int(W*.40); icon=icon.resize((iw,round(icon.height*iw/icon.width)),Image.LANCZOS)
gap=int(W*.11); M=Image.new("L",(W,icon.height+gap+word.height),0)
M.paste(icon,((W-iw)//2,0)); M.paste(word,(0,icon.height+gap))
ph=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB"); k=ph.width/1932
OX,OY=515,1159                      # начало координат осей на фото шириной 1932 px
DARK=(52,38,36); WHITE=(255,250,246)
# ось передней грани: верх, низ; цвет
B=[((123,235),(108,755),DARK),((327,215),(299,740),DARK),((532,225),(487,750),WHITE),((731,230),(673,765),DARK)]
WID=112; POS=.44; S=4
A=np.asarray(ph).astype(float)/255; out=A.copy()
gray=np.asarray(ph.convert("L").filter(ImageFilter.GaussianBlur(2*k))).astype(float)/255
for t,b,c in B:
    cx=(OX+t[0]+(b[0]-t[0])*POS)*k; cy=(OY+t[1]+(b[1]-t[1])*POS)*k
    a=math.atan2(b[0]-t[0],b[1]-t[1]); s=M.width/(WID*k)     # px логотипа на px фото
    R=int(WID*k); x0,y0=int(cx)-R,int(cy)-R; n=2*R
    ca,sa=math.cos(a),math.sin(a); q=s/S
    dx,dy=(x0-cx)*s,(y0-cy)*s
    m=M.transform((n*S,n*S),Image.AFFINE,(q*ca,-q*sa,dx*ca-dy*sa+M.width/2,q*sa,q*ca,dx*sa+dy*ca+M.height/2),Image.BICUBIC)
    m=m.resize((n,n),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.5*k))
    al=np.asarray(m).astype(float)[...,None]/255*.95
    sl=np.s_[y0:y0+n,x0:x0+n]; g=gray[sl]; ref=np.median(g[al[...,0]>.5])
    shade=np.clip(g/ref,.8,1.2)[...,None]
    out[sl]=A[sl]*(1-al)+np.clip(np.array(c)/255*shade,0,1)*al
im=Image.fromarray((np.clip(out,0,1)*255).round().astype("uint8")); im.save(HERE/"flakony-michik.jpg",quality=95,subsampling=0)
if len(sys.argv)>2: im.crop([int(v*k) for v in(515,1159,1391,1970)]).save(sys.argv[2])
