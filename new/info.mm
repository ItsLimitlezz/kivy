#import <Foundation/Foundation.h>
#import <ImageIO/ImageIO.h>
int main(int c, char **v) {
  NSLog(@"types %@", [(NSArray *)CGImageSourceCopyTypeIdentifiers() componentsJoinedByString:@" "]);
  for (int i = 1; i < c; i++) {
    CGImageSourceRef s = CGImageSourceCreateWithURL((CFURLRef)[NSURL fileURLWithPath:@(v[i])], NULL);
    NSLog(@"INFO %s type %@ count %zu primary %zu", v[i], CGImageSourceGetType(s), CGImageSourceGetCount(s), CGImageSourceGetPrimaryImageIndex(s));
  }
}
