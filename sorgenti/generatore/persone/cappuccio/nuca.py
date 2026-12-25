# nuca e capelli che sotto il cappuccio mancano: vengono dal garzone (stessa maglia di partenza, stessa pelle), portati sulla testa dell'eroe
import numpy as np, json, sys, os; QUI=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x',QUI+'/../../../web','']
src=open(QUI+'/estrai.py').read(); exec(src[:src.index("v,I=liv(")]); from scipy.spatial import cKDTree; from scipy.interpolate import RBFInterpolator; from vedi import tavola
E_,Ie=liv('eroe',0)
def prova(nome,vedi=None):
    G_,Ig=liv(nome,0); Pe,Pg=E_['p'][:,:3]/16000,G_['p'][:,:3]/16000; te,tg=E_['n'][:,3],G_['n'][:,3]; ue,ug=E_['u']/65535.,G_['u']/65535.
    a=np.where((te==0)&(Pe[:,1]>1.45))[0]; b=np.where((tg==0)&(Pg[:,1]>1.33))[0]; dd,k=cKDTree(ue[a]).query(ug[b]); ok=dd<.0025; X,Y=Pg[b][ok],Pe[a[k]][ok]; rng=np.random.default_rng(1); s=rng.permutation(len(X))[:900]
    f=RBFInterpolator(X[s],Y[s]-X[s],kernel='thin_plate_spline',smoothing=2e-3,degree=1); r=np.linalg.norm(X+f(X)-Y,axis=1); print(nome,'coppie',ok.sum(),'scarto mm',np.percentile(r*1000,[50,95]).round(2)); return G_,Ig,Pg,tg,f
if __name__=='__main__':
    for n in ('garzone','popolano','artigiano','marinaio','camallo','contadino'):
        try: G_,Ig,Pg,tg,f=prova(n)
        except Exception as e: print(n,e); continue
        q=Pg+f(Pg)*1; sel=lambda t,y:Ig[(tg[Ig[:,0]]==t)&(q[Ig].mean(1)[:,1]>y)]; te=E_['n'][:,3]; ly=(E_['p'][:,3]>>8)+128; Pe=E_['p'][:,:3]/16000
        tavola([(Pe,Ie[te[Ie[:,0]]==0],(150,180,220)),(Pe,Ie[(te[Ie[:,0]]==5)&(ly[Ie[:,0]]==255)],(120,60,60)),(q,sel(0,1.40),(120,220,140)),(q,sel(2,1.4),(40,60,90))],f'nuca_{n}.jpg',s=900,px=400)
