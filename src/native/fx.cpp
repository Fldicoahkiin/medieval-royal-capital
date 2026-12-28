// Pixel work for the 4K film: depth re-projection between key frames, motion blur along the true screen motion, 3D-LUT view transform.
// g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC fx.cpp -o fx.so
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstring>
#include <omp.h>
using std::min; using std::max; typedef float F;
struct Cam{ double R[9],p[3],f,sy; };                       // columns: right, up, back
static inline void toWorld(const Cam&c,double u,double v,double z,double*P){ double x=u/c.f*z,y=v/c.f*z; for(int i=0;i<3;i++)P[i]=c.R[i*3]*x+c.R[i*3+1]*y-c.R[i*3+2]*z+c.p[i]; }
static inline double toScreen(const Cam&c,const double*P,int W,int H,double&x,double&y){ double q[3]={P[0]-c.p[0],P[1]-c.p[1],P[2]-c.p[2]}; double a=c.R[0]*q[0]+c.R[3]*q[1]+c.R[6]*q[2],b=c.R[1]*q[0]+c.R[4]*q[1]+c.R[7]*q[2],z=-(c.R[2]*q[0]+c.R[5]*q[1]+c.R[8]*q[2]); double zz=max(z,1e-3); x=(a/zz*c.f+.5)*W-.5; y=(.5-(b/zz*c.f-c.sy)*W/H)*H-.5; return z; }
static inline void uv(int i,int j,int W,int H,double sy,double&u,double&v){ u=(i+.5)/W-.5; v=(.5-(j+.5)/H)*H/W+sy; }
static inline F cub(F t,int k){ const F a=-.5f; F x=fabsf(t-(k-1)); return x<1?((a+2)*x-(a+3))*x*x+1:x<2?((a*x-5*a)*x+8*a)*x-4*a:0; }
extern "C" {
void splat(const F*d,const Cam*k,const Cam*n,int W,int H,F*Z){          // Z: running minimum of depth in the new view
  int T=omp_get_max_threads(); std::vector<std::vector<F>> B(T);
  #pragma omp parallel
  { auto&b=B[omp_get_thread_num()]; b.assign((size_t)W*H,1e30f);
    #pragma omp for schedule(static)
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){ double u,v,P[3],x,y; uv(i,j,W,H,k->sy,u,v); toWorld(*k,u,v,d[(size_t)j*W+i],P); double z=toScreen(*n,P,W,H,x,y); if(z<.05||x<-1||y<-1||x>=W||y>=H)continue; int xi=(int)floor(x),yi=(int)floor(y); for(int a=0;a<2;a++)for(int c=0;c<2;c++){int X=xi+a,Y=yi+c; if(X>=0&&Y>=0&&X<W&&Y<H){F&q=b[(size_t)Y*W+X]; if((F)z<q)q=(F)z;}} }
    #pragma omp for schedule(static)
    for(long i=0;i<(long)W*H;i++)for(int t=0;t<T;t++)if(B[t][i]<Z[i])Z[i]=B[t][i];
  } }
void crack(F*Z,int W,int H,F FAR_){                                      // close cracks and holes
  std::vector<F> A(Z,Z+(size_t)W*H); 
  #pragma omp parallel for schedule(static)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ F v[9];int n=0; for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int x=min(max(i+a,0),W-1),y=min(max(j+b,0),H-1); F q=A[(size_t)y*W+x]; v[n++]=q>1e29f?0:q;} F c=v[4]; std::nth_element(v,v+4,v+9); F m=v[4]; F&z=Z[(size_t)j*W+i]; z=c; if(m>0&&c>m*1.06f)z=m; }
  for(int it=0;it<16;it++){ long h=0; std::memcpy(A.data(),Z,sizeof(F)*W*H);
    #pragma omp parallel for schedule(static) reduction(+:h)
    for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(A[(size_t)j*W+i]<=0){ F m=0; for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int x=min(max(i+a,0),W-1),y=min(max(j+b,0),H-1); m=max(m,A[(size_t)y*W+x]);} Z[(size_t)j*W+i]=m; h++; }
    if(!h)break; }
  #pragma omp parallel for
  for(long i=0;i<(long)W*H;i++)if(Z[i]<=0)Z[i]=FAR_; }
