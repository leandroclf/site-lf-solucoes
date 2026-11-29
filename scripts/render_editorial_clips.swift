// Render the original LF editorial clips on macOS (Swift, AppKit, FFmpeg).
// Usage from repository root: swift scripts/render_editorial_clips.swift /path/to/ffmpeg
import AppKit
import CoreText

struct Story: Decodable {
    let title: String
    let steps: [[String]]
    let video: String?
}

let stories = try JSONDecoder().decode([String: Story].self, from: Data(contentsOf: URL(fileURLWithPath: "data/editorial-media.json")))
let width = 960, height = 540, fps: Int32 = 24, scene = 108
func color(_ r: CGFloat, _ g: CGFloat, _ b: CGFloat) -> CGColor { CGColor(red: r, green: g, blue: b, alpha: 1) }
let paper = color(0.965, 0.953, 0.922)
let ink = color(0.067, 0.149, 0.239)
let muted = color(0.27, 0.34, 0.42)
let pale = color(0.83, 0.85, 0.86)
let amber = color(0.94, 0.71, 0.36)
let light = color(0.95, 0.97, 0.98)

func render(_ story: Story, to url: URL) throws {
    let stageCount = story.steps.count
    let frames = stageCount * scene
    let temp = url.deletingLastPathComponent().appendingPathComponent(".\(url.lastPathComponent)")
    if FileManager.default.fileExists(atPath: temp.path) { try FileManager.default.removeItem(at: temp) }
    let encoder = Process()
    encoder.executableURL = URL(fileURLWithPath: CommandLine.arguments[1])
    encoder.arguments = ["-v", "error", "-f", "rawvideo", "-pixel_format", "bgra", "-video_size", "\(width)x\(height)",
                         "-framerate", "\(fps)", "-i", "-", "-c:v", "libx264", "-profile:v", "baseline",
                         "-pix_fmt", "yuv420p", "-crf", "23", "-movflags", "+faststart", "-an", temp.path]
    let pipe = Pipe()
    encoder.standardInput = pipe
    try encoder.run()
    let stride = width * 4
    let byteCount = stride * height
    let rgb = CGColorSpaceCreateDeviceRGB()
    for frame in 0..<frames {
        let ctx = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: stride,
                            space: rgb, bitmapInfo: CGBitmapInfo.byteOrder32Little.rawValue | CGImageAlphaInfo.premultipliedFirst.rawValue)!
        func rect(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat, _ fill: CGColor) {
            ctx.setFillColor(fill)
            ctx.fill(CGRect(x: x, y: CGFloat(height) - y - h, width: w, height: h))
        }
        func line(_ value: String, _ font: NSFont, _ fill: CGColor) -> CTLine {
            CTLineCreateWithAttributedString(NSAttributedString(string: value, attributes: [.font: font, .foregroundColor: fill]))
        }
        func label(_ value: String, _ x: CGFloat, _ y: CGFloat, _ font: NSFont, _ fill: CGColor, _ maxWidth: Double = 850) {
            var row = "", offset: CGFloat = 0
            func draw(_ str: String) {
                ctx.textMatrix = .identity
                ctx.textPosition = CGPoint(x: x, y: CGFloat(height) - y - offset)
                CTLineDraw(line(str, font, fill), ctx)
                offset += font.pointSize * 1.28
            }
            for word in value.split(separator: " ") {
                let candidate = row.isEmpty ? String(word) : row + " " + word
                if !row.isEmpty && CTLineGetTypographicBounds(line(candidate, font, fill), nil, nil, nil) > maxWidth {
                    draw(row); row = String(word)
                } else { row = candidate }
            }
            if !row.isEmpty { draw(row) }
        }
        let i = frame / scene, p = CGFloat(frame % scene + 1) / CGFloat(scene)
        rect(0, 0, 960, 540, paper)
        rect(56, 31, 848, 3, amber)
        label("LF SOLUÇÕES  /  EXEMPLO ILUSTRATIVO", 56, 62, .monospacedSystemFont(ofSize: 17, weight: .semibold), muted)
        label(story.title, 56, 120, NSFont(name: "Georgia", size: 43)!, ink)
        rect(56, 180, 848, 230, ink)
        label("0\(i+1) / 0\(stageCount)", 86, 220, .monospacedSystemFont(ofSize: 19, weight: .semibold), amber)
        label(story.steps[i][0], 86, 276, NSFont(name: "Georgia", size: 42)!, light)
        label(story.steps[i][1], 86, 324, .systemFont(ofSize: 27, weight: .regular), light, 750)
        let stepW: CGFloat = 272
        for j in 0..<stageCount {
            let x = 56 + CGFloat(j)*288
            rect(x, 452, stepW, 4, pale)
            let amount = j < i ? 1 : j == i ? p : 0
            rect(x, 452, stepW*amount, 4, j == i ? amber : muted)
            label(story.steps[j][0], x, 483, .systemFont(ofSize: 17, weight: j == i ? .semibold : .regular), ink, 260)
        }
        try pipe.fileHandleForWriting.write(contentsOf: Data(bytes: ctx.data!, count: byteCount))
    }
    try pipe.fileHandleForWriting.close()
    encoder.waitUntilExit()
    guard encoder.terminationStatus == 0 else { throw CocoaError(.fileWriteUnknown) }
    if FileManager.default.fileExists(atPath: url.path) { try FileManager.default.removeItem(at: url) }
    try FileManager.default.moveItem(at: temp, to: url)
    print(url.lastPathComponent)
}

guard CommandLine.arguments.count == 2 else {
    print("Uso: swift scripts/render_editorial_clips.swift /caminho/ffmpeg")
    exit(2)
}

var rendered = Set<String>()
for key in stories.keys.sorted() {
    guard let story = stories[key], let clip = story.video, rendered.insert(clip).inserted else { continue }
    try render(story, to: URL(fileURLWithPath: "assets/media/\(clip).mp4"))
}
