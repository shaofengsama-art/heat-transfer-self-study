% §9–12 辐射、换热器、传质、二维散热设计。离线教学计算，不清空工作区。
equipmentLabRun(fileparts(mfilename('fullpath')));
function equipmentLabRun(base)
root=fullfile(base,'工况');
if ~isfolder(root), mkdir(root); end
screenCalc(root); flowCalc(root); filmCalc(root); gridCalc(root);
end
function exportModel(root,key,d)
f=fopen(fullfile(root,[key '.json']),'w','n','UTF-8');
assert(f>=0,'不能写入工况数据'); closeFile=onCleanup(@()fclose(f));
fprintf(f,'%s\n',jsonencode(d));
end
function screenCalc(root)
% 黑体边界，透明间隙，无支撑导热。未知为屏的两面有效辐射 J 和自身 E_b。
d.sigma=5.670374419e-8; d.Th=500;d.Tc=300;
d.area=.25;
H=d.sigma*d.Th^4; C=d.sigma*d.Tc^4;
d.q0=H-C;d.E=[H C];d.em=[1 .5 .2 .1 .05];
for i=1:numel(d.em)
 e=d.em(i);
 sol=[1 0 -e;0 1 -e;1 1 0]\[(1-e)*H;(1-e)*C;H+C];
 d.Jhot(i)=sol(1);d.Jcold(i)=sol(2);
 d.Ts(i)=(sol(3)/d.sigma)^.25;
 d.q(i)=H-sol(1);d.ratio(i)=d.q(i)/d.q0;
 assert(abs(sol(2)-C-d.q(i))<1e-9 && abs(d.ratio(i)-e/2)<1e-10);
end
% 正方形平行正对，令边长为 1，间距为 s。对差坐标 u,v 作二重积分。
d.gap=[.25 .5 1 1.5 2 4];
for i=1:numel(d.gap)
 s=d.gap(i);
 d.F(i)=4/pi*integral2(@(u,v)(1-u).*(1-v)*s^2./(u.^2+v.^2+s^2).^2,0,1,0,1,'AbsTol',1e-12,'RelTol',1e-11);
end
% 三面漫灰腔。第3面只作重辐射。
F=(ones(3)-eye(3))/2;eps=[.8;.5;0];E=[1000;300;0];
d.J=(eye(3)-diag(1-eps)*F)\(eps.*E);d.net=d.J-F*d.J;
d.T3=(d.J(3)/d.sigma)^.25;
assert(abs(sum(d.net))<1e-8 && abs(d.net(3))<1e-8);
fprintf('Screen: q0 %.8f, q(0.1) %.8f W/m2, Ts %.8f K. Fsquare %.10f. Reradiator %.8f K.\n',d.q0,d.q(4),d.Ts(4),d.F(3),d.T3);
exportModel(root,'shield',d);
end
function flowCalc(root)
% 沿热流体方向用 s=A'/A 积分。逆流在 s=1 处给定冷入口，由线性叠加解出 s=0 冷出口。
d.hotIn=100;d.coldIn=20;d.Ch=2;d.Cc=1; % kW/K
d.s=linspace(0,1,101);
u=[2.5 2.5 2 2]; signC=[1 -1 -1 1];
options=odeset('RelTol',1e-12,'AbsTol',1e-13,'MaxStep',.015);
for k=1:numel(u)
 g=signC(k);H=u(k)*[-1/d.Ch 1/d.Ch;g/d.Cc -g/d.Cc];
 coldLeft=d.coldIn;
 if g<0
  % 2×2 状态变换矩阵，用于施加右端冷入口条件。
  M=expm(H); coldLeft=(d.coldIn-M(2,1)*d.hotIn)/M(2,2);
 end
 [~,v]=ode45(@(~,y)H*y,d.s,[d.hotIn;coldLeft],options);
 delta=v(:,1)-v(:,2);
 a.UA=u(k);a.sign=g;a.hot=v(:,1)';a.cold=v(:,2)';
 a.hotOut=v(end,1);a.coldOut=v(1+(g>0)*(numel(d.s)-1),2);
 a.power=d.Ch*(d.hotIn-a.hotOut);a.eff=a.power/(min(d.Ch,d.Cc)*(d.hotIn-d.coldIn));
 a.lm=(delta(1)-delta(end))/log(delta(1)/delta(end));
 a.residual=max(abs(d.Ch*(v(:,1)-d.hotIn)+g*d.Cc*(v(:,2)-coldLeft)));
 assert(min(delta)>0 && a.residual<1e-8 && abs(a.lm*u(k)-a.power)<1e-8 && abs((a.coldOut-d.coldIn)*d.Cc-a.power)<1e-8);
 d.run(k)=a;
 fprintf('HX case %d: kA=%.2f kW/K, Th,out %.8f, Tc,out %.8f degC, Q %.8f kW, LMTD %.8f K, eps %.8f.\n',k,a.UA,a.hotOut,a.coldOut,a.power,a.lm,a.eff);
