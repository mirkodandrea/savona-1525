// Luce indiretta degli interni della cattedrale: sonde in griglia, componenti separate (cielo, sole x3, candele), armoniche L1
#include <cstdio>
#include <cmath>
#include <vector>
#include <algorithm>
#include <thread>
#include <atomic>
#include <random>
using namespace std;
struct V{float x,y,z;}; static V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};} static V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static V norm(V a){return a*(1/sqrtf(dot(a,a)+1e-20f));}
struct T{V a,e1,e2,n;float alb;int k;}; struct N{V lo,hi;int l,r,n;}; vector<T> t; vector<N> bv; vector<V> ce;
static float g(V v,int k){return k==0?v.x:k==1?v.y:v.z;}
int build(vector<int>&ix,int a,int b){ N n; n.lo={1e9,1e9,1e9}; n.hi={-1e9,-1e9,-1e9}; for(int i=a;i<b;i++){T&q=t[ix[i]]; for(V p:{q.a,q.a+q.e1,q.a+q.e2}){ n.lo={min(n.lo.x,p.x),min(n.lo.y,p.y),min(n.lo.z,p.z)}; n.hi={max(n.hi.x,p.x),max(n.hi.y,p.y),max(n.hi.z,p.z)}; }}
 int me=bv.size(); n.l=a; n.n=b-a; n.r=0; bv.push_back(n); if(b-a<=4) return me; V lo={1e9,1e9,1e9},hi={-1e9,-1e9,-1e9}; for(int i=a;i<b;i++){V p=ce[ix[i]]; lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)}; hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};} V d=hi-lo; int k=d.x>d.y?(d.x>d.z?0:2):(d.y>d.z?1:2); if(g(d,k)<1e-5) return me;
 // SAH a 16 fasce
 const int B=16; struct Q{V l,h;int c;} q[B]; for(auto&x:q){x.l={1e9,1e9,1e9};x.h={-1e9,-1e9,-1e9};x.c=0;} auto bi=[&](int i){return min(B-1,(int)((g(ce[i],k)-g(lo,k))/g(d,k)*B));}; auto gr=[](Q&x,V l,V h){x.l={min(x.l.x,l.x),min(x.l.y,l.y),min(x.l.z,l.z)};x.h={max(x.h.x,h.x),max(x.h.y,h.y),max(x.h.z,h.z)};}; auto ar=[](Q&x){V e=x.h-x.l; return x.c?e.x*e.y+e.y*e.z+e.z*e.x:0.f;};
 for(int i=a;i<b;i++){T&w=t[ix[i]];Q&x=q[bi(ix[i])];x.c++;for(V p:{w.a,w.a+w.e1,w.a+w.e2})gr(x,p,p);} float best=1e30;int s=-1; for(int c=1;c<B;c++){Q L=q[0],R=q[B-1];for(int j=1;j<c;j++){gr(L,q[j].l,q[j].h);L.c+=q[j].c;}for(int j=c;j<B-1;j++){gr(R,q[j].l,q[j].h);R.c+=q[j].c;}if(!L.c||!R.c)continue;float f=ar(L)*L.c+ar(R)*R.c;if(f<best){best=f;s=c;}} if(s<0) return me;
 int m=partition(ix.begin()+a,ix.begin()+b,[&](int i){return bi(i)<s;})-ix.begin(); int l=build(ix,a,m); int r=build(ix,m,b); bv[me].l=l; bv[me].r=r; bv[me].n=0; return me; }
vector<T> tt;
// volume d'aria interno, in coordinate (asse, quota, traverso): i nudi dei muri non hanno verso affidabile
static bool dentro(V q){ float b=fabsf(q.z); if(q.x<.95f||q.x>57.0f||q.y<-1.2f||q.y>17.6f) return false; if(q.y<.03f) return q.x>22.5f&&q.x<36.5f&&b<3.8f;
 if(b<4.32f&&q.y<15.2f+.42f*(4.7f-b)&&(q.x<53||hypotf(q.x-53,q.z)<3.95f)) return true; if(b<5.12f&&q.x>1&&q.x<43.3f&&q.y<8.5f) return true;
 if(b>5.08f&&b<9.08f&&q.x<47.4f&&q.y<8.6f+.36f*(9.6f-b)) return true;
 if(q.z>9&&q.y<7.1f&&fabsf(q.x-9.5f)<4.35f&&(q.z<14||hypotf(q.x-9.5f,q.z-14)<4.35f)) return true;
 if(q.z>9&&q.z<11.4f&&fabsf(q.x-23.5f)<1.95f&&q.y<5.5f) return true;
 float X=fabsf(q.x-23.5f),Z=fabsf(q.z-16.3f); return max(max(X,Z),(X+Z)*.7071f)<5.25f&&q.y<10.9f; }
