// §12.2　独立求解。仅使用标准 C++17，无需 MATLAB 或原书。
// 逐格构造正方形有限体积法，另用正方形双线性 Q1 有限元检验离散方法的影响。
// 未知量均为相对 20 °C 的温升。x=0 置零，其余边界齐次绝热。热流率为 W。
#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using V=vector<double>;
struct Row{
    int size=0;
    array<int,8> other{};
    array<double,8> g{};
    double diag=0,wall=0;
    void link(int id,double value){
        diag+=value;
        for(int i=0;i<size;i++)if(other[i]==id){g[i]+=value;return;}
        if(size==8)throw runtime_error("unexpected topology");
        other[size]=id;g[size++]=value;
    }
    void cold(double value){diag+=value;wall+=value;}
    double operator()(int id,const V& x) const {
        double v=diag*x[id];
        for(int i=0;i<size;i++)v-=g[i]*x[other[i]];
        return v;
    }
};
struct Model {
    int n,nx,ny,N;
    bool fe;
    vector<Row> rows;
    V load,weight;
    Model(int n,bool fe):n(n),nx(n*3+fe),ny(n*2+fe),N(nx*ny),fe(fe),rows(N),load(N),weight(N){}
    void pair(int a,int b,double h){
        bool fixed1=fe&&a%nx==0,fixed2=fe&&b%nx==0;
        if(fixed1&&fixed2)return;
        if(fixed1)rows[b].cold(h);
        else if(fixed2)rows[a].cold(h);
        else{rows[a].link(b,h);rows[b].link(a,h);}
    }
    void make(const string& pattern){
        const double depth=.010;
        auto lam=[&](int i,int j){return pattern[i/n+3*(j/n)]=='1'?10.:1.;};
        for(int j=0;j<2*n;j++)for(int i=0;i<3*n;i++){
            int at=j*nx+i,src=3*(j/n)+i/n;
            double heat=(src==1?.60:src==5?.40:0.)/(n*n);
            double k=lam(i,j);
            if(!fe){
                load[at]=heat;weight[at]=1;
                if(i)pair(at,at-1,depth/(.5/k+.5/lam(i-1,j)));
                else rows[at].cold(depth*k/.5);
                if(j)pair(at,at-nx,depth/(.5/k+.5/lam(i,j-1)));
            }else{
                // 逆时针/顺时针局部编号均可。正方形上精确积分的刚度阵以 λb/6 为因子。
                // 对角为 4，邻角为 -1，对角点为 -2。常热源载荷均分给四个节点。
                array<int,4> v={at,at+1,at+nx+1,at+nx};
                for(int r=0;r<4;r++){
                    weight[v[r]]+=.25;
                    load[v[r]]+=.25*heat;
                    pair(v[r],v[(r+1)%4],depth*k/6);
                    if(r<2)pair(v[r],v[r+2],depth*k/3);
                }
            }
        }
        // 固定温度的节点不参与迭代。若源延伸至冷壁，另将其节点载荷加入冷壁反力。
        if(fe)for(int j=0;j<ny;j++)rows[j*nx].diag=1;
    }
    void run(const string& name){
        V x(N),r(load),z(N),p(N),y(N);
        double direct=0;
        if(fe)for(int i=0;i<N;i+=nx){direct+=r[i];r[i]=0.;}
        auto dot=[](const V& a,const V& b){return inner_product(a.begin(),a.end(),b.begin(),0.0);};
        auto pre=[&](){for(int i=0;i<N;i++)z[i]=r[i]/rows[i].diag;return dot(r,z);};
        double energy=pre();p=z;
        int steps=0;
        for(;steps<4000;){
            ++steps;
            for(int i=0;i<N;i++)y[i]=rows[i](i,p);
            double alpha=energy/dot(p,y);
            for(int i=0;i<N;i++){x[i]+=alpha*p[i];r[i]-=alpha*y[i];}
            if(dot(r,r)<1e-26)break;
            double next=pre(),beta=next/energy;energy=next;
            for(int i=0;i<N;i++)p[i]=z[i]+beta*p[i];
        }
        double cold=direct,err=0;
        for(int i=0;i<N;i++){
            cold+=x[i]*rows[i].wall;
            if(!fe||i%nx!=0)err=max(err,abs(rows[i](i,x)-load[i]));
        }
        if(steps>=4000||!(abs(cold-1.)<3e-10)||err>2e-11)throw runtime_error("residual");
        double mean=dot(weight,x)/(6*n*n),peak=*max_element(x.begin(),x.end());
        if(!(mean>0&&peak>mean))throw runtime_error("invalid temperatures");
        cout<<(fe?"Q1":"FVM")<<','<<name<<','<<n<<','<<mean<<','<<peak<<','<<cold<<','<<err<<','<<steps<<'\n';
    }
};
int main(){
    cout<<"method,pattern,n,mean_rise_K,peak_rise_K,cold_W,max_residual_W,iterations\n"<<setprecision(15);
    string m="001111";
    do{
        for(int n:{1,2,4,8,16,32})for(bool fe:{false,true}){
            Model system(n,fe);system.make(m);system.run(m.substr(0,3)+"/"+m.substr(3,3));
        }
    }while(next_permutation(m.begin(),m.end()));
}
