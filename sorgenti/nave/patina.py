"""Atlante PBR in metri per la carena. Spazio del generatore: Y verticale."""
import bpy as b
import numpy as np
from math import pi
from pathlib import Path

def texture(folder):
    rng=np.random.default_rng(1525)
    w,h=4096,1024
    x=np.arange(w,dtype='f')[None,:]*36/w
    y=np.arange(h,dtype='f')[:,None]*9/h-3.5
    def noise(sx,sy):
        ix=x/sx; iy=(y+3.5)/sy
        i=ix.astype('i'); j=iy.astype('i')
        u=ix-i;v=iy-j
        u=u*u*(3-2*u);v=v*v*(3-2*v)
        a=rng.random((j.max()+2,i.max()+2),dtype='f')
        return ((1-v)*((1-u)*a[j,i]+u*a[j,i+1])+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])).astype('f')
    sat=lambda a:np.clip(a,0,1)
    def read(name):
        img=b.data.images.load(str(folder/('wood_'+name+'.jpg')),check_existing=True)
        if name!='diff':img.colorspace_settings.name='Non-Color'
        W,H=img.size
        pixels=np.empty(W*H*4,'f');img.pixels.foreach_get(pixels)
        return pixels.reshape(H,W,4)[((x/4.2%1)*H).astype(int),(((y+3.5)/2.4%1)*W).astype(int),:3]
    def save(name,c):
        img=b.data.images.new('Carena_'+name,width=w,height=h,alpha=False)
        if name!='diff':img.colorspace_settings.name='Non-Color'
        a=np.ones((h,w,4),'f');a[:,:,:3]=sat(c)
        img.pixels.foreach_set(a.ravel());img.update()
        img.file_format='PNG'
        img.pack()
        return img
    grain=noise(.014,.012)
    islands=.38*noise(.51,.28)+.28*noise(.146,.09)+.22*noise(.047,.031)+.12*grain
    drip=noise(.032,.72)*.44+noise(.14,1.3)*.56
    line=y+.25*(noise(1.7,.67)-.5)+.22*(islands-.5)+.055*(grain-.5)
    wet=sat((.64-line+.49*(drip-.5))/.63)
    weed=sat((.48-line+(islands-.5)*1.6)*7)*sat((islands-.36)*5)
    salt=sat(1-abs(line-.48-(drip-.5)*.51)*5.1)*sat((grain+islands-.91)*3)
    scratches=sat((noise(.51,.012)-.76)*6)*noise(1.2,.11)
    bleach=sat((noise(.8,.34)+drip-1.05)*1.45)
    rgb=read('diff')*np.array([.92,.88,.84],dtype='f')
    rgb*=((.84+grain*.22)*(1-.48*wet)*(1-.28*drip))[...,None]
    def tint(color,m):
        rgb[:]=rgb*(1-m[...,None])+np.array(color,dtype='f')*m[...,None]
    tint([.26,.19,.122],.3*bleach+.34*scratches)
    tint([.045,.102,.017],weed*.95)
    tint([.15,.235,.047],weed*sat((grain+islands-1.05)*2.1)*.84)
    tint([.45,.38,.26],salt*.39)
    rough=sat(read('arm')[:,:,1]*.64+.29+.15*salt-.36*wet+.08*weed)
    # Normale tangente: gli assi della vecchia UV legno sono invertiti.
    normal=read('nor')[:,:,[1,0,2]]*2-1
    dy,dx=np.gradient(.21*weed+.13*salt+.09*scratches+.12*grain)
    normal[:,:,0]=normal[:,:,0]*.63-dx
    normal[:,:,1]=normal[:,:,1]*.63-dy
    normal/=np.maximum(1e-6,np.linalg.norm(normal,axis=2,keepdims=True))
    return save('diff',rgb),save('nor',.5+.5*normal),save('arm',np.stack([np.ones_like(rough),rough,np.zeros_like(rough)],axis=2))

def carena(p,uv):
    x,y,z=p.transpose(2,0,1)
    # Fasciame fino al capodibanda, specchio e timone.
    low=(abs(uv[:,:,1]).min(axis=1)>21)|((x.max(axis=1)<-13.45)&(y.min(axis=1)<3.3))
    rear=(np.ptp(x,axis=1)<.001)&(x.mean(axis=1)<-13.48)
    u=np.where(rear[:,None],31.8+z,14.95+x)
    return low,np.stack([u/36,(y+3.5)/9],axis=2)

def denti(b,root,p,n,detail):
    """Piccole colonie di balani sulle facce immerse o lambite dalle onde."""
    rng=np.random.default_rng(83)
    verts=[];faces=[];shades=[]
    good=np.flatnonzero((abs(p[:,:,1].mean(axis=1)-.04)<.34)&(abs(n[:,:,2].mean(axis=1))>.72))
    for idx in rng.choice(good,min(86,len(good)),replace=False):
        a,b1,c=p[idx]
        norm=n[idx].mean(axis=0);norm/=np.linalg.norm(norm)
        if norm[2]*(a[2]+b1[2]+c[2])<0:norm=-norm
        U=b1-a;U/=np.linalg.norm(U);V=np.cross(norm,U)
        center=rng.dirichlet([2,2,2])
        for j in range(rng.integers(3,10)):
            weights=center+rng.normal(0,.14,3);weights=np.maximum(.02,weights);weights/=weights.sum()
            pos=weights@p[idx]
            if pos[1]>.33 or pos[1]<-.43:continue
            r=rng.uniform(.012,.043)
            start=len(verts)
            for s,height in ((1,-.12),(.63,.75),(.29,.64)):
                for t in np.arange(6)*pi/3:
                    q=pos+r*(height*norm+s*rng.uniform(.84,1.16)*(np.cos(t)*U+np.sin(t)*V))
                    verts.append((q[0],-q[2],q[1]))
            tone=int(rng.integers(2))
            for l in (start,start+6):
                for i in range(6):
                    k=l+(i+1)%6;faces.append((l+i,k,k+6,l+i+6));shades.append(tone)
            faces.append(tuple(range(start+12,start+18)));shades.append(2)
    mesh=b.data.meshes.new('Balani')
    mesh.from_pydata(verts,[],faces);mesh.update()
    ob=b.data.objects.new('Balani',mesh);b.context.collection.objects.link(ob);ob.parent=root
    for i,c in enumerate([(.38,.31,.2),(.18,.16,.104),(.034,.025,.013)]):
        mesh.materials.append(detail('Conchiglia'+str(i),c,.87))
    mesh.polygons.foreach_set('material_index',np.array(shades,dtype='i'))
