// Busca A* para completar uma hipótese geométrica entre ilhas, sem atravessar
// a faixa livre entre os domínios da foto. Não é uma regra de projeto industrial.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <queue>
#include <vector>
using namespace std;
namespace {
constexpr int S=20, W=100*S+1, H=75*S+1, N=W*H;
struct Obj { double kind,face,ax,ay,bx,by,rad,net; }; // retângulo ou cápsula
struct Node{int id,g,f;bool operator<(const Node&o)const {
    if(f!=o.f)return f>o.f;
    if(g!=o.g)return g<o.g;
    return id>o.id;
}};
int X(int i){return i%W;} int Y(int i){return (i%N)/W;}
int h(int a,int b){
    int x=abs(X(a)-X(b)),y=abs(Y(a)-Y(b));
    return max(x,y)*10+min(x,y)*4;
}
vector<float> free_d(2*N);
vector<uint8_t> via_ok(N);
vector<int> cost(2*N), previous(2*N);
int gen;
vector<int> run(2*N);
void block(const Obj &r,int net){
    const bool mine=r.net==net;
    if(mine && r.kind==1)return;
    double ux=r.bx-r.ax,uy=r.by-r.ay;
    double dd=ux*ux+uy*uy;
    double limit=r.rad+1.07;
    int x1=max(0,int((min(r.ax,r.bx)-limit)*S)),x2=min(W-1,int((max(r.ax,r.bx)+limit)*S)+1);
    int y1=max(0,int((min(r.ay,r.by)-limit)*S)),y2=min(H-1,int((max(r.ay,r.by)+limit)*S)+1);
    for(int j=y1;j<=y2;++j)for(int i=x1;i<=x2;++i){
        double x=i*0.05,y=j*0.05;
        double dx,dy;
        if (r.kind==0){
            dx=max({r.ax-x,x-r.bx,0.});dy=max({r.ay-y,y-r.by,0.});
        }else{
            double t=dd<1e-8?0.:clamp(((x-r.ax)*ux+(y-r.ay)*uy)/dd,0.,1.);
            dx=x-r.ax-ux*t;dy=y-r.ay-uy*t;
        }
        float d=sqrt(dx*dx+dy*dy)-r.rad;
        int a=j*W+i;
        if(r.kind!=1 && d<(mine?0.42f:.61f))via_ok[a]=0;
        if(mine)continue;
        if(int(r.face)&1)free_d[a]=min(free_d[a],d);
        if(int(r.face)&2)free_d[a+N]=min(free_d[a+N],d);
    }
}
}
// camada 1 frente, 2 verso, 3 furo metalizado. A função devolve apenas cantos.
extern "C" int route(const Obj* obj,int count,int net,int sec,
             double xs,double ys,int l1,double xe,double ye,int l2,
             double wd,double* out,int maxn,int limit){
    fill(free_d.begin(),free_d.end(),1.5f);
    fill(via_ok.begin(),via_ok.end(),1);
    for(int i=0;i<count;i++)block(obj[i],net);
    const float clearance=.241f+wd*.5f;
    const int start=lround(xs*S)+W*lround(ys*S),end=lround(xe*S)+W*lround(ye*S);
    priority_queue<Node> heap;
    gen++;
    for(int j:{0,1})if(l1&(1<<j)){
        int i=start+j*N;
        if(free_d[i]<clearance)continue;
        previous[i]=-1;cost[i]=0;run[i]=gen;heap.push({i,0,h(i,end)});
    }
    int vis=0;
    while(!heap.empty()){
        auto [i,g,f]=heap.top();heap.pop();
        if(cost[i]!=g)continue;
        if(++vis>limit)break;
        int mask=1<<(i/N);
        if(i%N==end && (l2&mask)){
            int last=0,k=0;
            while(i>=0){
                int next=previous[i];
                if(next<0||i-next!=last){
                    if(k>=maxn)return 0;
                    out[3*k]=X(i)*.05;out[3*k+1]=Y(i)*.05;out[3*k+2]=1<<(i/N);k++;
                }
                last=i-next;i=next;
            }
            return k;
        }
        for(int dir:{1,-1,W,-W,W+1,W-1,-W-1,1-W,N}){
            int j=i+dir;
            if(dir==N)j=i<N?i+N:i-N;
            if(j<0||j>=2*N||j==previous[i]||free_d[j]<clearance)continue;
            if(dir==N && (!via_ok[i%N]||free_d[i]<.61||free_d[j]<.61))continue;
            int x=X(j),y=Y(j);
            if(x<12||x>=W-12||y<12||y>=H-12)continue;
            if(x>1500 && (y<.65*(x-1500)+13))continue;
            if(x>1900&&y>644&&y<1035)continue;
            int line=clamp(1400-x,535,742);
            if(sec?(y>line-42):(y<line+42))continue;
            if(sec && x>860 && y>498)continue;
            int dg=(abs(dir)==1||abs(dir)==W)?10:14;
            if(previous[i]!=-1&&i-previous[i]!=dir)dg+=54;
            if(free_d[j]<clearance+.12)dg+=3;
            if(free_d[j]<clearance+.03)dg+=8;
            if(dir==N)dg=1080;
            int ng=g+dg;
            if(run[j]!=gen||cost[j]>ng){
                run[j]=gen;previous[j]=i;cost[j]=ng;
                int rem=h(j,end)+(l2&(1<<(j/N))?0:960);
                heap.push({j,ng,ng+rem});
            }
        }
    }
    return 0;
}
