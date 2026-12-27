function fig = plateTemperatureFigure()
%PLATETEMPERATUREFIGURE  §12.2  显示两种散热板的温度场与 15 种排法的温度。
%   数据来自随书 equipmentLab.m。直接运行本函数即可，无需更改工作区。
%   白色虚线是设计块边界，圆圈标出格心最高温度。图下按峰值由低到高排列。
dataFile = fullfile(fileparts(mfilename('fullpath')), '工况', 'layout.json');
d = jsondecode(fileread(dataFile, 'Encoding', 'UTF-8'));
ix = find(d.n == 8, 1);
solutions = d.design;
rankA = d.A(ix); rankB = d.B(ix);
peak = arrayfun(@(s) s.peak(ix), solutions);
areaMean = arrayfun(@(s) s.mean(ix), solutions);
[~, order] = sort(peak);
assert(numel(peak) == 15 && nnz(peak <= 40) == 3);
assert(order(1)==rankB && min(areaMean)==areaMean(rankA));
font = 'PingFang SC';
if ~any(strcmp(listfonts,font))
    font = get(groot,'DefaultAxesFontName');
end
ink = [17 55 61]/255;
tint = [165 56 22; 8 102 95]/255;
fig = figure('Color','white','Name','§12.2  散热板的材料分布与温度场', ...
    'NumberTitle','off','WindowStyle','normal','Units','pixels', ...
    'Position',[84 83 1312 780],'ToolBar','none','MenuBar','none', ...
    'Tag','AIFE-plate-12-2','DefaultTextFontName',font, ...
    'DefaultAxesFontName',font,'DefaultAxesFontSize',14);
titleBox(fig,[0.06 0.931 0.88 0.063], ...
    '二维散热板的材料分布与峰值温度',ink,22,'bold',font)
titleBox(fig,[0.04 0.885 0.92 0.051], ...
    '左边恒温 20 °C，其余面绝热。两处热源固定，交换左上与右下的材料。每块 8 × 8 格。',ink,16,'normal',font)
pal = [29 92 142;56 150 175;147 202 191;243 218 142;231 127 67;158 45 22]/255;
colormap(fig,interp1(20:5:45,pal,linspace(20,45,256)));
selected = [rankA,rankB];
captions = {'● A    110/110    平均温度最低','■ B    010/111    峰值温度最低'};
for k=1:2
    ds = solutions(selected(k)); field = ds.temp;
    assert(max(abs([max(field,[],'all')-ds.peak(ix),mean(field,'all')-ds.mean(ix)])) < 1e-9)
    x0 = .061+.443*(k-1);
    % 轴坐标在三个 10 mm 块的左右实边界之间。图像像素中心对应格心。
    ax = axes(fig,'Position',[x0 .527 .364 .303],'Color','white');
    xc = ((1:24)-.5)*10/8; yc = ((1:16)-.5)*10/8;
    imagesc(ax,xc([1 end]),yc([1 end]), field,[20 45]);
    axis(ax,'image');hold(ax,'on')
    set(ax,'XTick',[],'YTick',[],'Visible','off','YDir','reverse')
    for v=[10,20]
        plot(ax,[v v],[0 20],'w--','LineWidth',1.4)
    end
    plot(ax,[0 30],[10 10],'w--','LineWidth',1.4)
    plot(ax,[0 0],[0 20],'-','Color',[.05 .31 .50],'LineWidth',6,'Clipping','off')
    for row=1:2
        for col=1:3
            value = d.power(row,col);
            if value>0
                text(ax,col*10-5,row*10-5,sprintf('%.2f W',value), ...
                    'HorizontalAlignment','center','BackgroundColor','white', ...
                    'Margin',4,'FontSize',15,'FontWeight','bold','Color',ink)
            end
        end
    end
    rc=ds.peakCell;
    plot(ax,xc(rc(2)),yc(rc(1)),'wo','MarkerSize',13,'LineWidth',4,'Clipping','off')
    plot(ax,xc(rc(2)),yc(rc(1)),'ko','MarkerSize',13,'LineWidth',2,'Clipping','off')
    titleBox(fig,[x0 .836 .364 .044],captions{k},tint(k,:),16,'bold',font)
    status='合格';
    if ds.peak(ix)>40, status='超温'; end
    line1 = sprintf('平均 %.2f °C    峰值 %.2f °C    %s',ds.mean(ix),ds.peak(ix),status);
    titleBox(fig,[x0 .456 .364 .058],line1,tint(k,:),16,'bold',font)
    if k==2
        old=ax.Position;
        scale=colorbar(ax,'Ticks',20:5:45,'FontSize',14,'FontName',font,'Color',ink);
        scale.Position=[.884 .527 .016 .303];
        scale.Label.String='温度 / °C';scale.Label.FontSize=15;
        ax.Position=old;
    end
end
titleBox(fig,[.046 .389 .915 .055], ...
    '15 种排法按峰值升序排列　　实心为峰值，空心为平均　　仅前三种合格',ink,16,'bold',font)
ax=axes(fig,'Position',[.064 .120 .910 .247],'Box','off','Color','white', ...
    'XColor',ink,'YColor',ink,'FontSize',14,'LineWidth',1);
hold(ax,'on')
xlim(ax,[.5 15.5]);ylim(ax,[24 80])
ax.YTick=30:10:80;ax.YGrid='on';ax.GridAlpha=.14;
ylabel(ax,'温度 / °C','FontSize',15)
yline(ax,40,'--','Color',[.14 .39 .53],'LineWidth',1.8)
text(ax,13.2,36.1,'上限 40 °C','Color',[.09 .31 .45],'FontSize',14)
for i=1:15
    j=order(i);color=ink;shape='o';
    if j==rankA
        color=tint(1,:);
    elseif j==rankB
        color=tint(2,:);shape='s';
    end
    plot(ax,[i i],[areaMean(j) peak(j)],'-','Color',.45+.55*color,'LineWidth',3)
    plot(ax,i,areaMean(j),'Marker',shape,'Color',color,'MarkerFaceColor','white', ...
        'MarkerSize',8,'LineWidth',1.8)
    plot(ax,i,peak(j),'Marker',shape,'Color',color,'MarkerFaceColor',color, ...
        'MarkerSize',9,'LineWidth',1.8)
    if i==3 || i==4
        text(ax,i,46.1,sprintf('%.2f',peak(j)),'FontSize',14,'Color',ink, ...
            'HorizontalAlignment','center')
    end
    if j==rankA || j==rankB
        mark='A';
        if j==rankB, mark='B'; end
        text(ax,i,max(peak(j),40)+5.8,mark,'FontSize',16,'FontWeight','bold', ...
            'HorizontalAlignment','center','Color',color)
    end
end
ax.XTick=1:15;ax.XTickLabel={solutions(order).name};xtickangle(ax,0)
titleBox(fig,[.032 .004 .936 .058], ...
    '排法按上排、下排顺序读。1 为高导热，0 为低导热。上图黑圈标热点。MATLAB 稳态计算，非实测。',ink,14,'normal',font)
drawnow
end

function titleBox(fig,pos,label,color,sz,weight,font)
annotation(fig,'textbox',pos,'String',label,'HorizontalAlignment','center', ...
    'VerticalAlignment','middle','FontSize',sz,'FontName',font,'FontWeight',weight, ...
    'Interpreter','none','Margin',0,'EdgeColor','none','Color',color);
end
