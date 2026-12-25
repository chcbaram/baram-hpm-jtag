// 2층 협상형(PathFinder) 배선기. 격자 0.1 mm, U1 핀에 맞춤(baram-ecat-h6e 것에서 비아·간격만 바꿈). 입력은 pf.py 가 만든 텍스트
// 빌드: clang++ -O3 -march=native -std=c++17 route/pf.cpp -o build/pf2
// pf2 <in> <out> <seed> <maxiter> <timelimit s> [비아 비용] [기록 증가] [혼잡 배율] [혼잡 상한] [번짐 mm] [이전 결과]
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <queue>
#include <algorithm>
#include <random>
#include <chrono>
using namespace std; typedef unsigned char u8; typedef pair<double,double> pt;
const double G=.1,VR=.305,TC=.152,VV=.77; int nx,ny,N; double ox,oy;
struct Shape{int net,layers,poly,flag;  // flag 1 = 패드(비아를 겹치지 않는다), 2 = 구멍(같은 넷 비아도 떨어뜨린다)
  double r,ct,cv;vector<pt> P;};           // ct: 선과의 간격, cv: 비아와의 간격
struct Unit{int net,k,plane;vector<vector<int>> grp;vector<vector<pt>> paths;  // grp: 묶음마다 형상 번호
  vector<vector<int>> seg;vector<int> via;vector<int> cT[8][2],cV;bool ok=false;};
vector<Shape> S;vector<Unit> U;vector<double> HW;vector<vector<vector<pt>>> Z;vector<vector<vector<pt>>> ZX;
vector<int> blk[8][2],blkV;vector<u8> occ[8][2],occV;vector<float> his[2],hisV,area[2];
vector<int> ep;int epoch=0;
double sdp(double x,double y,pt a,pt b){double dx=b.first-a.first,dy=b.second-a.second,L=dx*dx+dy*dy,k=L>0?((x-a.first)*dx+(y-a.second)*dy)/L:0;k=max(0.,min(1.,k));return hypot(x-a.first-k*dx,y-a.second-k*dy);}
bool in(double x,double y,const vector<pt>&P){bool r=false;for(size_t i=0,j=P.size()-1;i<P.size();j=i++)if((P[i].second>y)!=(P[j].second>y)&&x<(P[j].first-P[i].first)*(y-P[i].second)/(P[j].second-P[i].second)+P[i].first)r=!r;return r;}
double dst(double x,double y,const Shape&s){double d=1e9;size_t n=s.P.size();if(n==1)d=hypot(x-s.P[0].first,y-s.P[0].second);else for(size_t i=s.poly?0:1;i<n;i++)d=min(d,sdp(x,y,s.P[(i+n-1)%n],s.P[i]));if(s.poly&&in(x,y,s.P))d=-d;return d-s.r;}
double X(int n){return ox+(n%nx)*G;}double Y(int n){return oy+(n/nx)*G;}
template<class F>void around(const Shape&s,double R,F f){double a=1e9,b=1e9,c=-1e9,d=-1e9;for(auto&p:s.P){a=min(a,p.first);b=min(b,p.second);c=max(c,p.first);d=max(d,p.second);}R+=s.r;
 int x0=max(0,(int)ceil((a-R-ox)/G)),x1=min(nx-1,(int)floor((c+R-ox)/G)),y0=max(0,(int)ceil((b-R-oy)/G)),y1=min(ny-1,(int)floor((d+R-oy)/G));for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++)f(y*nx+x);}
void own(int&b,int net){if(b==0)b=net+1;else if(b!=net+1)b=-1;}
// 원판 도장
vector<pair<int,int>> disk(double r){vector<pair<int,int>> v;int k=ceil(r/G);for(int y=-k;y<=k;y++)for(int x=-k;x<=k;x++)if(hypot(x,y)*G<r-1e-6)v.push_back({x,y});return v;}
vector<pair<int,int>> dTT[8][8],dTV[8],dVT[8],dVV;
void put(vector<int>&out,const vector<pair<int,int>>&d,int n){int x=n%nx,y=n/nx;for(auto&q:d){int a=x+q.first,b=y+q.second;if(a<0||b<0||a>=nx||b>=ny)continue;int m=b*nx+a;if(ep[m]!=epoch){ep[m]=epoch;out.push_back(m);}}}
int K;
void cover(Unit&u){for(int k=0;k<K;k++)for(int l=0;l<2;l++){u.cT[k][l].clear();epoch++;for(auto&s:u.seg)if(s[0]==l)for(size_t i=1;i<s.size();i++)put(u.cT[k][l],dTT[u.k][k],s[i]);for(int v:u.via)put(u.cT[k][l],dVT[k],v);}
 u.cV.clear();epoch++;for(auto&s:u.seg)for(size_t i=1;i<s.size();i++)put(u.cV,dTV[u.k],s[i]);for(int v:u.via)put(u.cV,dVV,v);}