struct H{float t;int i;bool back;};
static bool hit(V o,V d,float mx,H&h,bool any){ V iv={1/d.x,1/d.y,1/d.z}; int st[64],sp=0; st[sp++]=0; h.t=mx; h.i=-1; while(sp){ N&n=bv[st[--sp]]; float a=(n.lo.x-o.x)*iv.x,b=(n.hi.x-o.x)*iv.x,c=(n.lo.y-o.y)*iv.y,e=(n.hi.y-o.y)*iv.y,f=(n.lo.z-o.z)*iv.z,j=(n.hi.z-o.z)*iv.z; float t0=max(max(min(a,b),min(c,e)),min(f,j)),t1=min(min(max(a,b),max(c,e)),max(f,j)); if(t1<max(t0,0.f)||t0>h.t) continue;
  if(n.n){ for(int i=n.l;i<n.l+n.n;i++){T&q=tt[i]; if(any&&q.k) continue; V p=cross(d,q.e2); float D=dot(q.e1,p); if(fabsf(D)<1e-12f) continue; float id=1/D; V s=o-q.a; float u=dot(s,p)*id; if(u<0||u>1) continue; V w=cross(s,q.e1); float v=dot(d,w)*id; if(v<0||u+v>1) continue; float z=dot(q.e2,w)*id; if(z>1e-4f&&z<h.t){h.t=z;h.i=i;h.back=dot(q.n,d)>0; if(any) return true;} } } else { st[sp++]=n.l; st[sp++]=n.r; } } return h.i>=0; }
