// кадр из 3D (цвет+глубина) → рисунок тушью. gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC
#include <math.h>
#include <string.h>
#include <stdlib.h>
typedef unsigned char u8;typedef unsigned int u32;
#define CL(x) ((x)<0?0:(x)>1?1:(x))
static inline float mixf(float a,float b,float t){return a+(b-a)*t;}
static inline float sm(float a,float b,float x){float t=CL((x-a)/(b-a));return t*t*(3-2*t);}
static inline float h3(int x,int y,int z){u32 h=(u32)x*374761393u+(u32)y*668265263u+(u32)z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffffff)/16777216.f;}
static float vn(float x,float y,int s){int i=(int)floorf(x),j=(int)floorf(y);float a=x-i,b=y-j;a=a*a*(3-2*a);b=b*b*(3-2*b);return mixf(mixf(h3(i,j,s),h3(i+1,j,s),a),mixf(h3(i,j+1,s),h3(i+1,j+1,s),a),b);}
static float fb(float x,float y,int s){return vn(x,y,s)*.5f+vn(x*2.1f,y*2.1f,s+1)*.3f+vn(x*4.3f,y*4.3f,s+2)*.2f;}
typedef struct{float fov,cam[3],m[9];      // m: right,up,back (строки)
 float pal[15],warm[3],hot[3],ink[3];
 float gain,gam,skyLo,skyGain,fogK,fogTone,fog0,snowG; // 32..
 float win,winSeed,winGlow,edge,edgeFar,warmC,dark,vig;
 float L[4][5];                            // x,y,z,r,сила
 float fl[2][6];                           // азимут,высота,сила,радиус ореола,диск,жар
 float hz,hzEl,hzW,soot;
 float fr[5];                              // x,z,радиус,ширина,сила
 float fig[6][6];                          // x,z,r,y0,y1,сила: тёмная фигура со светлым кантом
 float t,lum,desat,eyeN;}Par;
