% 传热学自学版 §5–8。只用基础 MATLAB。单位 SI，光谱波长另标 μm。
% 全部数据为示教边值问题或给定参数的计算结果。脚本不清空工作区和图窗。
transportLabLocal(fileparts(mfilename('fullpath')));
function transportLabLocal(base)
out = fullfile(base,'工况');
if ~isfolder(out), mkdir(out); end
boundary(out);
banks(out);
condensation(out);
spectra(out);
end
function exportCase(out,key,value)
fh = fopen(fullfile(out,[key '.json']),'w','n','UTF-8');
assert(fh>=0,'Cannot write numerical output');
cleanup = onCleanup(@()fclose(fh));
fprintf(fh,'%s\n',jsonencode(value));
end
function boundary(out)
% 相似解。先以 g''(0)=1 积分，按 g'(∞) 缩放至无穷远速度为 1。
d.nu = 15.06e-6;d.k = .0259;d.U = 4;d.Tw = 30;d.Ta = 10;
d.x = [.075 .150 .300];d.Pr = [.703 1 6.13 .01];
opt = odeset('RelTol',1.e-11,'AbsTol',1.e-13,'MaxStep',.15);
[~,g] = ode45(@(~,y)[y(2);y(3);-.5*y(1)*y(3)],[0 16],[0;0;1],opt);
d.f2 = g(end,2)^(-1.5);
P = d.Pr';
ode = @(~,y)[y(2);y(3);-.5*y(1)*y(3);y(8:11);-.5*y(1)*P.*y(8:11)];
% 低 Pr 下热层较厚，积分到 η=120，并在 η=100 复核尾差。
eta = unique([0:.001:10,10.01:.01:120]);
[et,v] = ode45(ode,eta,[0;0;d.f2;zeros(4,1);ones(4,1)],opt);
assert(abs(v(end,2)-1)<2e-10);
d.slope = 1./v(end,4:7);
theta = v(:,4:7).*d.slope;
assert(max(abs(theta(et==100,:)-1))<1.e-9);
assert(max(abs(theta(:,2)-v(:,2)))<1.e-9);
d.eta99 = zeros(1,4);
for k=1:4
    i = find(theta(:,k)>=.99,1);
    d.eta99(k) = interp1(theta(i-1:i,k),et(i-1:i),.99);
