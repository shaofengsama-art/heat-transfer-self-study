% HEATLAB 传热学自学版的示教计算。无工具箱依赖，不改动工作区或图窗。
% 直接运行本文件。单位为 m, s, kg, W, K，温度显示用摄氏度。
% 数据与绘图程序分开，课堂断网可直接重放预计算结果。
heatLabLocal(fileparts(mfilename('fullpath')));

function heatLabLocal(base)
out = fullfile(base,'工况');
if ~isfolder(out), mkdir(out); end
% 实验 A：两侧空气保持恒温，改变室外表面传热系数。
w.h = [10,20,40];
w.area = 8;
w.rIn = 1/10;
w.rWall = 0.20/0.8;
w.q = (24-4)./(w.rIn+w.rWall+1./w.h);
w.temps = [24+zeros(3,1),24-w.rIn*w.q',4+w.q'./w.h',4+zeros(3,1)];
w.power = w.area*w.q;
w.drops = -diff(w.temps,1,2);
assert(max(abs(sum(w.drops,2)-20))<1e-12);
w.rExtra = 0.04/0.04;
w.insQ = 20/(w.rIn+w.rWall+w.rExtra+1/20);
w.insTemps = [24,24-w.insQ*cumsum([w.rIn,w.rWall,w.rExtra,1/20])];
fprintf('Wall: %.5f W, %.5f W with insulation.\n',w.power(2),w.insQ*w.area);
toFile(out,'wall',w);
% 实验 B：板厚 40 mm，中心对称，外表面对流。半板 N 个区间。
% 短时段单独加密输出；时间上用矩阵指数精确推进空间离散系统。
tau = unique([0:.02:1,1.1:.1:8,8.2:.2:30,30.5:.5:80,81:400]);
s = halfplate(400,tau);
coarse = halfplate(200,tau);
I = ismember(tau,[20,80,200]);
s.deltaGrid = max(abs(s.core(I)-coarse.core(I)));
assert(s.deltaGrid<1e-4 && s.energyCheck<1e-8);
assert(all(s.core>=s.skin-1e-8) && min(s.skin)>20 && max(s.core)<100.00001);
assert(max(abs(s.core(I) - (20+80*[.999750955,.950641779,.772526383])))<1e-4);
fprintf('Plate: seconds, core, skin, volume mean, fraction of initial excess removed\n');
disp([tau(I)',s.core(I)',s.skin(I)',s.mean(I)',1-(s.mean(I)'-20)/80]);
fprintf('400 vs 200 intervals at 3 times, core max %.3g K; heat-balance residual %.3g\n',s.deltaGrid,s.energyCheck);
toFile(out,'bath',s);
writetable(table(tau',s.core',s.skin',s.mean',s.outkJ', ...
    'VariableNames',{'time_s','core_C','surface_C','volumeMean_C','Qout_kJ_per_m2'}), ...
    fullfile(out,'cooling.csv'));
% 实验 C：十片直肋。每片细分为 200 格，端部绝热，根部给温。
f = straightFin;
fprintf('Fins: base only %.4f W, ten fins %.4f W, tip %.4f degC.\n',f.power(1),f.power(end),f.curve(end));
toFile(out,'fin',f);
% 实验 D：12 cm 棒形发热体。比较稳态解析解、离散解和显式两步。
r = heatedBar;
toFile(out,'rod',r);
% 实验 E：高温电线外包隔热层。每米长热阻，固定线芯表面温度。
z.radius = [2,3,4,6,9.843,12,16,20]; % mm
z.hot = 80; z.air = 20; z.h = 15; z.k = 0.06;
z.rCrit = z.k/z.h*1000;
z.q = (z.hot-z.air)./(log(z.radius/2)/(2*pi*z.k)+1000./(2*pi*z.h*z.radius));
z.rEqual = fzero(@(x) log(x/2)/(2*pi*z.k)+1000/(2*pi*z.h*x)-1000/(4*pi*z.h),[5,12]);
assert(abs(z.rEqual-9.843)<.001);
toFile(out,'wire',z);
extraApparatus(out);
annularCase(out);
fprintf('Wire: r_eq = %.6f mm. All cases passed.\n',z.rEqual);
end

function b = halfplate(N,t)
b.L = 0.020; b.k = 2; b.h = 100; b.rhoCp = 2e6;
b.Ti = 100; b.Tw = 20; b.Bi = b.h*b.L/b.k; b.N = N;
dx = b.L/N; b.t = t; b.Fo = t*(b.k/b.rhoCp)/b.L^2;
% 每 m² 大面，两个端点控制体体积取半。C dθ/dτ = -Kθ，θ = T-Tw。
vol = dx*[.5;ones(N-1,1);.5];
C = b.rhoCp*vol;
D = diff(speye(N+1),1,1);
K = b.k/dx*(D'*D); K(end,end) = K(end,end)+b.h;
% 令 v=√C θ，得到对称矩阵。广义特征分解后逐模态演化。
S = spdiags(1./sqrt(C),0,N+1,N+1);
[V,g] = eig(full(S*K*S),'vector');
V = S*V;
a = V'*(C*(b.Ti-b.Tw));
decay = exp(-g*t);
excess = V*(a.*decay);
Qone = b.h*(V(end,:).*(a./g)')*(-expm1(-g*t));
b.energyCheck = max(abs(Qone-(b.Ti-b.Tw)*sum(C)+C'*excess))/((b.Ti-b.Tw)*sum(C));
b.outkJ = 2*Qone/1000; % 一平方米板（上、下两面合计）
b.core = b.Tw+excess(1,:); b.skin = b.Tw+excess(end,:);
b.mean = b.Tw+vol'*excess/b.L;
idx = 1:(N/40):(N+1);
b.xmm = (idx-1)*dx*1000;
b.field = round(b.Tw+excess(idx,:)',5);
end

function f = straightFin
f.L = .05; f.w = .05; f.d = .002; f.P = 2*(f.w+f.d);
f.Ac = f.w*f.d; f.base = .01; f.h = 40; f.k = 200; f.Tb = 75; f.Ta = 25;
N = 200; dx = f.L/N; f.mm = (0:N)*dx*1000;
f.m = sqrt(f.h*f.P/(f.k*f.Ac));
G = f.k*f.Ac/dx;
% 根部不作为未知，末端半格的侧面积也取半。
a = [-ones(N,1),2*ones(N,1),-ones(N,1)];
K = G*spdiags(a,-1:1,N,N); K(N,N) = G;
H = f.h*f.P*dx*[ones(N-1,1);.5];
y = (K+spdiags(H,0,N,N))\[G*(f.Tb-f.Ta); zeros(N-1,1)];
f.curve = [f.Tb;f.Ta+y];
ref = f.Ta+(f.Tb-f.Ta)*cosh(f.m*(f.L-f.mm'/1000))/cosh(f.m*f.L);
f.errorK = max(abs(f.curve-ref));
f.heat = G*(f.Tb-f.Ta-y(1))+.5*f.h*f.P*dx*(f.Tb-f.Ta);
f.eta = tanh(f.m*f.L)/(f.m*f.L);
f.count = [0 1 5 10];
f.power = f.count*f.heat+(f.base-f.count*f.Ac)*f.h*(f.Tb-f.Ta);
f.side = f.count*f.heat;
assert(f.errorK<.0001 && abs(f.heat-f.eta*f.h*f.P*f.L*(f.Tb-f.Ta))<.0001);
end

function r = heatedBar
r.L = .12; r.A = .01; r.k = 12; r.rhoCp = 2.4e6; r.s = 40000;
r.tLeft = 80; r.tRight = 20; r.dx = r.L/4;
r.G = r.k*r.A/r.dx;
r.source = r.s*r.A*r.dx;
r.x = 0:r.dx:r.L; r.T0 = linspace(r.tLeft,r.tRight,5);
r.exact = r.T0+r.s/(2*r.k)*r.x.*(r.L-r.x);
K = r.G*[2,-1,0;-1,2,-1;0,-1,2];
rhs = r.G*[r.tLeft;0;r.tRight]+r.source;
r.T = [r.tLeft,(K\rhs)',r.tRight];
r.leftIn = r.G*(r.T(1)-r.T(2))-r.source/2;
r.rightOut = r.G*(r.T(4)-r.T(5))+r.source/2;
assert(norm(r.T-r.exact,Inf)<1e-11 && abs(r.leftIn+r.s*r.A*r.L-r.rightOut)<1e-10);
r.dt = 45; r.F = r.k/r.rhoCp*r.dt/r.dx^2;
r.steps = zeros(41,5); r.steps(1,:) = r.T0;
for j = 2:41
    prev = r.steps(j-1,2:4)';
    next = prev+r.dt/(r.rhoCp*r.A*r.dx)*(rhs-K*prev);
    r.steps(j,:) = [r.tLeft,next',r.tRight];
end
r.gs = zeros(21,3); r.jac = r.gs; r.res = r.gs;
r.gs(1,:) = r.T0(2:4); r.jac(1,:) = r.gs(1,:);
for j = 1:21
    r.res(j,:) = (rhs-K*r.gs(j,:)')';
    if j==21, break; end
    r.gs(j+1,:) = (tril(K)\(rhs-triu(K,1)*r.gs(j,:)'))';
    r.jac(j+1,:) = r.jac(j,:)+(rhs-K*r.jac(j,:)')'/(2*r.G);
end
fprintf('Rod: left %.3f W, right %.3f W, generated %.3f W.\n',r.leftIn,r.rightOut,r.s*r.A*r.L);
end

function toFile(out,key,value)
fp = fopen(fullfile(out,[key,'.json']),'w','n','UTF-8');
assert(fp~=-1,'Cannot open model output');
cleanup = onCleanup(@()fclose(fp));
fprintf(fp,'%s\n',jsonencode(value));
end

function extraApparatus(out)
% 案例 F，表 0.2-A 是教学设定值，只作差分，不反称实验或温度场正解。
v.mm = [0 10 20]; v.minutes = [0 1 2]; v.T = [71 55 46;80 65 55;88 75 64];
v.grad = diff(v.T,1,2)./diff(v.mm*1e-3);
v.rate = diff(v.T,1,1)./diff(v.minutes'*60);
assert(v.grad(2,1)==-1500 && abs(v.rate(2,2)-1/6)<1e-12);
toFile(out,'oven',v);
% 案例 G，量热杯，两分钟内用平均散热功率表示漏热。
c.T0 = 20; c.C = 0.2*4200+60; c.dt = 120; c.power = 90;
c.loss = [0 15 30]; c.rise = (c.power-c.loss)*c.dt/c.C;
c.final = c.T0+c.rise; c.stored = c.C*c.rise;
assert(all(c.final==[32 30 28]));
toFile(out,'cup',c);
% 案例 H，受控单面，周围大环境的辐射温度固定为 300 K。
u.Ts = 320; u.Tr = 300; u.Tair = [300 300 330]; u.h = [6 0 6];
u.area = .5; u.emiss = .80; u.sigma = 5.670374419e-8;
u.rad = u.area*u.emiss*u.sigma*(u.Ts^4-u.Tr^4);
u.conv = u.area*u.h.*(u.Ts-u.Tair);
u.required = u.rad+u.conv;
assert(abs(u.rad-54.114)<.05);
toFile(out,'vacuum',u);
% 案例 I，等厚二维导热薄板，正弦顶边，左、右、下边恒温。
% 节点从左下角数起。内部 99×99，用五点格式解稳态 Laplace 方程。
N = 100; n = N-1;
v = ones(n,1); L = spdiags([-v,2*v,-v],-1:1,n,n);
K = kron(speye(n),L)+kron(L,speye(n));
t = linspace(0,1,N+1);
B = zeros(n);
B(end,:) = 50*sin(pi*t(2:end-1));
theta = zeros(N+1);
theta(end,:) = 50*sin(pi*t);
theta(2:end-1,2:end-1) = reshape(K\B(:),n,n);
exact = 50*sinh(pi*t')/sinh(pi)*sin(pi*t);
p.N = N; p.maxK = max(abs(exact-theta),[],'all');
p.side = .20; p.cx = [.25 .50 .50]; p.cy = [.50 .50 .75];
ind = sub2ind(size(theta),1+round(N*p.cy),1+round(N*p.cx));
p.T = 20+theta(ind);
p.ref = 20+exact(ind);
p.field = round(20+theta(1:2:end,1:2:end),4);
assert(p.maxK<.002 && abs(p.T(2)-29.96)<.01);
toFile(out,'square',p);
% 案例 J，短时理想接触；模拟皮肤，非人体实测。
z.hot = 33; z.sample = [15 20 33 40]; z.eHot = 1200;
z.e = [20000,400];
z.interface = (z.eHot*z.hot+z.sample'*z.e)./(z.eHot+z.e);
assert(abs(z.interface(2,1)-20.735849)<1e-5 && abs(z.interface(2,2)-29.75)<1e-10);
toFile(out,'touch',z);
fprintf('Square sheet, FDM %.6f C, series %.6f C, max grid diff %.6g K\n',p.T(2),p.ref(2),p.maxK);
end


function annularCase(out)
% 环肋沿径向有限体积法，包含两个端点半环，外端绝热。
q.r1 = .01; q.r2 = .03; q.d = .001;
q.k = 200; q.h = 50; q.Tb = 80; q.Ta = 20;
q.N = [2 4 8 16 32 64 128]; q.m = sqrt(2*q.h/(q.k*q.d));
q.ideal = 2*pi*(q.r2^2-q.r1^2)*q.h*(q.Tb-q.Ta);
q.eta = zeros(size(q.N)); q.power = q.eta; q.tip = q.eta;
q.residual = q.eta;
for j = 1:numel(q.N)
    n = q.N(j);
    r = linspace(q.r1,q.r2,n+1)';
    rf = (r(1:end-1)+r(2:end))/2;
    G = q.k*2*pi*q.d*rf/(r(2)-r(1));
    H = 2*pi*q.h*diff([q.r1;rf;q.r2].^2);
    D = diff(speye(n+1),1,1);
    K = D'*spdiags(G,0,n,n)*D + spdiags(H,0,n+1,n+1);
    z = q.Tb-q.Ta;
    excess = [z;K(2:end,2:end)\(-K(2:end,1)*z)];
    q.power(j) = H'*excess;
    q.tip(j) = q.Ta+excess(end);
    q.eta(j) = q.power(j)/q.ideal;
    q.residual(j) = abs(H(1)*z+G(1)*(z-excess(2))-q.power(j));
    if n==4
        q.G = G'; q.H = H'; q.T = (q.Ta+excess)';
        q.rmm = r'*1000;
    end
end
% 独立解析校核。外缘导数为零，用 I_0、K_0 的线性组合构造温度。
a = q.m*q.r1; b = q.m*q.r2;
pair = [besselk(1,b);besseli(1,b)];
v = [besseli(0,a),besselk(0,a)]*pair;
slope = q.m*[besseli(1,a),-besselk(1,a)]*pair/v;
q.ref = -q.k*2*pi*q.r1*q.d*(q.Tb-q.Ta)*slope;
q.tipRef = q.Ta+(q.Tb-q.Ta)*[besseli(0,b),besselk(0,b)]*pair/v;
assert(max(q.residual)<1e-9 && abs(q.power(end)-q.ref)<.0001);
fprintf('Annular fin: exact %.7f W, grid 128 %.7f W, tip %.7f C\n',q.ref,q.power(end),q.tipRef);
toFile(out,'annular',q);
end