end
exportModel(root,'exchanger',d);
end
function filmCalc(root)
% 一维恒厚、定温定压二元气膜。z 从液面向上。正号表示向上。
d.c=40;d.D=2e-5;d.L=.010;d.lo=.30;d.hi=.10;
d.z=0:.01:1;M=d.c*d.D/d.L;
d.counter=M*(d.lo-d.hi);d.line=d.lo+(d.hi-d.lo)*d.z;
% 先以积分求 A 总通量，再从 z=0 沿膜积分摩尔分数。
d.N=M*integral(@(y)1./(1-y),d.hi,d.lo,'RelTol',1e-13);
[~,v]=ode45(@(~,y)-d.N/M*(1-y),d.z,d.lo,odeset('RelTol',1e-12,'AbsTol',1e-14));
d.y=v';d.JA=(1-d.y)*d.N;d.JB=-d.JA;d.Aadv=d.y*d.N;d.Badv=(1-d.y)*d.N;
assert(max(abs(d.JA+d.Aadv-d.N))<1e-13 && max(abs(d.Badv+d.JB))<1e-13 && abs(d.y(end)-d.hi)<1e-11);
fprintf('Film: NA=%.10f mol/m2/s, middle yA=%.8f JA=%.9f advA=%.9f, NB=%.10f.\n',d.N,d.y(51),d.JA(51),d.Aadv(51),d.JB(51)+d.Badv(51));
exportModel(root,'diffusion',d);
end
function gridCalc(root)
% 2×3 设计格，行由顶到底。每设计格内 n*n 有限体积。左端半格热阻，余面绝热。
d.wall=20;d.high=10;d.low=1;d.b=.01;d.w=.01;d.power=[0 .6 0;0 0 .4];
d.n=[1 2 4 8 16 32];
choices=nchoosek(1:6,4);
f=fopen(fullfile(root,'散热设计复核.csv'),'w','n','UTF-8'); closeFile=onCleanup(@()fclose(f));
fprintf(f,'pattern,n,mean_C,max_cell_C,heat_removed_W,residual_W\n');
for i=1:size(choices,1)
 m=zeros(1,6);m(choices(i,:))=1;z=reshape(m,[3 2])';
 code=sprintf('%d%d%d/%d%d%d',m);
 e=struct('name',code,'high',z);
 for j=1:numel(d.n)
  n=d.n(j);nx=3*n;ny=2*n;
  lam=kron(d.low+(d.high-d.low)*z,ones(n));
  src=kron(d.power,ones(n)/n^2);
  id=reshape(1:nx*ny,ny,nx);
  v=id(1:end-1,:);h=id(:,1:end-1);
  I=[v(:);h(:)];J=[v(:)+1;h(:)+ny];G=2*d.b./(1./lam(I)+1./lam(J));
  left=id(:,1);wall=2*d.b*lam(left);
  H=sparse([I;I;J;J;left],[I;J;I;J;left],[G;-G;-G;G;wall],nx*ny,nx*ny);
  u=H\src(:);loss=sum(u(left).*wall);res=max(abs(H*u-src(:)));
  assert(abs(loss-1)<5e-10 && res<1e-10 && min(u)>=0);
  temp=reshape(u,ny,nx)+d.wall;
  [peak,jmax]=max(temp(:));[r,c]=ind2sub(size(temp),jmax);
  e.peak(j)=peak;e.mean(j)=mean(temp(:));e.out(j)=loss;
  if n==1,e.base=temp;end
  if n==8,e.temp=temp;e.peakCell=[r c];end
  fprintf(f,'%s,%d,%.10f,%.10f,%.12f,%.4g\n',code,n,e.mean(j),peak,loss,res);
 end
 d.design(i)=e;
end
[~,d.A]=min(vertcat(d.design.mean));[~,d.B]=min(vertcat(d.design.peak));
for k=[d.A(1) d.B(1)]
 e=d.design(k);
 fprintf('Board %s. mean rises: %s. peak rises: %s K.\n',e.name,sprintf('%.6f ',e.mean-d.wall),sprintf('%.6f ',e.peak-d.wall));
end
assert(all(d.A==d.A(1)) && all(d.B==d.B(1)));
exportModel(root,'layout',d);
end
