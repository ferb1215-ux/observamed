import PDFKit; import AppKit
let a = CommandLine.arguments; let d = PDFDocument(url: URL(fileURLWithPath: a[1]))!
let out = a[2]; try? FileManager.default.createDirectory(atPath: out, withIntermediateDirectories: true)
let pages = a.count > 3 ? a[3].split(separator: ",").map { Int($0)! } : Array(1...d.pageCount)
for n in pages { let p = d.page(at: n-1)!; let r = p.bounds(for: .mediaBox); let s: CGFloat = 1600 / r.width
  let img = NSImage(size: NSSize(width: r.width*s, height: r.height*s)); img.lockFocus()
  NSColor.white.set(); NSRect(origin: .zero, size: img.size).fill()
  let c = NSGraphicsContext.current!.cgContext; c.scaleBy(x: s, y: s); p.draw(with: .mediaBox, to: c); img.unlockFocus()
  let rep = NSBitmapImageRep(data: img.tiffRepresentation!)!; try! rep.representation(using: .jpeg, properties: [.compressionFactor: 0.82])!.write(to: URL(fileURLWithPath: "\(out)/p\(n).jpg")) }