void ink(const u8*C,const u8*Lm,const u8*D,int W,int H,const Par*p,const float*dry,const float*jx,const float*jy,const float*ev,u8*O,float*iz,float*ed){
 float f=1/tanf(p->fov*.5f*.01745329f);
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;const u8*d=D+i*3;float u=(x+.5f-W*.5f)/(H*.5f)/f,v=-(y+.5f-H*.5f)/(H*.5f)/f,ln=sqrtf(1+u*u+v*v);float z=d[0]==255?4000:exp2f((d[0]+d[1]/255.f)/255.f*9)-1;iz[i]=ln/z;}
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;if(x<3||y<3||x>W-4||y>H-4){ed[i]=0;continue;}
  float c=iz[i],z=1/c,e=0;float nr=CL((26-z)/20),fa=mixf(p->edgeFar,1,CL((420-z)/300));
  for(int k=1;k<3;k++){float w=k==1?fa:nr;if(w<=0)continue;const int o[4]={k,k*W,k*W+k,k*W-k};float r=0;for(int q=0;q<4;q++){float l=fabsf(iz[i+o[q]]+iz[i-o[q]]-2*c);if(l>r)r=l;}
   float g=CL((r/c-.045f)/.05f)*w;if(g>e)e=g;}
  if(z<90){int b=D[i*3+2],m=0;const int o[4]={1,W,-1,-W};for(int q=0;q<4;q++){int a=abs(b-D[(i+o[q])*3+2]);if(b<235&&a>115)a=230-a<0?0:230-a;if(a>m)m=a;}float g=CL((m-9)/14.f)*.6f*CL((90-z)/60);if(g>e)e=g;}
  ed[i]=e;}
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;const u8*d=D+i*3;float u=(x+.5f-W*.5f)/(H*.5f)/f,v=-(y+.5f-H*.5f)/(H*.5f)/f,ln=sqrtf(1+u*u+v*v);
  int sky=d[0]==255;float z=ln/iz[i];float dx=u*p->m[0]+v*p->m[3]-p->m[6],dy=u*p->m[1]+v*p->m[4]-p->m[7],dz=u*p->m[2]+v*p->m[5]-p->m[8];dx/=ln;dy/=ln;dz/=ln;
  float X=p->cam[0]+dx*z,Y=p->cam[1]+dy*z,Z=p->cam[2]+dz*z;float el=asinf(dy)*57.3f,az=atan2f(dx,dz);
  int B=d[2];float na=(B/255.f/.9f-.5f)*6.2831853f;int up=B>248,wall=B<232;
  float dr=dry[i],L=Lm[i]/255.f*p->lum,T;const float*pa=p->pal;
  if(sky){T=CL(p->skyLo+L*p->skyGain+(el/60-.25f)*-.10f);if(p->soot>0){float n=fb(az*3.1f+p->t*.05f,el*.055f-p->t*.10f,7)*1.0f,s=sm(-.10f,.10f,p->soot*1.75f-(1-el/75)*.62f-n*.62f);T=mixf(T,T*.12f+.02f*n,s);}}
  else{T=powf(CL(L*p->gain),p->gam);
   if(p->snowG>0&&fabsf(Y)<.6f&&up&&z<260&&Lm[i]>5){float n=CL((fb(X*.16f,Z*.16f,3)-.36f)*5);T=mixf(T,fmaxf(T,.40f+.42f*n),p->snowG);}
   float fg=1-expf(-fmaxf(z-p->fog0,0)*p->fogK);T=mixf(T,p->fogTone,fg*.8f);}
  float gl=0;for(int k=0;k<4;k++)if(p->L[k][4]>0&&!sky){float a=X-p->L[k][0],b=Y-p->L[k][1],c=Z-p->L[k][2],q=1-sqrtf(a*a+b*b+c*c)/p->L[k][3];if(q>0){q=powf(q,1.35f)*p->L[k][4];if(q>gl)gl=q;}}
  float wc=0;if(p->warmC>0){const u8*c=C+i*3;wc=CL((c[0]-c[2])/255.f*p->warmC);if(wc>gl)gl=wc;}
  // вспышки
  float fa=0,hot=0;for(int k=0;k<2;k++)if(p->fl[k][2]>0){float a=az-p->fl[k][0];if(a>3.14159f)a-=6.28318f;if(a<-3.14159f)a+=6.28318f;a*=57.3f*cosf(dy);float b=el-p->fl[k][1],r=sqrtf(a*a+b*b*1.25f);
   if(sky){float g=p->fl[k][2]*expf(-r*r/(p->fl[k][3]*p->fl[k][3]));if(p->fl[k][4]>0){float e=r+(fb(a*.35f,b*.35f+p->t*.4f,21)-.5f)*p->fl[k][4]*.35f*p->fl[k][5];if(e<p->fl[k][4])g=fmaxf(g,p->fl[k][2]*1.25f);}if(g>fa)fa=g;}
   else{float fd=wall?CL(sinf(na)*sinf(p->fl[k][0])+cosf(na)*cosf(p->fl[k][0])):.35f;T+=p->fl[k][2]*p->fl[k][5]*fd*.55f;float g=p->fl[k][2]*p->fl[k][5]*fd*.5f;if(g>gl)gl=g;}}
  float q=CL(T)*4.6f+dr*.62f,lv=floorf(q),fr=CL((q-lv)/.16f),tone=CL((lv+fr-1)/3.6f);float t4=tone*4;int ti=t4>3?3:(int)t4;t4-=ti;float o[3];for(int k=0;k<3;k++)o[k]=mixf(pa[ti*3+k],pa[ti*3+3+k],t4);
  if(gl>0){float g=CL((floorf(gl*3.3f+dr*.7f+.25f)+sm(.0f,.25f,(gl*3.3f+dr*.7f+.25f)-floorf(gl*3.3f+dr*.7f+.25f)))/3.f-.12f),h2=CL(g-.66f);for(int k=0;k<3;k++){float c=p->warm[k]*(.30f+.95f*CL(T))*(1-h2*1.2f)+p->hot[k]*h2*1.6f*(.4f+.6f*CL(T));o[k]=mixf(o[k],CL(c),g*.92f);}}
  if(!sky&&p->eyeN>0&&X*X+Z*Z<15*15&&Y>66&&Y<92){const u8*c=C+i*3;float g=CL((c[0]-c[2]-16)/60.f)*p->eyeN;for(int k=0;k<3;k++)o[k]=mixf(o[k],mixf(p->warm[k]*(.35f+.75f*tone),p->hot[k],CL(tone*1.6f-.5f)),g);}
  // окна
  if(p->win>0&&wall&&!sky&&Y>4.5f&&z>16&&(X*X+Z*Z>30*30)&&((X+116)*(X+116)+(Z-47)*(Z-47)>17*17)){float a=roundf(na*57.3f/5)*5/57.3f,s=X*cosf(a)-Z*sinf(a);float cw=3.4f,ch=3.3f,sx=s/cw,sy=Y/ch;int ix=(int)floorf(sx),iy=(int)floorf(sy),ia=(int)roundf(a*57.3f);float ff=z*2/f/H;
   float r=h3(ix,iy,ia+(int)p->winSeed),lit=r<p->win?1:0;float fx=sx-ix-.5f,fy=sy-iy-.5f;float in=(fabsf(fx)<.31f&&fabsf(fy)<.27f)?1:0;in=mixf(in,.42f,CL(ff/1.6f-.35f));float br=.55f+.45f*h3(ix,iy,77);lit*=in*br*p->winGlow;for(int k=0;k<3;k++)o[k]=mixf(o[k],mixf(p->warm[k],p->hot[k],br*.8f),lit);}
  if(sky){if(p->hz>0){float h=CL(1-fabsf(el-p->hzEl)/p->hzW)*CL(.45f+fb(az*2.2f,1.5f,31)*.9f);h=CL(floorf(h*3+dr*1.1f)/3)*p->hz;for(int k=0;k<3;k++)o[k]=mixf(o[k],p->warm[k]*.78f,h);}
   if(fa>0){float g=fa+dr*.10f;float a=CL(g*2.2f),b=CL((g-.45f)*2.6f),c=CL((g-.85f)*4);float n=floorf(a*4+.5f)/4;for(int k=0;k<3;k++){o[k]=mixf(o[k],p->warm[k],n*.9f);o[k]=mixf(o[k],p->hot[k],floorf(b*3+.5f)/3);o[k]=mixf(o[k],1,c*.85f);}}}
  // тушь: линия дрожит
  float jx_=x+jx[i],jy_=y+jy[i];int a=(int)jx_,b=(int)jy_;if(a<0)a=0;if(b<0)b=0;if(a>W-2)a=W-2;if(b>H-2)b=H-2;float s=jx_-a,t=jy_-b;s=CL(s);t=CL(t);float E=mixf(mixf(ed[b*W+a],ed[b*W+a+1],s),mixf(ed[b*W+W+a],ed[b*W+W+a+1],s),t);E=CL(E*(.72f+.7f*ev[i]))*p->edge;for(int k=0;k<3;k++)o[k]=mixf(o[k],p->ink[k],E);
  // фигуры против света
  for(int k=0;k<6;k++)if(p->fig[k][5]>0){const float*g=p->fig[k];float r=hypotf(X-g[0],Z-g[1]);if(r<g[2]&&Y>g[3]&&Y<g[4]&&!sky){for(int c=0;c<3;c++)o[c]=mixf(o[c],p->ink[c]*1.5f,g[5]*.8f);
    int out=0;const int oo[4]={2,-2,2*W,-2*W};if(x>2&&y>2&&x<W-3&&y<H-3)for(int c=0;c<4;c++){float zz=1/iz[i+oo[c]];if(zz>z*1.04f+.5f)out=1;}if(out)for(int c=0;c<3;c++)o[c]=mixf(o[c],p->hot[c],.85f*g[5]);}}
  // фронт мороза
  if(p->fr[4]>0){float r=hypotf(X-p->fr[0],Z-p->fr[1])+(fb(X*.35f,Y*.35f+Z*.35f,51)-.5f)*3.2f;if(sky)r=1e4;float in=sm(p->fr[2]+.6f,p->fr[2]-.6f,r),bd=expf(-powf((r-p->fr[2])/p->fr[3],2));float g=(o[0]+o[1]+o[2])/3;float cr=CL(.35f+fabsf(vn(X*5.f+Y*3,Z*5.f+Y*4.f,61)-.5f)*3+fabsf(vn(X*11.f-Y*7,Z*11.f+Y*9.f,62)-.5f)*2);if(up)cr=fmaxf(cr,.8f);
    float ice[3]={.60f,.72f,.82f};for(int k=0;k<3;k++){o[k]=mixf(o[k],CL(ice[k]*(.26f+g*1.10f)+(1-cr)*.42f),in*.80f*p->fr[4]);o[k]=mixf(o[k],.97f,CL(bd*(.55f+.9f*(1-cr)))*p->fr[4]);}}
  float vx=(x/(float)W-.5f)*1.2f,vy=(y/(float)H-.5f)*1.15f,vg=CL(1.10f-p->vig*(vx*vx+vy*vy)*1.9f);float gr=1+.05f*(h3(x,y,(int)(p->t*8))-.5f)+.05f*(ev[i]-.5f);
  for(int k=0;k<3;k++){float c=CL(o[k]*vg*gr*(1-p->dark));O[i*3+k]=(u8)(c*255+.5f);}}
}
