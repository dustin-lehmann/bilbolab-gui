// Finding GUIs in the local network: every bilbolab-gui application broadcasts a small JSON message on UDP port
// 8396 every 2 s (bilbolab_gui/utils/network/announce.py). This listens for them.

import Foundation

struct FoundGUI {
    let instance: String
    let id: String
    let name: String
    let url: String
    var lastSeen: Date
}

final class GUIDiscovery {
    static let port: UInt16 = 8396
    static let timeout: TimeInterval = 7  // gone after ~3 missed announcements

    private(set) var guis: [String: FoundGUI] = [:]  // by instance
    var onChange: (() -> Void)?  // called on the main thread
    private var fd: Int32 = -1

    func start() {
        fd = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP)
        guard fd >= 0 else { print("discovery: no socket"); return }
        var yes: Int32 = 1
        setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &yes, socklen_t(MemoryLayout<Int32>.size))
        setsockopt(fd, SOL_SOCKET, SO_REUSEPORT, &yes, socklen_t(MemoryLayout<Int32>.size))  // several apps
        var address = sockaddr_in()
        address.sin_family = sa_family_t(AF_INET)
        address.sin_port = GUIDiscovery.port.bigEndian
        address.sin_addr = in_addr(s_addr: INADDR_ANY)
        let bound = withUnsafePointer(to: &address) {
            $0.withMemoryRebound(to: sockaddr.self, capacity: 1) { bind(fd, $0, socklen_t(MemoryLayout<sockaddr_in>.size)) }
        }
        guard bound == 0 else { print("discovery: cannot listen on UDP \(GUIDiscovery.port)"); return }
        let thread = Thread { [weak self] in self?.receive() }
        thread.name = "GUI discovery"
        thread.start()
        Timer.scheduledTimer(withTimeInterval: 2, repeats: true) { [weak self] _ in self?.expire() }
    }

    func alive(_ gui: FoundGUI) -> Bool {
        Date().timeIntervalSince(gui.lastSeen) < GUIDiscovery.timeout
    }

    private func receive() {
        var buffer = [UInt8](repeating: 0, count: 4096)
        while true {
            let n = recv(fd, &buffer, buffer.count, 0)
            if n <= 0 { continue }
            guard let json = try? JSONSerialization.jsonObject(with: Data(buffer[0..<n])) as? [String: Any],
                  json["type"] as? String == "bilbolab-gui",
                  let instance = json["instance"] as? String, let url = json["url"] as? String else { continue }
            let event = json["event"] as? String ?? "alive"
            let gui = FoundGUI(instance: instance, id: json["id"] as? String ?? "",
                               name: json["name"] as? String ?? "", url: url, lastSeen: Date())
            DispatchQueue.main.async {
                self.guis[instance] = event == "bye" ? nil : gui
                self.onChange?()
            }
        }
    }

    private func expire() {
        let before = guis.count
        guis = guis.filter { alive($0.value) }
        if guis.count != before { onChange?() }
    }
}
