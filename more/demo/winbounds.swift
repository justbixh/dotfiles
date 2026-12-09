// prints "x y w h" (points, global, top-left origin) of the biggest on-screen window of pid argv[1]
import CoreGraphics
let pid = Int(CommandLine.arguments[1])!
let list = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as! [[String: Any]]
var best: (Double, Double, Double, Double)? = nil
for w in list where (w[kCGWindowOwnerPID as String] as? Int) == pid {
    guard let b = w[kCGWindowBounds as String] as? [String: Double], (w[kCGWindowLayer as String] as? Int) == 0 else { continue }
    let r = (b["X"]!, b["Y"]!, b["Width"]!, b["Height"]!)
    if best == nil || r.2 * r.3 > best!.2 * best!.3 { best = r }
}
if let b = best { print(Int(b.0), Int(b.1), Int(b.2), Int(b.3)) } else { exit(1) }
