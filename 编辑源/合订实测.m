// 验证系统 PDFKit 实际读到的书签、页标、链接点击区及目标页内坐标。
#import <Foundation/Foundation.h>
#import <AppKit/AppKit.h>
#import <PDFKit/PDFKit.h>
#include <math.h>
#define CHECK(expr) do {if(!(expr)){fprintf(stderr,"PDFKit 复核失败，行 %d：%s\n",__LINE__,#expr);return 2;}}while(0)
static NSInteger outlineCount(PDFOutline *root,PDFDocument *doc){
 NSInteger count=0;
 for(NSUInteger i=0;i<root.numberOfChildren;i++) {
  PDFOutline *child=[root childAtIndex:i];
  if(!child.label.length||!child.destination.page||[doc indexForPage:child.destination.page]>=doc.pageCount)return -1;
  NSInteger k=outlineCount(child,doc);if(k<0)return -1; count+=k+1;
 }
 return count;
}
int main(int argc,const char **argv){@autoreleasepool{
 CHECK(argc==2);
 PDFDocument *doc=[[PDFDocument alloc] initWithURL:[NSURL fileURLWithPath:[NSString stringWithUTF8String:argv[1]]]];
 CHECK(doc&&!doc.isLocked);
 PDFOutline *root=doc.outlineRoot;
 NSArray *names=@[@"主教材",@"练习册",@"解析册",@"考试复习手册"];
 CHECK(root.numberOfChildren==4);
 NSInteger num=outlineCount(root,doc);CHECK(num>0);
 NSInteger total=0,cross=0,web=0,k=-1,start=-1;
 double maxdiff=0;
 for(NSInteger i=0;i<(NSInteger)doc.pageCount;i++) @autoreleasepool{
  PDFPage *page=[doc pageAtIndex:i];
  CHECK(page.string.length>0);
  if(k<3){
   PDFOutline *part=[root childAtIndex:k+1];
   if([doc indexForPage:part.destination.page]==i){
    k++;start=i; CHECK([part.label isEqualToString:names[k]]);
   }
  }
  CHECK(k>=0);
  NSString *want=[NSString stringWithFormat:@"%@ %ld",names[k],i-start+1];
  if(![page.label isEqualToString:want])NSLog(@"页 %@，预期 %@",page.label,want);
  CHECK([page.label isEqualToString:want]);
  CGFloat h=[page boundsForBox:kPDFDisplayBoxMediaBox].size.height;
  for(PDFAnnotation *a in page.annotations){
   if(![a.type isEqualToString:@"Link"])continue;
   PDFAction *act=a.action;
   if([act isKindOfClass:PDFActionURL.class] || a.URL){web++;continue;}
   CHECK(![act isKindOfClass:PDFActionRemoteGoTo.class]);
   CHECK([act isKindOfClass:PDFActionGoTo.class]||a.destination);
   PDFDestination *d=a.destination?:((PDFActionGoTo *)act).destination;
   int from,to,hop;double x,y,l,t,r,b;
   CHECK(scanf("%d%d%lf%lf%lf%lf%lf%lf%d",&from,&to,&x,&y,&l,&t,&r,&b,&hop)==9);
   CHECK(from==i+1&&d.page&&[doc indexForPage:d.page]+1==to);
   NSRect box=a.bounds;
   double diff[]={d.point.x-x,d.point.y-y,NSMinX(box)-l,NSMaxX(box)-r,h-NSMaxY(box)-t,h-NSMinY(box)-b};
   for(int j=0;j<6;j++){
    maxdiff=fmax(maxdiff,fabs(diff[j]));
    if(!isfinite(diff[j])||fabs(diff[j])>.025){NSLog(@"第 %ld 页到 %d，第 %d 项差 %.6f",i+1,to,j,diff[j]);return 3;}
   }
   total++;cross+=hop;
  }
 }
 int end;CHECK(scanf("%d",&end)==EOF);
 printf("{\"页数\":%lu,\"内部跳转\":%ld,\"跨册转入\":%ld,\"书签\":%ld,\"文献网址\":%ld,\"最大坐标差pt\":%.7f}\n",doc.pageCount,total,cross,num,web,maxdiff);
 return 0;
}}
