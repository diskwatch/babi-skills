import Vision; import AppKit
for p in CommandLine.arguments.dropFirst() {
  guard let im = NSImage(contentsOfFile: p), let cg = im.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print(p, "ERR"); continue }
  let r = VNDetectFaceRectanglesRequest(); try? VNImageRequestHandler(cgImage: cg).perform([r])
  let W = Double(cg.width), H = Double(cg.height)
  let s = (r.results ?? []).map { f -> String in let b = f.boundingBox; return String(format: "%.0f,%.0f,%.0f,%.0f", b.minX*W, (1-b.maxY)*H, b.maxX*W, (1-b.minY)*H) }
  print(p, s.joined(separator: " "))
}
