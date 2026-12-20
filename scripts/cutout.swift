import Foundation
import Vision
import CoreImage
import ImageIO
import UniformTypeIdentifiers

// usage: cutout <input_dir> <output_dir>
let args = CommandLine.arguments
let inDir = args[1], outDir = args[2]
let ctx = CIContext()
let files = (try! FileManager.default.contentsOfDirectory(atPath: inDir)).filter { $0.hasSuffix(".jpg") }.sorted()
var ok = 0, fail: [String] = []
for f in files {
    let url = URL(fileURLWithPath: inDir + "/" + f)
    let outURL = URL(fileURLWithPath: outDir + "/" + f.replacingOccurrences(of: ".jpg", with: ".png"))
    if FileManager.default.fileExists(atPath: outURL.path) { ok += 1; continue }
    do {
        let handler = VNImageRequestHandler(url: url, options: [:])
        let req = VNGenerateForegroundInstanceMaskRequest()
        try handler.perform([req])
        guard let res = req.results?.first, !res.allInstances.isEmpty else { fail.append(f); continue }
        let buf = try res.generateMaskedImage(ofInstances: res.allInstances, from: handler, croppedToInstancesExtent: false)
        let ci = CIImage(cvPixelBuffer: buf)
        try ctx.writePNGRepresentation(of: ci, to: outURL, format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
        ok += 1
    } catch { fail.append(f + " " + "\(error)") }
}
print("done \(ok)/\(files.count)"); for x in fail { print("FAIL", x) }