void add(Unit&u,int d){for(int k=0;k<K;k++)for(int l=0;l<2;l++)for(int n:u.cT[k][l])occ[k][l][n]+=d;for(int n:u.cV)occV[n]+=d;}
double pf=.5,HI=.5,PG=1.35,CAP=60,SR=.25,VC=12,BEND=0,DC=1.4142;bool hard=false;   // DC: 대각선 한 칸 값. 2 이상이면 긴 대각선 대신 가로·세로로 간다
vector<float> D;vector<int> PR;vector<int> tg,seen;int tick=0;
struct Q{float f;int s;bool operator<(const Q&o)const{return f>o.f;}};
const int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
vector<vector<int>> nodes(const Unit&u,int g){vector<vector<int>> r(2);for(int i:u.grp[g]){auto&s=S[i];double sh=min(.08,0.0);
  for(int l=0;l<2;l++)if(s.layers>>l&1){int c=r[l].size();around(s,0,[&](int n){if(dst(X(n),Y(n),s)<=-.1-sh)r[l].push_back(n);});if((int)r[l].size()==c){int best=-1;double bd=1e9;around(s,.1,[&](int n){double d=dst(X(n),Y(n),s);if(d<bd){bd=d;best=n;}});if(best>=0)r[l].push_back(best);}}}return r;}
// 상태 = 노드*2+층 (방향 상태는 BEND>0 일 때 8배)
bool route(Unit&u){u.seg.clear();u.via.clear();int ng=u.grp.size(),net=u.net,k=u.k;vector<vector<vector<int>>> gn(ng);for(int g=0;g<ng;g++)gn[g]=nodes(u,g);
 vector<char> done(ng,0);vector<pair<int,int>> src;auto addsrc=[&](int g){done[g]=1;for(int l=0;l<2;l++)for(int n:gn[g][l])src.push_back({n,l});};addsrc(0);int left=ng-1;if(u.plane>=0)left=1;
 bool B=BEND>0;int M=B?8:1;
 while(left>0){tick++;double bx0=1e9,by0=1e9,bx1=-1e9,by1=-1e9;
  for(int g=0;g<ng;g++)if(!done[g])for(int l=0;l<2;l++)for(int n:gn[g][l]){tg[n*2+l]=tick*64+g;double x=n%nx,y=n/nx;bx0=min(bx0,x);bx1=max(bx1,x);by0=min(by0,y);by1=max(by1,y);}
  auto H=[&](int n)->float{if(u.plane>=0)return 0;double x=n%nx,y=n/nx,dx=max(0.,max(bx0-x,x-bx1)),dy=max(0.,max(by0-y,y-by1));return DC>=2?dx+dy:max(dx,dy)+(DC-1)*min(dx,dy);};
  priority_queue<Q> q;auto push=[&](int s,float d,int from,int n){if(seen[s]!=tick||d<D[s]-1e-4){seen[s]=tick;D[s]=d;PR[s]=from;q.push({d+H(n)*.999f,s});}};
  for(auto&p:src)for(int m=0;m<M;m++)push((p.first*2+p.second)*M+m,0,-1,p.first);
  int end=-1;bool drop=false;
  while(!q.empty()){Q t=q.top();q.pop();int s=t.s;if(s==(int)D.size()-1){end=PR[s];drop=true;break;}int sn=s/M,dir=s%M,l=sn&1,n=sn>>1;float d=D[s];if(t.f>d+H(n)*.999f+1e-3)continue;
   if(tg[sn]/64==tick&&!done[tg[sn]%64]){end=s;break;}
   int x=n%nx,y=n/nx;
   for(int m=0;m<8;m++){int a=x+DX[m],b=y+DY[m];if(a<0||b<0||a>=nx||b>=ny)continue;int nn=b*nx+a;int o=blk[k][l][nn];if(o!=0&&o!=net+1)continue;int oc=occ[k][l][nn];if(hard&&oc)continue;
    float c=(m&1?(float)DC:1.f)*(1+his[l][nn]+area[l][nn])*(1+pf*oc);int sd=0;if(B){sd=m;if(D[s]>0||PR[s]>=0){int e=abs(m-dir);e=min(e,8-e);if(e>2)continue;c+=(e==2?2.6:e)*BEND;}}push((nn*2+l)*M+sd,d+c,s,nn);}
   {int o=blkV[n];if((o==0||o==net+1)&&!(hard&&occV[n])){float c=(VC+hisV[n]*VC)*(1+pf*occV[n]);
     if(u.plane>=0){bool z=in(X(n),Y(n),Z[u.plane][0]);if(z)for(size_t i=1;i<Z[u.plane].size();i++)if(in(X(n),Y(n),Z[u.plane][i]))z=false;
       if(z){double m=1e9;for(auto&P:Z[u.plane])for(size_t i=0;i<P.size();i++)m=min(m,sdp(X(n),Y(n),P[i],P[(i+1)%P.size()]));if(m<.7)z=false;}
       if(z){ // 도착: 비아 비용을 붙인 가상 상태
         int vs=(int)D.size()-1; if(seen[vs]!=tick||d+c<D[vs]){seen[vs]=tick;D[vs]=d+c;PR[vs]=s;q.push({d+c,vs});} }
     } push((n*2+(l^1))*M+dir,d+c,s,n);}}
  }
  if(end<0)return false;
  // 되짚기
  vector<pair<int,int>> path;for(int s=end;s>=0;s=PR[s])path.push_back({(s/M)>>1,(s/M)&1});
  if(drop)u.via.push_back(path[0].first);else addsrc(tg[path[0].first*2+path[0].second]%64);left--;
  vector<int> cur={path[0].second};for(size_t i=0;i<path.size();i++){if(path[i].second!=cur[0]){if(cur.size()>2)u.seg.push_back(cur);u.via.push_back(path[i].first);cur={path[i].second};}if(cur.size()<2||cur.back()!=path[i].first)cur.push_back(path[i].first);src.push_back(path[i]);}
  if(cur.size()>2)u.seg.push_back(cur);
  if(u.plane>=0)break;
 }return true;}
