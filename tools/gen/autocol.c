// Поиск мест, где видимая геометрия стоит на пути, а столкновения нет
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define CS .25
typedef struct{double x,z,hx,hz,yaw,y0,y1;int f;}Col;
static int inside(Col*o,double x,double z,double r){double dx=x-o->x,dz=z-o->z,c=cos(o->yaw),s=sin(o->yaw);return fabs(dx*c-dz*s)<o->hx+r&&fabs(dx*s+dz*c)<o->hz+r;}
#define MF 12
// pts: n*3 float, pm: материал; col: m*8 double; h: ground nx*nz (NaN = дыра), шаг 1 м; seeds: k*3
// out: x,z,ylo,yhi,mat (float), возвращает количество
int autocol(int n,float*p,unsigned char*pm,int m,double*cd,int nx,int nz,double x0,double z0,double*h,int ns,double*seed,int cap,float*out,float rad){
 int W=(nx-1)/CS,H=(nz-1)/CS,N=W*H;Col*C=malloc(m*sizeof(Col));for(int i=0;i<m;i++){double*d=cd+i*8;C[i]=(Col){d[0],d[1],d[2],d[3],d[4],d[5],d[6],(int)d[7]};}
 // списки столкновений и точек по клеткам
 int*ch=malloc(N*sizeof(int));memset(ch,-1,N*4);int cc=0,ccap=1<<22;int*cn=malloc(ccap*4),*ci=malloc(ccap*4);
 for(int i=0;i<m;i++){Col*o=C+i;double c=fabs(cos(o->yaw)),s=fabs(sin(o->yaw)),ex=c*o->hx+s*o->hz+.5,ez=s*o->hx+c*o->hz+.5;int a=(o->x-ex-x0)/CS,b=(o->x+ex-x0)/CS,e=(o->z-ez-z0)/CS,g=(o->z+ez-z0)/CS;if(a<0)a=0;if(e<0)e=0;if(b>=W)b=W-1;if(g>=H)g=H-1;for(int j=e;j<=g;j++)for(int k=a;k<=b;k++){if(!inside(o,x0+(k+.5)*CS,z0+(j+.5)*CS,.45))continue;if(cc>=ccap){ccap*=2;cn=realloc(cn,ccap*4);ci=realloc(ci,ccap*4);}ci[cc]=i;cn[cc]=ch[j*W+k];ch[j*W+k]=cc++;}}
 int*ph=malloc(N*4);memset(ph,-1,N*4);int*pn=malloc(n*4);for(int i=0;i<n;i++){int a=floor((p[i*3]-x0)/CS),b=floor((p[i*3+2]-z0)/CS);if(a<0||b<0||a>=W||b>=H){continue;}pn[i]=ph[b*W+a];ph[b*W+a]=i;}
 float*Y=malloc(N*MF*4);unsigned char*nf=calloc(N,1),*ok=calloc(N*MF,1),*vis=calloc(N*MF,1);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){int k=j*W+i;double x=x0+(i+.5)*CS,z=z0+(j+.5)*CS;double F[64];int q=0;double u=x-x0,v=z-z0;int a=u,b=v;double fu=u-a,fv=v-b;double g=(h[b*nx+a]*(1-fu)+h[b*nx+a+1]*fu)*(1-fv)+(h[(b+1)*nx+a]*(1-fu)+h[(b+1)*nx+a+1]*fu)*fv;int hole=0;if(h[b*nx+a]<-50||h[(b+1)*nx+a+1]<-50)hole=1;if(!hole)F[q++]=g;
  for(int e=ch[k];e>=0&&q<60;e=cn[e]){Col*o=C+ci[e];if(!o->f&&inside(o,x,z,.02))F[q++]=o->y1;}
  for(int s=1;s<q;s++)for(int t=s;t>0&&F[t]<F[t-1];t--){double w=F[t];F[t]=F[t-1];F[t-1]=w;}
  for(int s=0;s<q&&nf[k]<MF;s++){if(s+1<q&&F[s+1]-F[s]<=.6)continue;double y=F[s];int bl=0;for(int e=ch[k];e>=0;e=cn[e]){Col*o=C+ci[e];if(o->f)continue;if(o->y1>y+.6&&o->y0<y+1.7&&inside(o,x,z,rad)){bl=1;break;}}if(bl)continue;Y[k*MF+nf[k]]=y;ok[k*MF+nf[k]]=1;nf[k]++;}}
 int*Q=malloc(N*MF*4);int qh=0,qn=0;for(int s=0;s<ns;s++){int i=(seed[s*3]-x0)/CS,j=(seed[s*3+2]-z0)/CS;for(int dj=-3;dj<4;dj++)for(int di=-3;di<4;di++){int k=(j+dj)*W+i+di;for(int t=0;t<nf[k];t++)if(fabs(Y[k*MF+t]-seed[s*3+1])<.9&&!vis[k*MF+t]){vis[k*MF+t]=1;Q[qn++]=k*MF+t;}}}
 int D[4]={1,-1,W,-W};while(qh<qn){int a=Q[qh++],k=a/MF;float y=Y[a];for(int d=0;d<4;d++){int b=k+D[d];if(b<0||b>=N)continue;for(int t=0;t<nf[b];t++)if(!vis[b*MF+t]&&Y[b*MF+t]-y<.62&&y-Y[b*MF+t]<.62){vis[b*MF+t]=1;Q[qn++]=b*MF+t;}}}
 {FILE*f=fopen("/tmp/reach.bin","wb");for(int k=0;k<N;k++){float b=-99;for(int t=0;t<nf[k];t++)if(vis[k*MF+t]&&Y[k*MF+t]>b&&Y[k*MF+t]<7)b=Y[k*MF+t];fwrite(&b,4,1,f);}fclose(f);}
 int c=0;for(int s=0;s<qn;s++){int a=Q[s],k=a/MF;float y=Y[a];int cnt=0;float lo=1e9,hi=-1e9;int mc[256]={0};for(int e=ph[k];e>=0;e=pn[e]){float v=p[e*3+1];if(v>y+.64&&v<y+1.55){cnt++;if(v<lo)lo=v;if(v>hi)hi=v;mc[pm[e]]++;}}if(cnt<4)continue;if(c>=cap)break;int bm=0;for(int t=1;t<256;t++)if(mc[t]>mc[bm])bm=t;float*o=out+c*7;o[0]=x0+(k%W+.5)*CS;o[1]=z0+(k/W+.5)*CS;o[2]=lo;o[3]=hi;o[4]=bm;o[5]=y;o[6]=cnt;c++;}
 fprintf(stderr,"достижимо клеток %d, подозрительных %d\n",qn,c);return c;}
