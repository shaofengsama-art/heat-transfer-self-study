#import <AppKit/AppKit.h>
#import <WebKit/WebKit.h>
// 自学版离线排版复测。只给当前书册目录读取权限，不使用 Safari 的资料和窗口。
@interface Proof : NSObject <WKNavigationDelegate>
@property (strong) WKWebView *page;
@property (strong) NSURL *root;
@property (strong) NSString *script;
@property (strong) NSArray<NSString*> *files;
@property (strong) NSArray<NSNumber*> *sizes;
@property NSInteger fileNo;
@property NSInteger sizeNo;
@property BOOL failed;
@end
@implementation Proof
- (void)die:(NSError*)e {NSLog(@"%@",e);exit(3);}
- (void)webView:(WKWebView*)web didFailNavigation:(WKNavigation*)nav withError:(NSError*)error {[self die:error];}
- (void)webView:(WKWebView*)web didFailProvisionalNavigation:(WKNavigation*)nav withError:(NSError*)error {[self die:error];}
- (void)webViewWebContentProcessDidTerminate:(WKWebView*)web {fprintf(stderr,"Web 内容进程结束\n");exit(4);}
- (void)webView:(WKWebView*)web decidePolicyForNavigationAction:(WKNavigationAction*)action decisionHandler:(void (^)(WKNavigationActionPolicy))decision {
 NSURL *u=action.request.URL;
 if([u isFileURL] && [[u URLByStandardizingPath].path hasPrefix:[self.root.path stringByAppendingString:@"/"]])decision(WKNavigationActionPolicyAllow);
 else {NSLog(@"取消非本书目标");decision(WKNavigationActionPolicyCancel);}
}
- (void)loadBook {
 if(self.fileNo>=self.files.count){exit(self.failed?1:0);}
 self.sizeNo=0;
 WKWebViewConfiguration *cfg=[[WKWebViewConfiguration alloc]init];
 cfg.websiteDataStore=[WKWebsiteDataStore nonPersistentDataStore];
 self.page=[[WKWebView alloc]initWithFrame:NSMakeRect(0,0,self.sizes[0].doubleValue,844) configuration:cfg];
 self.page.navigationDelegate=self;
 [self.page loadFileURL:[self.root URLByAppendingPathComponent:self.files[self.fileNo]] allowingReadAccessToURL:self.root];
}
- (void)webView:(WKWebView*)web didFinishNavigation:(WKNavigation*)nav { [self testSize]; }
- (void)testSize {
 if(self.sizeNo>=self.sizes.count){
  self.fileNo++;self.page.navigationDelegate=nil; self.page=nil;[self loadBook];return;
 }
 NSNumber *w=self.sizes[self.sizeNo];
 NSString *file=self.files[self.fileNo];
 [self.page setFrame:NSMakeRect(0,0,w.doubleValue,844)];
 dispatch_after(dispatch_time(DISPATCH_TIME_NOW,400*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
  [self.page callAsyncJavaScript:self.script arguments:@{@"expected":w,@"file":file} inFrame:nil inContentWorld:WKContentWorld.pageWorld completionHandler:^(id obj,NSError *err){
    if(err){[self die:err];return;}
    if(![obj isKindOfClass:NSDictionary.class]){NSLog(@"未取得结果");exit(6);}
    if(![obj[@"pass"] boolValue])self.failed=YES;
    NSData *data=[NSJSONSerialization dataWithJSONObject:obj options:0 error:&err];
    if(!data){[self die:err];return;}
    fwrite(data.bytes,1,data.length,stdout);fputc('\n',stdout);fflush(stdout);
    self.sizeNo++;[self testSize];
  }];
 });
}
@end
int main(int argc,const char **argv) {
 @autoreleasepool{
  if(argc<3)return 2;
  [NSApplication sharedApplication];
  [NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
  Proof *doc=[[Proof alloc]init];
  doc.root=[NSURL fileURLWithPath:[NSString stringWithUTF8String:argv[1]] isDirectory:YES];
  doc.script=[NSString stringWithContentsOfFile:[NSString stringWithUTF8String:argv[2]] encoding:NSUTF8StringEncoding error:nil];
  if(!doc.script.length)return 2;
  doc.files=@[@"开始学习.html",@"实验室/实验图解.html"];
  NSMutableArray *widths=[NSMutableArray array];
  for(int i=3;i<argc;i++) [widths addObject:@(atoi(argv[i]))];
  doc.sizes=widths.count?widths:@[@320,@390,@540,@830,@1280];
  dispatch_after(dispatch_time(DISPATCH_TIME_NOW,180*NSEC_PER_SEC),dispatch_get_main_queue(),^{fprintf(stderr,"排版复测超时\n");exit(7);});
  [doc loadBook];
  [NSApp run];
 }
 return 0;
}
