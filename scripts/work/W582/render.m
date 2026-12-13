// Display plain text in panels of twelve packets, with one column per orientation.
#import <AppKit/AppKit.h>
int main(void) {
 @autoreleasepool {
  NSArray *lines = [[NSString stringWithContentsOfFile:@"read.txt" encoding:NSUTF8StringEncoding error:nil] componentsSeparatedByString:@"\n"];
  NSDictionary *attr = @{NSFontAttributeName:[NSFont fontWithName:@"Menlo" size:13],
                         NSForegroundColorAttributeName:NSColor.blackColor};
  for (int page=0; page<8; page++) {
   NSBitmapImageRep *im = [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:NULL
    pixelsWide:2160 pixelsHigh:1060 bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES
    isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
   [NSGraphicsContext setCurrentContext:[NSGraphicsContext graphicsContextWithBitmapImageRep:im]];
   [NSColor.whiteColor setFill]; NSRectFill(NSMakeRect(0,0,2160,1060));
   for (int i=0;i<120;i++) {
    int col=(i/20)%2, line=i%20+20*(i/40);
    [lines[120*page+i] drawAtPoint:NSMakePoint(5+1080*col,1040-17*line-5*(line/10)) withAttributes:attr];
   }
   [[im representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:[NSString stringWithFormat:@"%d.png",page] atomically:NO];
  }
 }
}