end
d.eta = (0:.05:8);
d.vel = interp1(et,v(:,2),d.eta);
d.theta = interp1(et,theta,d.eta')';
d.Re = d.U*d.x/d.nu;
d.scale = sqrt(d.nu*d.x/d.U);
d.dv = d.eta99(2)*d.scale;
d.dt = d.eta99(1)*d.scale;
d.Nu = d.slope(1)*sqrt(d.Re);
d.h = d.k*d.Nu./d.x;
d.q = d.h*(d.Tw-d.Ta);
d.y = 0:.05:10;
for k=1:3
    z = d.y/1000/d.scale(k);
    d.profile(k,:) = interp1(et,v(:,2),z,'pchip');
    d.cool(k,:) = interp1(et,theta(:,1),z,'pchip');
end
d.airT = d.Tw+(d.Ta-d.Tw)*d.cool;
d.flow = d.U*d.profile;
d.survey = .005:.0025:.3;
d.growth = d.eta99(1:2)'*sqrt(d.nu*d.survey/d.U);
d.local = d.k*d.slope(1)./sqrt(d.nu*d.survey/d.U);
d.avg = 2*d.local;
d.fraction = sqrt(d.survey/.3);
d.approx = .332*d.Pr.^(1/3);
d.bias = 100*(d.approx./d.slope-1);
assert(abs(d.f2-.3320573362)<2e-10 && abs(d.bias(end)-38.65)<.03);
exportCase(out,'windplate',d);
writetable(table(P,d.eta99',d.slope',d.approx',d.bias','VariableNames',...
 {'Pr','eta99T','NuOverSqrtRe','oneThirdApprox','biasPct'}),fullfile(out,'平板相似解.csv'));
fprintf('Plate f2 = %.10f, h(x) = %.6f %.6f %.6f W/(m2 K)\n',d.f2,d.h);
end
function banks(out)
% 横掠管束，正面速度和间隙平均速度。所绘为俯视的局部重复单元。
d.D = .02;d.S1 = .04;d.S2 = [.03 .03 .02];d.U = 3;
d.Pr = .703;d.Prw = .699;d.nu = 15.06e-6;d.k = .0259;
d.gap = d.S1-d.D;
d.slant = sqrt((d.S1/2)^2+d.S2.^2)-d.D;
d.free = [d.gap,min(d.gap,2*d.slant(2:3))];
d.maxU = d.U*d.S1./d.free;
d.Re = d.maxU*d.D/d.nu;
d.C = [.27,.35*(d.S1./d.S2(2:3)).^.2];d.m = [.63 .60 .60];
d.Nu16 = d.C.*d.Re.^d.m*d.Pr^.36*(d.Pr/d.Prw)^.25;
d.Nu5 = .93*d.Nu16;d.h = d.Nu5*d.k/d.D;
assert(all(d.Re>=1e3 & d.Re<=2e5));
assert(all(abs(d.free.*d.maxU-d.U*d.S1)<1.e-12));
exportCase(out,'tubebank',d);
fprintf('Rows = 5, speed = %.6f %.6f %.6f m/s, h = %.5f %.5f %.5f\n',d.maxU,d.h);
end
function condensation(out)
% 饱和表取值见本扫描本印刷页 526、528。100 °C 纯饱和水蒸气，98 °C 等温板。99 °C 饱和液性质由 90、100 °C 插值。
d.t = 100;d.tw = 98;d.rho = 965.3+.9*(958.4-965.3);
d.mu = (314.2+.9*(281.6-314.2))*1e-6;d.k = .675+.9*(.679-.675);
d.rhov = .5982;d.latent = 2256.4e3;d.g = 9.81;d.H = .020;d.W = .040;
d.x = .0001:.0001:d.H;
d.ix = [25 100 200];
d.B = d.rho*(d.rho-d.rhov)*d.g;
d.delta = (4*d.mu*d.k*(d.t-d.tw)*d.x/(d.B*d.latent)).^.25;
d.h = d.k./d.delta;
d.q = d.h*(d.t-d.tw);
d.gamma = d.B*d.delta.^3/(3*d.mu);
d.release = d.gamma*d.W*d.latent;
d.re = 4*d.gamma/d.mu;
d.meanH = 4*d.h/3;
d.minute = d.gamma*d.W*60*1000;
assert(max(abs(d.release-d.meanH.*d.x*d.W*(d.t-d.tw)))<1e-10);
assert(d.re(end)<20);
exportCase(out,'condense',d);
fprintf('Condensate bottom %.7f um, %.6f W, %.6f g/min, Re %.5f\n',1e6*d.delta(end),d.release(end),d.minute(end),d.re(end));
end
function spectra(out)
% 普朗克半球光谱辐射力。横轴 μm，谱密度 W/(m^2 μm)。
d.h = 6.62607015e-34;d.c = 299792458;d.k = 1.380649e-23;
d.sigma = 2*pi^5*d.k^4/(15*d.h^3*d.c^2);
d.c2 = d.h*d.c/d.k*1e6;d.c1 = 2*pi*d.h*d.c^2*1e24;
d.wien = d.c2/fzero(@(x)5*(-expm1(-x))-x,[4 6]);
d.T = [300 450 600];d.total = d.sigma*d.T.^4;d.peak = d.wien./d.T;
d.lam = .1:.1:40;
d.emission = d.c1./(d.lam.^5.*expm1(d.c2./(d.T'*d.lam)));
d.plotPeak = d.c1./(d.peak.^5.*expm1(d.c2./(d.peak.*d.T)));
d.table = [1000 1500 2000 2300 2400 2500 2800 2897.8 3000 3500 3600 3800 3900 4000 4500 4800 5000 5500 5850 6000 7000 7800 8000 10000 12000 15000 20000 30000];
% e^-x 形式避免积分到无穷时的浮点溢出。
kernel = @(z)z.^3.*exp(-z)./(-expm1(-z));
F = @(s)15/pi^4*integral(kernel,d.c2/s,inf,'RelTol',1e-12,'AbsTol',1e-14);
d.F = arrayfun(F,d.table);
d.F8 = arrayfun(F,8*d.T);d.F13 = arrayfun(F,13*d.T);
d.bandFraction = d.F13-d.F8;
d.band = d.total.*d.bandFraction;
for i=1:numel(d.T)
    direct = integral(@(l)d.c1./(l.^5.*expm1(d.c2./(d.T(i)*l))),8,13,'RelTol',1.e-12);
    assert(abs(direct-d.band(i))<1e-7);
end
assert(abs(d.F(d.table==2400)-.1402574)<1e-7);
exportCase(out,'spectrometer',d);
writetable(table(d.table',d.F','VariableNames',{'lambdaT_um_K','fraction'}),fullfile(out,'黑体累计份额.csv'));
fprintf('Spectrum %.6f um K; 300 K, band %.8f W/m2, fraction %.9f\n',d.wien,d.band(1),d.bandFraction(1));
end