int main(int c,char**v){ FILE*f=fopen(v[1],"rb"); int nt,nc,nx,ny,nz,ns; float o[3],pa; fread(&nt,4,1,f); vector<float> b(nt*11); fread(b.data(),4,nt*11,f); fread(&nc,4,1,f); vector<float> C(nc*4); fread(C.data(),4,nc*4,f); int nd; fread(&nd,4,1,f); vector<float> S(nd*3); fread(S.data(),4,nd*3,f); fread(o,4,3,f); fread(&pa,4,1,f); fread(&nx,4,1,f); fread(&ny,4,1,f); fread(&nz,4,1,f); fread(&ns,4,1,f); fclose(f);
 t.resize(nt); ce.resize(nt); vector<int> ix(nt); for(int i=0;i<nt;i++){float*p=&b[i*11]; T&q=t[i]; q.a={p[0],p[1],p[2]}; V B={p[3],p[4],p[5]},D={p[6],p[7],p[8]}; q.e1=B-q.a; q.e2=D-q.a; q.n=norm(cross(q.e1,q.e2)); q.alb=p[9]; q.k=(int)p[10]; ce[i]=(q.a+B+D)*(1/3.f); ix[i]=i;} build(ix,0,nt); tt.resize(nt); for(int i=0;i<nt;i++) tt[i]=t[ix[i]];
 struct E{V p,n;float w;}; vector<int> ve; vector<float> ca; float At=0; for(int i=0;i<nt;i++) if(tt[i].k==1){ ve.push_back(i); V w=cross(tt[i].e1,tt[i].e2); At+=.5f*sqrtf(dot(w,w)); ca.push_back(At); } vector<vector<E>> mac(nd); vector<vector<float>> cm(nd); vector<float> Mt(nd,0.f);
 vector<V> sd(nd); for(int i=0;i<nd;i++) sd[i]={S[i*3],S[i*3+1],S[i*3+2]}; { mt19937 rg(5); uniform_real_distribution<float> U(0,1); for(int k=0;k<nd;k++){ for(size_t j=0;j<ve.size();j++){ T&w=tt[ve[j]]; float A=(ca[j]-(j?ca[j-1]:0)); for(int m=0;m<3;m++){ float a=sqrtf(U(rg)),b=U(rg); V p=w.a+w.e1*(a*(1-b))+w.e2*(a*b); H h; if(hit(p+sd[k]*.55f,sd[k],1e6,h,true)) continue; float cs=fabsf(dot(w.n,sd[k])); V d=sd[k]*-1; V q=p+d*.08f; if(!dentro(q+d*.6f)) continue; if(!hit(q,d,200,h,false)||tt[h.i].k) continue; V n=tt[h.i].n; if(dot(n,d)>0) n=n*-1; V x=q+d*h.t+n*.01f; float pw=A/3*cs*.42f*tt[h.i].alb/M_PI; mac[k].push_back({x,n,pw}); Mt[k]+=pw; cm[k].push_back(Mt[k]); } } printf("macchie di sole %d: %zu\n",k,mac[k].size()); } }
 const float LE=.27f; const int K=nd+2, KC=nd+1, KM=34; if(K>KM) return 2; vector<float> out((size_t)nx*ny*nz*K*4,0.f); vector<float> val(nx*ny*nz,0.f); atomic<int> job(0);
 auto vis=[&](V p,V d,float mx)->float{ H h; float T=1; if(hit(p,d,mx,h,true)) return 0; if(hit(p,d,mx,h,false)) T=.42f; return T; };
 auto lav=[&](int id){ mt19937 rg(id*7919+3); uniform_real_distribution<float> U(0,1); int s; while((s=job++)<nz*ny){ int z=s/ny,y=s%ny; for(int x=0;x<nx;x++){ size_t w=((size_t)z*ny+y)*nx+x; V p={o[0]+pa*x,o[1]+pa*y,o[2]+pa*z}; if(!dentro(p)) continue; float A[KM][4]={}; int back=0; float r0=U(rg);
   for(int i=0;i<ns;i++){ float cy=1-2*(i+.5f)/ns, ph=2*M_PI*fmodf(i*.61803399f+r0,1.f), sy=sqrtf(1-cy*cy); V d0={sy*cosf(ph),cy,sy*sinf(ph)},d=d0,q=p; float th=1; float L[KM]={}; for(int k=0;k<5;k++){ H h; bool ok=hit(q,d,1e6,h,false); if(ok&&tt[h.i].k) break; if(!ok){ L[0]+=th*(d.y>0?1.f:.22f); break; } if(k==0&&h.t<.45f) back++; T&g_=tt[h.i]; V n=h.back?g_.n*-1:g_.n; V x0=q+d*h.t+n*.004f; float al=g_.alb;
      bool in=dentro(x0); if(!in) for(int j=0;j<nd;j++){ float cs=dot(n,sd[j]); if(cs>0) L[1+j]+=th*al/M_PI*cs*vis(x0,sd[j],1e6); }
      if(in&&At>0){ float r=U(rg)*At; int j=lower_bound(ca.begin(),ca.end(),r)-ca.begin(); j=min<int>(j,ca.size()-1); T&w=tt[ve[j]]; float a=sqrtf(U(rg)),b=U(rg); V e=w.a+w.e1*(a*(1-b))+w.e2*(a*b)-x0; float D=dot(e,e),l=sqrtf(D),c1=dot(n,e)/l,c2=fabsf(dot(w.n,e))/l; H z2; if(c1>0&&!hit(x0,e*(1/l),l-.03f,z2,true)) L[0]+=min(2.f,th*al/(float)M_PI*LE*c1*c2/max(D,.2f)*At);
       for(int k2=0;k2<nd;k2++) if(mac[k2].size()){ float r=U(rg)*Mt[k2]; int j=min<int>(lower_bound(cm[k2].begin(),cm[k2].end(),r)-cm[k2].begin(),mac[k2].size()-1); E&m=mac[k2][j]; V e=m.p-x0; float D=dot(e,e),l=sqrtf(D),c1=dot(n,e)/l,c2=-dot(m.n,e)/l; H z2; if(c1>0&&c2>0&&!hit(x0,e*(1/l),l-.03f,z2,true)) L[1+k2]+=min(1.f,th*al/(float)M_PI*c1*c2/max(D,.3f)*Mt[k2]); } }
      if(nc){ int j=min(nc-1,(int)(U(rg)*nc)); V e={C[j*4]-x0.x,C[j*4+1]-x0.y,C[j*4+2]-x0.z}; float D=dot(e,e),l=sqrtf(D),cs=dot(n,e)/l; H z2; if(cs>0&&!hit(x0,e*(1/l),l-.12f,z2,true)) L[KC]+=min(2.f,th*al/(float)M_PI*cs*C[j*4+3]/max(D,.06f)*nc); }
      th*=al; if(th<.02f) break; float a=2*M_PI*U(rg),r=U(rg),sr=sqrtf(r); V t1=norm(fabsf(n.x)>.5f?cross(n,{0,1,0}):cross(n,{1,0,0})),t2=cross(n,t1); d=norm(t1*(sr*cosf(a))+t2*(sr*sinf(a))+n*sqrtf(1-r)); q=x0; }
     for(int k=0;k<K;k++){ float l=min(L[k],k==KC?4.f:8.f); A[k][0]+=l; A[k][1]+=l*d0.x; A[k][2]+=l*d0.y; A[k][3]+=l*d0.z; } }
   for(int k=0;k<K;k++) for(int j=0;j<4;j++) out[(w*K+k)*4+j]=A[k][j]/ns;
   auto agg=[&](int k,V e,float D,float Ee){ float l=sqrtf(D); float*q=&out[(w*K+k)*4]; q[0]+=Ee; q[1]+=Ee*e.x/l; q[2]+=Ee*e.y/l; q[3]+=Ee*e.z/l; };
   for(size_t j=0;j<ve.size();j++){ T&g_=tt[ve[j]]; float a=sqrtf(U(rg)),b=U(rg),A=ca[j]-(j?ca[j-1]:0); V e=g_.a+g_.e1*(a*(1-b))+g_.e2*(a*b)-p; float D=dot(e,e),l=sqrtf(D); H h; if(hit(p,e*(1/l),l-.03f,h,true)) continue; agg(0,e,D,LE*A*fabsf(dot(g_.n,e))/l/max(D,.25f)/(4*M_PI)); }
   for(int k=0;k<nd;k++) for(E&m:mac[k]){ V e=m.p-p; float D=dot(e,e),l=sqrtf(D),c2=-dot(m.n,e)/l; H h; if(c2<=0||hit(p,e*(1/l),l-.03f,h,true)) continue; agg(1+k,e,D,m.w*c2/max(D,.35f)/(4*M_PI)); }
   for(int j=0;j<nc;j++){ V e={C[j*4]-p.x,C[j*4+1]-p.y,C[j*4+2]-p.z}; float D=dot(e,e); if(D>400) continue; float l=sqrtf(D); H h; if(hit(p,e*(1/l),l-.12f,h,true)) continue; float E=C[j*4+3]/max(D,.12f)/(4*M_PI); float*q=&out[(w*K+KC)*4]; q[0]+=E; q[1]+=E*e.x/l; q[2]+=E*e.y/l; q[3]+=E*e.z/l; }
   val[w]=(back>ns*.6f||!dentro(p))?0:1; } } };
 vector<thread> th; for(int i=0;i<12;i++) th.emplace_back(lav,i); for(auto&x:th) x.join();
 for(int it=0;it<6;it++){ auto o2=out; auto v2=val; for(int z=0;z<nz;z++)for(int y=0;y<ny;y++)for(int x=0;x<nx;x++){ size_t w=((size_t)z*ny+y)*nx+x; if(val[w]>0) continue; float s=0; float a[KM*4]={}; for(int dz=-1;dz<=1;dz++)for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){ int X=x+dx,Y=y+dy,Z=z+dz; if(X<0||Y<0||Z<0||X>=nx||Y>=ny||Z>=nz) continue; size_t q=((size_t)Z*ny+Y)*nx+X; if(val[q]<=0) continue; float k=1.f/(1+dx*dx+dy*dy+dz*dz); s+=k; for(int j=0;j<K*4;j++) a[j]+=out[q*K*4+j]*k; } if(s>0){ for(int j=0;j<K*4;j++) o2[w*K*4+j]=a[j]/s; v2[w]=1; } } out=o2; val=v2; }
 f=fopen(v[2],"wb"); fwrite(out.data(),4,out.size(),f); fclose(f); printf("sonde %d x %d x %d, %d triangoli, %d fiamme\n",nx,ny,nz,nt,nc); }
