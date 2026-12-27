// 单相、定物性，或单侧全程恒温相变。小温差用 log1p/expm1 避免相近数相减。
// 与正文和工具共用。所有绘图顶点由 辐射与设备复算.py 以另一组式子核对。
const HX=(()=>{
 const {log,log1p,expm1,sqrt,hypot,abs,tanh,min,max}=Math
 const flows=['逆流','叉流双不混','叉流小侧混','叉流大侧混','一壳两管程','顺流']
 const ratios=[.2,.5,1,1.5,2,4]
 function check(ok,s){if(!ok)throw new RangeError(s)}
 function lm(a,b){
   check(a>0&&b>0,'端温差须为正，请核对流向和端温。')
   if(a===b)return a
   let u=min(a,b),v=max(a,b)
   return (v-u)/log1p((v-u)/u)
 }
 const pm=r=>2/(1+r+hypot(1,r))
 function f(p,r){
   check(r>=0&&p>=0&&p<pm(r),'这组端温超过一壳两管程的可行范围。')
   if(p===0||r===0)return 1
   let d=hypot(1,r),x=p/(1-p),z=p*d/(2-p*(1+r)),B=r===1?x:log1p((1-r)*x)/(1-r)
   check(z<1,'过于接近面积无穷大的极限，请降低目标温差。')
   return min(1,d*B/(log1p(z)-log1p(-z)))
 }
 const U=x=>-expm1(-x),V=x=>-log1p(-x)
 function top(m,c){
   check(Number.isInteger(m)&&m>=0&&m<6&&c>=0&&c<=1,'流路或热容量流率比无效。')
   if(c===0)return 1
   return [1,1,U(1/c),U(c)/c,pm(c),1/(1+c)][m]
 }
 function eff(m,n,c){
   const limit=top(m,c)
   check(n>=0&&Number.isFinite(n),'NTU 应为有限非负数。')
   if(!n)return 0
   if(!c)return U(n)
   let v=0
   if(m===0){
     const u=U((1-c)*n)
     v=c===1?n/(1+n):u/(1-c+c*u)
   }else if(m===1)v=U(n**.22*U(c*n**.78)/c)
   else if(m===2)v=U(U(c*n)/c)
   else if(m===3)v=U(c*U(n))/c
   else if(m===4){const d=hypot(1,c);v=2/(1+c+d/tanh(d*n/2))}
   else v=U((1+c)*n)/(1+c)
   return min(v,limit)
 }
 function inv(m,e,c){
   check(e>=0&&e<top(m,c),'目标效能达到或超过此流路上限，有限面积无法实现。')
   if(!e)return 0
   if(!c)return V(e)
   if(m===0)return c===1?e/(1-e):log1p((1-c)*e/(1-e))/(1-c)
   if(m===2)return V(c*V(e))/c
   if(m===3)return V(V(c*e)/c)
   if(m===4){let d=hypot(1,c);return log1p(2*d*e/(2-(1+c+d)*e))/d}
   if(m===5)return V((1+c)*e)/(1+c)
   let l=0,h=1
   while(eff(m,h,c)<e&&h<1e18)h*=2
   check(eff(m,h,c)>=e,'已超出近似式适用的数值范围。')
   for(let i=0;i<85;i++){let n=(l+h)/2;if(eff(m,n,c)<e)l=n;else h=n}
   return (l+h)/2
 }
 function chart(r){
   // 末段参数加密，边界上的空心点只表示极限。
   return Array.from({length:181},(_,i)=>{let p=pm(r)*(1-(1-i/181)**4);return [p,f(p,r)]})
 }
 function ntu(m,c){return Array.from({length:151},(_,i)=>[i/25,eff(m,i/25,c)])}
 return {flows,ratios,lm,pm,f,eff,top,inv,chart,ntu}
})()