// 경로가 고정 동박·구역과 맞는지 (이전 결과를 이어받을 때)
bool inz(const Unit&u,int n){auto&z=Z[u.plane];double x=X(n),y=Y(n);if(!in(x,y,z[0]))return false;for(size_t i=1;i<z.size();i++)if(in(x,y,z[i]))return false;double m=1e9;for(auto&P:z)for(size_t i=0;i<P.size();i++)m=min(m,sdp(x,y,P[i],P[(i+1)%P.size()]));return m>=.7;}
bool fixedok(const Unit&u){int a=u.net+1;for(auto&s:u.seg)for(size_t i=1;i<s.size();i++){int o=blk[u.k][s[0]][s[i]];if(o&&o!=a)return false;}for(int v:u.via){int o=blkV[v];if(o&&o!=a)return false;}
 if(u.plane>=0){if(!u.via.empty()&&!inz(u,u.via[0]))return false;}return true;}
int conf(Unit&u){int c=0;for(auto&s:u.seg)for(size_t i=1;i<s.size();i++)if(occ[u.k][s[0]][s[i]]>1)c++;for(int v:u.via)if(occV[v]>1)c++;return c;}
int main(int ac,char**av){FILE*f=fopen(av[1],"r");int seed=atoi(av[3]),mi=atoi(av[4]);double TL=atof(av[5]);if(ac>6)VC=atof(av[6]);if(getenv("DC"))DC=atof(getenv("DC"));if(ac>7)HI=atof(av[7]);if(ac>8)PG=atof(av[8]);if(ac>9)CAP=atof(av[9]);if(ac>10)SR=atof(av[10]);double W,Hh;auto T0=chrono::steady_clock::now();auto el=[&]{return chrono::duration<double>(chrono::steady_clock::now()-T0).count();};
 fscanf(f,"%lf %lf %lf %lf %d",&W,&Hh,&ox,&oy,&K);HW.resize(K);for(auto&h:HW)fscanf(f,"%lf",&h);nx=(W-ox)/G+1;ny=(Hh-oy)/G+1;N=nx*ny;
 int ns;fscanf(f,"%d",&ns);S.resize(ns);for(auto&s:S){int n;fscanf(f,"%d %d %d %d %lf %lf %lf %d",&s.net,&s.layers,&s.poly,&s.flag,&s.r,&s.ct,&s.cv,&n);s.P.resize(n);for(auto&p:s.P)fscanf(f,"%lf %lf",&p.first,&p.second);}
 int nz;fscanf(f,"%d",&nz);Z.resize(nz);for(auto&z:Z){int m;fscanf(f,"%d",&m);z.resize(m);for(auto&P:z){int n;fscanf(f,"%d",&n);P.resize(n);for(auto&p:P)fscanf(f,"%lf %lf",&p.first,&p.second);}}
 int na;fscanf(f,"%d",&na);for(int l=0;l<2;l++)area[l].assign(N,0);for(int i=0;i<na;i++){int l;double x0,y0,x1,y1,c;fscanf(f,"%d %lf %lf %lf %lf %lf",&l,&x0,&y0,&x1,&y1,&c);for(int n=0;n<N;n++)if(X(n)>=x0&&X(n)<=x1&&Y(n)>=y0&&Y(n)<=y1)area[l][n]+=c;}
 int nu;fscanf(f,"%d",&nu);U.resize(nu);for(auto&u:U){int g;fscanf(f,"%d %d %d %d",&u.net,&u.k,&u.plane,&g);u.grp.resize(g);for(auto&v:u.grp){int n;fscanf(f,"%d",&n);v.resize(n);for(int&i:v)fscanf(f,"%d",&i);}}fclose(f);
 ep.assign(N,0);for(int k=0;k<K;k++)for(int l=0;l<2;l++){blk[k][l].assign(N,0);occ[k][l].assign(N,0);}blkV.assign(N,0);occV.assign(N,0);for(int l=0;l<2;l++)his[l].assign(N,0);hisV.assign(N,0);
 for(int n=0;n<N;n++){double e=min(min(X(n),W-X(n)),min(Y(n),Hh-Y(n)));for(int k=0;k<K;k++)if(e<.3+HW[k])blk[k][0][n]=blk[k][1][n]=-1;if(e<.3+VR)blkV[n]=-1;}
 for(auto&s:S){for(int l=0;l<2;l++)if(s.layers>>l&1)for(int k=0;k<K;k++)around(s,s.ct+HW[k],[&](int n){if(dst(X(n),Y(n),s)<s.ct+HW[k]-1e-4)own(blk[k][l][n],s.net);});
  around(s,s.cv+VR,[&](int n){double d=dst(X(n),Y(n),s);if(d<s.cv+VR-1e-4){if(s.flag==2)blkV[n]=-1;else own(blkV[n],s.net);}if(s.flag==1&&d<VR+.03)blkV[n]=-1;});}
 for(int a=0;a<K;a++){for(int b=0;b<K;b++)dTT[a][b]=disk(HW[a]+HW[b]+TC);dTV[a]=disk(HW[a]+VR+TC);dVT[a]=disk(HW[a]+VR+TC);}dVV=disk(VV);
 int SZ=N*2*8+1;D.assign(SZ,0);PR.assign(SZ,-1);seen.assign(SZ,0);tg.assign(N*2,0);
 mt19937 rng(seed);vector<int> ord(nu);for(int i=0;i<nu;i++)ord[i]=i;auto sz=[&](Unit&u){double a=1e9,b=1e9,c=-1e9,d=-1e9;for(auto&g:u.grp)for(int i:g)for(auto&p:S[i].P){a=min(a,p.first);b=min(b,p.second);c=max(c,p.first);d=max(d,p.second);}return c-a+d-b;};
 vector<double> key(nu);for(int i=0;i<nu;i++)key[i]=(U[i].plane>=0?0:10)+sz(U[i])*(.8+.4*(rng()%1000)/1000.);stable_sort(ord.begin(),ord.end(),[&](int a,int b){return key[a]<key[b];});
 auto dH=disk(SR);auto spread=[&](vector<float>&h,int n){int x=n%nx,y=n/nx;for(auto&q:dH){int a=x+q.first,b=y+q.second;if(a>=0&&b>=0&&a<nx&&b<ny)h[b*nx+a]+=HI*(1-hypot(q.first,q.second)*G/SR*.7);}};
 bool warm=false;if(ac>11){FILE*w=fopen(av[11],"r");int m;fscanf(w,"%d",&m);if(m!=nu){printf("유닛 수가 다르다 %d %d\n",m,nu);return 1;}auto nd=[&](double x,double y){return (int)lround((y-oy)/G)*nx+(int)lround((x-ox)/G);};int kept=0;for(auto&u:U){int h,a,b;fscanf(w,"%d %d %d",&h,&a,&b);for(int i=0;i<a;i++){int l,c;fscanf(w,"%d %d",&l,&c);vector<int> s={l};for(int j=0;j<c;j++){double x,y;fscanf(w,"%lf %lf",&x,&y);s.push_back(nd(x,y));}u.seg.push_back(s);}for(int i=0;i<b;i++){double x,y;fscanf(w,"%lf %lf",&x,&y);u.via.push_back(nd(x,y));}u.ok=h&&fixedok(u);if(!u.ok){u.seg.clear();u.via.clear();}else kept++;cover(u);add(u,1);}fclose(w);warm=true;printf("이어받음 %d / %d\n",kept,nu);}
 int best=1e9;pf=warm?CAP:.3;int it;for(it=0;it<mi&&el()<TL;it++){int fail=0;vector<int> todo;if(!warm&&(it<4||it%8==0)||warm&&it&&it%60==0)todo=ord;else for(int i:ord)if(!U[i].ok||conf(U[i]))todo.push_back(i);
  if(it)shuffle(todo.begin(),todo.end(),rng);
  for(int i:todo){Unit&u=U[i];add(u,-1);u.ok=route(u);if(!u.ok){fail++;u.seg.clear();u.via.clear();if(it==0||it%10==0)printf("막힘 unit %d net %d\n",i,u.net);}cover(u);add(u,1);if(el()>TL)break;}
  int cu=0,cn=0;for(auto&u:U){int c=conf(u);cn+=c;cu+=c>0;for(auto&s:u.seg)for(size_t i=1;i<s.size();i++)if(occ[u.k][s[0]][s[i]]>1)spread(his[s[0]],s[i]);for(int v:u.via)if(occV[v]>1)spread(hisV,v);}
  printf("it %d pf %.2f 겹침 %d (유닛 %d) 막힘 %d 다시 %zu %.0fs\n",it,pf,cn,cu,fail,todo.size(),el());fflush(stdout);best=min(best,cn+fail*100);if(cn==0&&fail==0&&it>0)break;pf=min(pf*PG,CAP);}
 // 다듬기: 남은 겹침이 없을 때 꺾임 비용을 넣고 다시 그린다
 int left=0;for(auto&u:U)if(!u.ok||conf(u))left++;
 if(left==0){hard=true;BEND=1.2;for(int l=0;l<2;l++)fill(his[l].begin(),his[l].end(),0);fill(hisV.begin(),hisV.end(),0);for(int p=0;p<3;p++){int nb=0;for(int i:ord){Unit&u=U[i];Unit old=u;add(u,-1);if(!route(u)){u=old;nb++;}cover(u);add(u,1);u.ok=true;}printf("다듬기 %d 실패 %d %.0fs\n",p,nb,el());fflush(stdout);}}
 FILE*o=fopen(av[2],"w");fprintf(o,"{\"left\":%d,\"units\":[",left);for(int i=0;i<nu;i++){Unit&u=U[i];fprintf(o,"%s{\"net\":%d,\"k\":%d,\"ok\":%d,\"bad\":%d,\"seg\":[",i?",\n":"",u.net,u.k,(int)u.ok,conf(u));for(size_t j=0;j<u.seg.size();j++){fprintf(o,"%s[%d",j?",":"",u.seg[j][0]);for(size_t q=1;q<u.seg[j].size();q++)fprintf(o,",[%.4f,%.4f]",X(u.seg[j][q]),Y(u.seg[j][q]));fprintf(o,"]");}fprintf(o,"],\"via\":[");for(size_t j=0;j<u.via.size();j++)fprintf(o,"%s[%.4f,%.4f]",j?",":"",X(u.via[j]),Y(u.via[j]));fprintf(o,"]}");}fprintf(o,"],\"cf\":[");bool c1=true;for(int i=0;i<nu;i++){for(auto&s:U[i].seg)for(size_t q=1;q<s.size();q++)if(occ[U[i].k][s[0]][s[q]]>1){fprintf(o,"%s[%d,%d,%.2f,%.2f]",c1?"":",",i,s[0]+1,X(s[q]),Y(s[q]));c1=false;}for(int v:U[i].via)if(occV[v]>1){fprintf(o,"%s[%d,0,%.2f,%.2f]",c1?"":",",i,X(v),Y(v));c1=false;}}fprintf(o,"]}");fclose(o);
 double L=0;int V=0;for(auto&u:U){V+=u.via.size();for(auto&s:u.seg)for(size_t i=2;i<s.size();i++)L+=hypot(X(s[i])-X(s[i-1]),Y(s[i])-Y(s[i-1]));}printf("끝 seed %d 남음 %d 비아 %d 길이 %.0f mm %.0fs\n",seed,left,V,L,el());}
