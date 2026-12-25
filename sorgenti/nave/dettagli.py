import numpy as np
from math import sin,cos,pi,exp
# Coordinate del generatore, y verticale. Ferzi, bordi rinforzati e pieghe sotto tensione.
def canvas():
    P=[]; C=[]; UV=[]
    rng=np.random.default_rng(1525)
    for x,y,w,h,depth,count in [(1.65,17.5,15.5,12,3.2,21),(10.2,13,9.5,6.5,1.9,13),(-9.6,12.5,14.4,8.928,1.9,19)]:
        def point(u,v):
            e=sin(pi*v)
            hem=sin(pi*u)
            d=min(u,1-u)
            ripple=.045*sin(2*pi*u*count+v*1.7)*e+.028*sin(48*u+6*v)*e
            fold=.135*sin(64*(d+.31*v))*exp(-5*d)*e+.056*sin(73*u+3*v)*v**6
            if x<0:
                a=np.array([x+cos(.72)*w*.47,y-sin(.72)*w*.47,.25])
                b=a+np.array([-cos(.72)*w,sin(.72)*w,0])
                t=a+[-w*.70,-.25,1.3]
                return (a+(b-a)*u)*(1-v)+v*t+[0,.22*v*hem,(depth*hem*e+ripple+fold)*(1-v**4)]
            return (x+depth*sin(pi*v**.8)*(.35+.65*hem)+ripple+fold,
                    y-h*v+.56*hem*v**4+.07*sin(33*u)*hem*v**8,
                    w*.95*(1+.06*v)*(u-.5)*(1-.045*e))
        U=[(k+a)/count for k in range(count) for a in [0,.038,.29,.6,.96]]+[1.]
        V=[0,.006]+list(np.arange(1,24)/24)+[.986,.995] + ([1.] if x>0 else [])
        grid=np.array([[point(u,v) for v in V] for u in U])
        tones=rng.uniform(.91,1.04,count)
        for i in range(len(U)-1):
            for j in range(len(V)-1):
                u=U[i];v=V[j]
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                for ids in (q[:3],[q[0],q[2],q[3]]):
                    P.append([grid[a,z] for a,z in ids])
                    UV.append([(U[a]*w,V[z]*h) for a,z in ids])
                    tone=tones[i//5]*(.72 if i%5==0 or j in (0,len(V)-2) else 1)
                    tone*=1-.14*v**6-.17*exp(-16*min(u,1-u))+.023*sin(38*u+19*v)
                    C.append(np.array([.99,.936,.826])*tone)
    p=np.asarray(P)
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    n/=np.maximum(1e-12,np.linalg.norm(n,axis=1,keepdims=True))
    return p,np.repeat(n[:,None],3,1),np.asarray(UV),np.asarray(C)

def fittings(b,root,detail):
    # Accorpa i particolari per materiale per limitare le draw call.
    parts={}
    def rod(a,z,r,m='Canapa',end=None,N=6):
        verts,faces=parts.setdefault(m,([],[]))
        a=np.array(a);z=np.array(z)
        v=z-a;v=v/np.linalg.norm(v)
        h=np.cross(v,np.eye(3)[np.argmin(abs(v))]);h/=np.linalg.norm(h)
        j=np.cross(v,h);k=len(verts)
        for p,w in [(a,r),(z,r if end is None else end)]:
            for t in range(N):
                angle=t*2*pi/N
                verts.append(p+w*(h*cos(angle)+j*sin(angle)))
        for t in range(N):
            l=k+(t+1)%N
            faces.append((k+t,l,l+N,k+t+N))
        faces.extend([tuple(reversed(range(k,k+N))),tuple(range(k+N,k+2*N))])
    def rope(a,z,sag=.08,r=.019):
        pts=[np.array(a)*(1-t)+np.array(z)*t-[0,0,sag*4*t*(1-t)] for t in np.linspace(0,1,9)]
        for p,q in zip(pts,pts[1:]):rod(p,q,r,N=4)
    for s in (-1,1):
        for x,y,w,z,target in [(1.45,17.5,7.53,22.6,-7.3),(10,13,4.55,16.3,1.1)]:
            a=(x,s*w,y)
            block=(x-.12,s*(w-.12),y-.23)
            rod(a,block,.058)
            rod(block,np.array(block)-[0,0,.24],.095,'Noce',.072,9)
            rope(block,(target,s*2.9,6.8 if x<2 else 3.2),.27)
            rope((x,s*(w-.28),y),(x-.4,s*.25,z),.045)
            for i in np.arange(.38,w,.58):
                rod((x-.04,s*i,y+.12),(x+.21,s*i,y-.13),.022)
        rope((-13.7,2.4*s,8.84),(-9.6,0,14.9),.09,.033)
        rope((-9.6,.1*s,15.36),(1,.2*s,21.3),.15)
        rope((1,.12*s,24.5),(9.6,.16*s,17.4),.18)
        rope((9.6,.18*s,16),(19.9,.15*s,9.63),.14)
        # Mensole, spinotti e ferramenta
        for y in (.45,1.34,2.18):
            rod((-13.65,s*y,4.87),(-14.59,s*y,5.91),.104,'Noce',.14,4)
        for y in (.32,1.32,2.38,2.88):
            rod((-13.66,s*y,3.45),(-13.66,s*y,5.91),.07,'Noce',N=4)
            for z in np.arange(3.65,5.81,.42):
                rod((-13.72,s*y,z),(-13.76,s*y,z),.029,'Bronzo')
        for z in np.arange(3.52,5.84,.215):
            rod((-13.607,0,z),(-13.607,s*2.99,z),.015,'Pece',N=4)
            rod((-13.6,3.005*s,z),(-5.52,3.005*s,z),.014,'Pece',N=4)
        for z in [3.65,5.73,6.18,7.8]:
            rod((-13.75 if z<6 else -13.94,0,z),(-13.75 if z<6 else -13.94,(3 if z<6 else 2.64)*s,z),.039,'Ocra')
        for y in np.arange(.2,2.5,.4):
            rod((-14.64,s*y,6.01),(-14.64,s*y,6.66),.039,'Noce',.021)
            rod((-14.64,s*y,6.22),(-14.64,s*y,6.4),.055,'Ocra',.03)
        for z in [1.12,2.04,2.87]:
            rod((-14.25,s*.11,z),(-13.36,s*.11,z),.064,'Pece')
    # Fanale sul coronamento
    for z,r in [(9.35,.245),(9.48,.29),(9.93,.32),(10.02,.29)]:
        rod((-14.5,0,z),(-14.5,0,z+.045),r,'Bronzo',N=12)
    for t in np.arange(8)*pi/4:
        rod((-14.5+.275*cos(t),.275*sin(t),9.44),(-14.5+.31*cos(t),.31*sin(t),9.97),.022,'Bronzo')
    rod((-14.5,0,10),(-14.5,0,10.36),.34,'Bronzo',.038,8)
    palette={'Noce':(.094,.043,.018),'Pece':(.018,.012,.008),'Canapa':(.133,.087,.042),'Bronzo':(.28,.155,.052),'Ocra':(.39,.21,.076)}
    for name,(verts,faces) in parts.items():
        mesh=b.data.meshes.new(name)
        mesh.from_pydata(verts,[],faces)
        mesh.update()
        ob=b.data.objects.new(name,mesh)
        b.context.collection.objects.link(ob)
        ob.parent=root
        mat=detail(name,palette[name],.46 if name=='Bronzo' else .78)
        if name=='Bronzo':mat.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.76
        mesh.materials.append(mat)