void edges(const F*d,int W,int H,F*e){                                   // 1 = clean pixel, small = far side of an outline (its colour is mixed with what stands in front)
  #pragma omp parallel for schedule(static)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ F m=1e30f; for(int b=-2;b<3;b++)for(int a=-2;a<3;a++){int x=min(max(i+a,0),W-1),y=min(max(j+b,0),H-1); m=min(m,d[(size_t)y*W+x]);} e[(size_t)j*W+i]=d[(size_t)j*W+i]>m*1.04f+.05f?.0008f:1.f; } }
// colour of the new view from one key: val = does the key really see this point; adds into out/ws, keeps the best confidence in cf
void fetch(const F*c,const F*d,const F*e,const Cam*k,const Cam*n,const F*Z,F w,int W,int H,F*out,F*ws,F*cf){
  std::vector<F> val((size_t)W*H),in((size_t)W*H),X((size_t)W*H),Y((size_t)W*H);
  #pragma omp parallel for schedule(static)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ size_t q=(size_t)j*W+i; double u,v,P[3],x,y; uv(i,j,W,H,n->sy,u,v); toWorld(*n,u,v,Z[q],P); double z=toScreen(*k,P,W,H,x,y); X[q]=x;Y[q]=y; bool ok=x>=-.5&&y>=-.5&&x<=W-.5&&y<=H-.5&&z>.05; in[q]=ok; if(!ok){val[q]=0;continue;} int xi=min(max((int)lround(x),0),W-1),yi=min(max((int)lround(y),0),H-1); F r=fabs(d[(size_t)yi*W+xi]-z)/max(z,.1)/.025; val[q]=expf(-r*r); }
  #pragma omp parallel for schedule(static)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ size_t q=(size_t)j*W+i; F s=0; for(int b=-1;b<2;b++)for(int a=-1;a<2;a++)s+=val[(size_t)min(max(j+b,0),H-1)*W+min(max(i+a,0),W-1)]; s/=9; F v=val[q]*s; F best=Z[q]>4000?v:s; if(best>cf[q])cf[q]=best; F x=min(max(X[q],0.f),W-1.f),y=min(max(Y[q],0.f),H-1.f); int xi=min((int)lroundf(x),W-1),yi=min((int)lroundf(y),H-1); F wt=(w+.02f)*(v*e[(size_t)yi*W+xi]+2e-5f*in[q]+1e-8f); int x0=(int)floorf(x),y0=(int)floorf(y); F fx=x-x0,fy=y-y0,cx[4],cy[4]; for(int a=0;a<4;a++){cx[a]=cub(fx,a);cy[a]=cub(fy,a);} F col[3]={0,0,0}; for(int b=0;b<4;b++){ const F*row=c+(size_t)min(max(y0+b-1,0),H-1)*W*3; F r[3]={0,0,0}; for(int a=0;a<4;a++){const F*p=row+min(max(x0+a-1,0),W-1)*3; r[0]+=cx[a]*p[0];r[1]+=cx[a]*p[1];r[2]+=cx[a]*p[2];} for(int m=0;m<3;m++)col[m]+=cy[b]*r[m]; } for(int m=0;m<3;m++)out[q*3+m]+=max(col[m],0.f)*wt; ws[q]+=wt; } }
void mblur(const F*c,const F*Z,const Cam*n,const Cam*a,const Cam*b,int W,int H,F*o){      // shutter open from camera a to camera b, picture taken at n
  #pragma omp parallel for schedule(dynamic,16)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ size_t q=(size_t)j*W+i; double u,v,P[3],x0,y0,x1,y1; uv(i,j,W,H,n->sy,u,v); toWorld(*n,u,v,Z[q],P); double z0=toScreen(*a,P,W,H,x0,y0),z1=toScreen(*b,P,W,H,x1,y1); if(z0<.1||z1<.1){for(int m=0;m<3;m++)o[q*3+m]=c[q*3+m];continue;} double dx=x1-x0,dy=y1-y0,L=sqrt(dx*dx+dy*dy); if(L>90){dx*=90/L;dy*=90/L;L=90;} int N=min(24,(int)(L/1.6)+1); if(N<2){for(int m=0;m<3;m++)o[q*3+m]=c[q*3+m];continue;} F s[3]={0,0,0},w=0,zc=Z[q]; for(int k=0;k<N;k++){ double t=(k+.5)/N-.5; F x=i+t*dx,y=j+t*dy; x=min(max(x,0.f),W-1.001f);y=min(max(y,0.f),H-1.001f); int xi=(int)x,yi=(int)y; F fx=x-xi,fy=y-yi; size_t p=(size_t)yi*W+xi; F zz=Z[p]; F g=zz<zc*.93f?.25f:1.f; F k0=(1-fx)*(1-fy)*g,k1=fx*(1-fy)*g,k2=(1-fx)*fy*g,k3=fx*fy*g; const F*A=c+p*3,*B=c+(p+min(W-1-xi,1))*3,*C=c+(p+(yi<H-1?W:0))*3,*D=C+min(W-1-xi,1)*3; for(int m=0;m<3;m++)s[m]+=A[m]*k0+B[m]*k1+C[m]*k2+D[m]*k3; w+=g; } for(int m=0;m<3;m++)o[q*3+m]=s[m]/w; } }
// scene light -> display through a baked cube (log2 shaper), then vignette, split toning and grain; 16-bit out
void finish(const F*c,int W,int H,const F*lut,int n,F lo,F hi,const F*noise,int nn,int nx,int ny,F grain,unsigned short*o){
  F sc=(n-1)/(hi-lo),lx=.57f;
  #pragma omp parallel for schedule(static)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ size_t q=(size_t)j*W+i; F g[3]; int b[3]; F f[3]; for(int m=0;m<3;m++){ F s=(log2f(max(c[q*3+m],1e-7f)+1.f/4096)-lo)*sc; s=min(max(s,0.f),n-1.001f); b[m]=(int)s; f[m]=s-b[m]; } F r[3]={0,0,0}; for(int a=0;a<8;a++){ int x=a&1,y=a>>1&1,z=a>>2; F w=(x?f[0]:1-f[0])*(y?f[1]:1-f[1])*(z?f[2]:1-f[2]); const F*p=lut+(((size_t)(b[2]+z)*n+b[1]+y)*n+b[0]+x)*3; for(int m=0;m<3;m++)r[m]+=w*p[m]; }
    F u=(i+.5f)/W-.5f,v=((j+.5f)/H-.5f)*H/W; F rr=min(sqrtf(u*u+v*v)/lx,1.f),vg=1-.20f*powf(rr,2.6f); for(int m=0;m<3;m++)r[m]*=vg; F l=(r[0]+r[1]+r[2])/3,h=min(max(l*2-.5f,0.f),1.f),s=min(max(.6f-l*2,0.f),1.f); r[0]+=.012f*h-.008f*s; r[1]+=.004f*h; r[2]+=-.014f*h+.012f*s; F gr=noise[(size_t)((j+ny)%nn)*nn+(i+nx)%nn]*grain*(1-fabsf(l-.45f)); for(int m=0;m<3;m++)o[q*3+m]=(unsigned short)(min(max(r[m]+gr,0.f),1.f)*65535.f+.5f); } }

// ---- the city building itself (see cut4.py: build)
static inline F sst(F a,F b,F x){ F t=min(max((x-a)/(b-a),0.f),1.f); return t*t*(3-2*t); }
static inline F fr(F v){ return v-floorf(v); }
static inline F line(F v,F st,F w){ return min(max(1.6f-fabsf(fr(v/st+.5f)-.5f)*st/w,0.f),1.f); }
struct Grid{ const F*g; int n; F o,s; F at(F X,F Y)const{ F x=min(max((X+o)/s,0.f),n-1.001f),y=min(max((Y+o)/s,0.f),n-1.001f); int i=(int)x,j=(int)y; F a=x-i,b=y-j; const F*p=g+(size_t)j*n+i; return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[n]*(1-a)+p[n+1]*a)*b; } };
static const F DK[3]={.0050f,.0066f,.0092f},WC[3]={.30f*1.5f,.74f*1.5f,1.5f};
static inline F studio(F X,F Y){ F r=((X-10)*(X-10)+(Y+20)*(Y+20))/(900.f*900.f); return expf(-r); }
void survey(const F*c,const F*Z,const Cam*k,int W,int H,F t,F*o){
  std::vector<F> z((size_t)W*H);
  #pragma omp parallel for schedule(static)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ double u,v,P[3]; size_t q=(size_t)j*W+i; uv(i,j,W,H,k->sy,u,v); toWorld(*k,u,v,Z[q],P); z[q]=P[2]; }
  F fade=.10f*(1-sst(4,7,t));
  #pragma omp parallel for schedule(static)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ size_t q=(size_t)j*W+i; double u,v,P[3]; uv(i,j,W,H,k->sy,u,v); toWorld(*k,u,v,Z[q],P); F X=P[0],Y=P[1],r=sqrtf((X-10)*(X-10)+(Y+20)*(Y+20)),st=studio(X,Y); F a=sst(0,1,t-.05f-r/560),b=sst(0,1.5f,t-1.35f-r/520),ln=0; if(st>.002f&&(a*(1-.9f*b)>0||fade*b>0)){ F px=max(Z[q],1.f)/(F)(k->f*W)*1.2f*max(1.f,W/2200.f); F gz=(fabsf(z[(size_t)min(j+1,H-1)*W+i]-z[(size_t)max(j-1,0)*W+i])+fabsf(z[(size_t)j*W+min(i+1,W-1)]-z[(size_t)j*W+max(i-1,0)]))*.5f*max(1.f,W/2200.f)+1e-4f; F g=max(line(X,25,px),line(Y,25,px))*min(max(1.5f-px*3.2f/25,0.f),1.f)*.30f; F c1=line(z[q],4,gz*.8f)*min(max(1.4f-gz*2.4f/4,0.f),1.f)*.55f,c2=line(z[q],20,gz*1.3f)*min(max(1.4f-gz*2.4f/20,0.f),1.f); ln=max(g,max(c1,c2)); } for(int m=0;m<3;m++)o[q*3+m]=DK[m]+(ln*WC[m]*1.13f*(a*(1-.9f*b)+fade*b)+c[q*3+m]*.5f*b)*st; } }
// one more layer rises: its own surfaces are uncovered from the ground up, wire first, then clay
void rise(const F*c,const F*Zl,const F*wc,const F*wz,const Cam*k,int W,int H,const F*g,int gn,F go,F gs,F t,F t0,F cx,F cy,F r0,F sp,F v,F*o,F*Z){
  Grid G{g,gn,go,gs};
  #pragma omp parallel for schedule(static)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ size_t q=(size_t)j*W+i; double u,w_,P[3]; uv(i,j,W,H,k->sy,u,w_); toWorld(*k,u,w_,Zl[q],P); F X=P[0],Y=P[1],r=sqrtf((X-cx)*(X-cx)+(Y-cy)*(Y-cy)); F b=t-t0-max(r-r0,0.f)/sp; if(b<=-.3f)continue; F st=studio(X,Y); bool nw=Zl[q]<Z[q]*.9975f-.02f; F a,wi=0,e=0; if(nw){ F h=(fabsf(X)<758&&fabsf(Y)<758)?max((F)P[2]-G.at(X,Y),0.f):0.f; F kk=b*v-h; a=sst(0,.9f,kk); wi=1-sst(.35f,1.35f,b-h/v); if(kk>-.3f)e=expf(-(kk-.4f)*(kk-.4f)/.5625f); } else a=sst(0,.7f,b); if(a<=0)continue; F wl=(fabsf(wz[q]/max(Zl[q],1e-3f)-1)<.004f)?min(max(wc[q*3],0.f),1.f)*wi:0.f; static const F EC[3]={1.f,.46f,.12f}; for(int m=0;m<3;m++){ F col=c[q*3+m]*.5f*(1-.80f*wi)+wl*WC[m]; F n=DK[m]*(1-st)+col*st+EC[m]*e*2.6f*st; o[q*3+m]+=(n-o[q*3+m])*a; } if(a>.5f)Z[q]=Zl[q]; } }
void bloomin(const F*c,const F*Zb,const Cam*k,int W,int H,F t,F*o){          // t: seconds since the materials arrived
  F R=45*expf(2.15f*max(t,0.f))-45,sky=sst(1.25f,2.9f,t);
  #pragma omp parallel for schedule(static)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ size_t q=(size_t)j*W+i; F a,l=0; if(Zb[q]>54000.f)a=sky; else { double u,v,P[3]; uv(i,j,W,H,k->sy,u,v); toWorld(*k,u,v,Zb[q],P); F r=sqrtf((P[0]-62)*(P[0]-62)+(P[1]-86)*(P[1]-86)); a=sst(0,1,(R-r)/(.10f*R+14)); if(r<2600){F d=(r-R)/(.03f*R+5); l=expf(-d*d);} } static const F EC[3]={1.1f,.68f,.26f}; for(int m=0;m<3;m++)o[q*3+m]=o[q*3+m]*(1-a)+c[q*3+m]*a+EC[m]*l; } }
}
