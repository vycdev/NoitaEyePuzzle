import Foundation
import AVFoundation
import AppKit

// Inspect the public promotional clip with Apple's existing media decoder.
let input = URL(fileURLWithPath: CommandLine.arguments[1])
let output = URL(fileURLWithPath: CommandLine.arguments[2], isDirectory: true)
let asset = AVURLAsset(url: input)
let seconds = CMTimeGetSeconds(asset.duration)
let generator = AVAssetImageGenerator(asset: asset)
generator.appliesPreferredTrackTransform = true
generator.requestedTimeToleranceBefore = .zero
generator.requestedTimeToleranceAfter = .zero
try FileManager.default.createDirectory(at: output, withIntermediateDirectories: true)
for tick in 0..<Int(ceil(seconds * 2)) {
    let time = CMTime(seconds: Double(tick)/2, preferredTimescale: 600)
    do {
        let cg = try generator.copyCGImage(at: time, actualTime: nil)
        if let data = NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:]) {
            try data.write(to: output.appendingPathComponent(String(format: "frame_%03d.png", tick)))
        }
    } catch { print("frame \(tick): \(error)") }
}
print("duration_seconds=\(seconds); sample_spacing_seconds=0.5")
