// A Mac app for one bilbolab-gui application: a native window with the GUI (WebKit), nothing else.
// Built by build.sh, which sets the name, the GUI to look for and the icon (Info.plist). See README.md.
//
// Which address:
// - Automatically (default): every GUI announces itself in the local network (UDP broadcast, discovery.swift). The
//   app connects to the GUI whose name or id matches (BLGMatch, default the app name, e.g. "CrazyflieLab"), and
//   follows it when it comes back on another address. The Connection menu lists all GUIs found; choosing one makes
//   the app look for that one from then on.
// - Fixed: "Connection > Change Address…" (remembered); empty goes back to automatic. `--url <address>` on the command
//   line fixes it for one start. BLGDefaultURL (optional) is tried while nothing has been found.
// While nothing can be loaded a waiting page is shown and loading is retried. Once loaded, the GUI reconnects its
// websocket by itself.
// Debugging: Safari > Develop > <this app> (the page is inspectable); warnings and errors of the page are printed to
// stdout; `--snapshot <png> [--after <s>] [--eval <js>]` saves a picture of the window and quits (tests; --eval runs
// 3 s before the picture).

import Cocoa
import WebKit

let urlKey = "url"  // fixed address (manual)
let matchKey = "match"  // name or id of the GUI to look for (automatic)
let retryInterval: TimeInterval = 2.0

func argument(_ name: String) -> String? {
    let args = CommandLine.arguments
    guard let i = args.firstIndex(of: name), i + 1 < args.count else { return nil }
    return args[i + 1]
}

final class AppDelegate: NSObject, NSApplicationDelegate, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler,
    WKDownloadDelegate, NSMenuDelegate {

    var window: NSWindow!
    var webView: WKWebView!
    var retryTimer: Timer?
    var activity: NSObjectProtocol?
    var titleObservation: NSKeyValueObservation?
    var loadedOnce = false
    let discovery = GUIDiscovery()
    var currentURL: String?  // loaded or being loaded
    var waitingShown = false

    var appName: String {
        Bundle.main.object(forInfoDictionaryKey: "CFBundleName") as? String ?? "BilboLab GUI"
    }

    var fixedURL: String? {
        if let url = argument("--url") { return url }
        if let saved = UserDefaults.standard.string(forKey: urlKey), !saved.isEmpty { return saved }
        return nil
    }

    var match: String {
        if let saved = UserDefaults.standard.string(forKey: matchKey), !saved.isEmpty { return saved }
        if let built = Bundle.main.object(forInfoDictionaryKey: "BLGMatch") as? String, !built.isEmpty { return built }
        return appName
    }

    var defaultURL: String? {
        let url = Bundle.main.object(forInfoDictionaryKey: "BLGDefaultURL") as? String ?? ""
        return url.isEmpty ? nil : url
    }

    func matches(_ gui: FoundGUI) -> Bool {
        let m = match.lowercased()
        return gui.name.lowercased() == m || gui.id.lowercased() == m
    }

    /// The matching GUIs found, the current one first, then the most recently started (seen)
    var matchingGUIs: [FoundGUI] {
        discovery.guis.values.filter { matches($0) && discovery.alive($0) }.sorted {
            ($0.url == currentURL ? 1 : 0, $0.lastSeen) > ($1.url == currentURL ? 1 : 0, $1.lastSeen)
        }
    }

    /// Where to connect now
    var address: String? {
        fixedURL ?? matchingGUIs.first?.url ?? defaultURL
    }

    // MARK: - Start

    func applicationDidFinishLaunching(_ notification: Notification) {
        buildMenu()

        let config = WKWebViewConfiguration()
        config.websiteDataStore = .default()  // keeps the GUI's own settings (localStorage) between starts
        config.preferences.isElementFullscreenEnabled = true
        let forward = """
            (function () {
              const send = (level, args) => { try { window.webkit.messageHandlers.console.postMessage(
                level + ': ' + Array.from(args).map(a => { try { return typeof a === 'string' ? a : JSON.stringify(a) }
                catch (e) { return String(a) } }).join(' ')) } catch (e) {} };
              for (const level of ['warn', 'error']) { const orig = console[level];
                console[level] = function () { send(level, arguments); orig.apply(console, arguments) } }
              window.addEventListener('error', e => send('error', [e.message + ' (' + e.filename + ':' + e.lineno + ')']));
              window.addEventListener('unhandledrejection', e => send('error', ['unhandled rejection: ' + e.reason]));
            })();
            """
        config.userContentController.addUserScript(
            WKUserScript(source: forward, injectionTime: .atDocumentStart, forMainFrameOnly: false))
        config.userContentController.add(self, name: "console")

        webView = WKWebView(frame: .zero, configuration: config)
        webView.navigationDelegate = self
        webView.uiDelegate = self
        webView.isInspectable = true
        webView.allowsMagnification = true
        webView.setValue(false, forKey: "drawsBackground")  // no white flash before the dark GUI is drawn

        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1500, height: 900),
                          styleMask: [.titled, .closable, .miniaturizable, .resizable], backing: .buffered,
                          defer: false)
        window.title = appName
        window.backgroundColor = NSColor(red: 0.09, green: 0.10, blue: 0.11, alpha: 1)
        window.contentView = webView
        window.center()
        window.setFrameAutosaveName("main")
        window.collectionBehavior = [.fullScreenPrimary]
        window.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)

        titleObservation = webView.observe(\.title) { [weak self] view, _ in
            guard let self, let title = view.title, !title.isEmpty, self.loadedOnce else { return }
            self.window.title = title
        }

        // A control GUI must keep its connection and timers running while in the background (no App Nap)
        activity = ProcessInfo.processInfo.beginActivity(options: [.userInitiated, .idleSystemSleepDisabled],
                                                          reason: "Live robot GUI")

        discovery.onChange = { [weak self] in self?.discoveryChanged() }
        discovery.start()
        load()

        if let path = argument("--snapshot") {
            let after = Double(argument("--after") ?? "8") ?? 8
            if let script = argument("--eval") {  // tests: e.g. switch to a page before the picture
                DispatchQueue.main.asyncAfter(deadline: .now() + max(after - 3, 0)) {
                    self.webView.evaluateJavaScript(script) { _, error in
                        if let error { print("eval failed: \(error)") }
                    }
                }
            }
            DispatchQueue.main.asyncAfter(deadline: .now() + after) { self.snapshot(to: path) }
        }
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }

    // MARK: - Loading

    func load() {
        retryTimer?.invalidate()
        guard let target = address else {
            currentURL = nil
            showWaiting(message: "")
            return
        }
        guard let url = URL(string: target) else {
            currentURL = nil
            showWaiting(message: "Not a valid address: \(target)")
            return
        }
        currentURL = target
        print("connecting to \(target)")
        fflush(stdout)
        webView.load(URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 5))
    }

    /// A GUI appeared, left or announced itself again
    func discoveryChanged() {
        guard fixedURL == nil, let target = matchingGUIs.first?.url, target != currentURL else {
            if fixedURL == nil && matchingGUIs.isEmpty && !loadedOnce && currentURL == nil { showWaiting(message: "") }
            return
        }
        // Switch when not connected, or when the GUI we show is no longer announced (moved to another address)
        let currentAlive = discovery.guis.values.contains { $0.url == currentURL && discovery.alive($0) }
        if !loadedOnce || !currentAlive {
            loadedOnce = false
            load()
        }
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        if webView.url?.scheme != "about" {
            loadedOnce = true
            waitingShown = false
        }
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        failed(error)
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
        failed(error)
    }

    func failed(_ error: Error) {
        if (error as NSError).code == NSURLErrorCancelled { return }
        loadedOnce = false
        window.title = appName
        showWaiting(message: error.localizedDescription)
        retryTimer = Timer.scheduledTimer(withTimeInterval: retryInterval, repeats: false) { [weak self] _ in
            self?.load()
        }
    }

    func showWaiting(message: String) {
        let what: String
        if let fixed = fixedURL {
            what = "Waiting for <code>\(fixed)</code> …"
        } else if let target = currentURL {
            what = "Waiting for <b>\(match)</b> at <code>\(target)</code> …"
        } else {
            what = "Looking for <b>\(match)</b> in the network …"
        }
        let others = discovery.guis.values.filter { !matches($0) }.map { "\($0.name) (\($0.url))" }
        let found = others.isEmpty ? "" :
            "<div style=\"opacity:.5;font-size:12px\">Also found: \(others.joined(separator: ", "))</div>"
        let html = """
            <html><body style="background:#17191c;color:#c9ccd1;font:14px -apple-system,sans-serif;display:flex;
            height:100vh;margin:0;align-items:center;justify-content:center;flex-direction:column;gap:10px">
            <div style="font-size:18px;color:#fff">\(appName)</div>
            <div>\(what)</div>
            <div style="opacity:.5;font-size:12px">\(message)</div>
            \(found)
            <div style="opacity:.5;font-size:12px">Connection menu: GUIs found in the network, or a fixed address (⌘L)</div>
            </body></html>
            """
        waitingShown = true
        webView.loadHTMLString(html, baseURL: nil)
    }

    // MARK: - Menu actions

    @objc func reload(_ sender: Any?) {
        if loadedOnce { webView.reloadFromOrigin() } else { load() }
    }

    @objc func changeAddress(_ sender: Any?) {
        let alert = NSAlert()
        alert.messageText = "Fixed address of the GUI"
        alert.informativeText = "e.g. http://192.168.2.161:8400/gui. Empty: find \(match) automatically in the network."
        let field = NSTextField(frame: NSRect(x: 0, y: 0, width: 380, height: 24))
        field.stringValue = fixedURL ?? currentURL ?? ""
        alert.accessoryView = field
        alert.addButton(withTitle: "Connect")
        alert.addButton(withTitle: "Cancel")
        alert.window.initialFirstResponder = field
        guard alert.runModal() == .alertFirstButtonReturn else { return }
        UserDefaults.standard.set(field.stringValue.trimmingCharacters(in: .whitespaces), forKey: urlKey)
        loadedOnce = false
        load()
    }

    @objc func chooseGUI(_ sender: NSMenuItem) {
        guard let gui = sender.representedObject as? [String: String] else { return }
        UserDefaults.standard.set(gui["name"], forKey: matchKey)  // look for this one from now on
        UserDefaults.standard.removeObject(forKey: urlKey)
        loadedOnce = false
        currentURL = nil
        load()
    }

    @objc func findAutomatically(_ sender: Any?) {
        UserDefaults.standard.removeObject(forKey: urlKey)
        UserDefaults.standard.removeObject(forKey: matchKey)
        loadedOnce = false
        currentURL = nil
        load()
    }

    @objc func openInBrowser(_ sender: Any?) {
        if let target = currentURL ?? address, let url = URL(string: target) { NSWorkspace.shared.open(url) }
    }

    // The Connection menu is rebuilt each time it opens: the GUIs found right now
    func menuNeedsUpdate(_ menu: NSMenu) {
        menu.removeAllItems()
        let header = menu.addItem(withTitle: "Found in the network", action: nil, keyEquivalent: "")
        header.isEnabled = false
        let guis = discovery.guis.values.filter { discovery.alive($0) }.sorted { $0.name < $1.name }
        if guis.isEmpty {
            let none = menu.addItem(withTitle: "  none (is the application running?)", action: nil, keyEquivalent: "")
            none.isEnabled = false
        }
        for gui in guis {
            let host = URL(string: gui.url).map { "\($0.host ?? ""):\($0.port ?? 80)" } ?? gui.url
            let item = menu.addItem(withTitle: "\(gui.name)  —  \(host)", action: #selector(chooseGUI(_:)),
                                    keyEquivalent: "")
            item.representedObject = ["name": gui.name, "url": gui.url]
            item.state = gui.url == currentURL ? .on : .off
        }
        menu.addItem(.separator())
        let auto = menu.addItem(withTitle: "Find \(match) Automatically", action: #selector(findAutomatically(_:)),
                                keyEquivalent: "")
        auto.state = fixedURL == nil ? .on : .off
        menu.addItem(withTitle: "Fixed Address…", action: #selector(changeAddress(_:)), keyEquivalent: "l")
        menu.addItem(withTitle: "Open in Browser", action: #selector(openInBrowser(_:)), keyEquivalent: "b")
    }

    @objc func zoomIn(_ sender: Any?) { webView.pageZoom = min(webView.pageZoom + 0.1, 3) }
    @objc func zoomOut(_ sender: Any?) { webView.pageZoom = max(webView.pageZoom - 0.1, 0.3) }
    @objc func zoomReset(_ sender: Any?) { webView.pageZoom = 1 }

    // MARK: - Page requests

    // Links that open a new window (target=_blank) go to the default browser
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
                 for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = navigationAction.request.url { NSWorkspace.shared.open(url) }
        return nil
    }

    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        let alert = NSAlert()
        alert.messageText = message
        alert.runModal()
        completionHandler()
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let alert = NSAlert()
        alert.messageText = message
        alert.addButton(withTitle: "OK")
        alert.addButton(withTitle: "Cancel")
        completionHandler(alert.runModal() == .alertFirstButtonReturn)
    }

    func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String,
                 defaultText: String?, initiatedByFrame frame: WKFrameInfo,
                 completionHandler: @escaping (String?) -> Void) {
        let alert = NSAlert()
        alert.messageText = prompt
        let field = NSTextField(frame: NSRect(x: 0, y: 0, width: 300, height: 24))
        field.stringValue = defaultText ?? ""
        alert.accessoryView = field
        alert.addButton(withTitle: "OK")
        alert.addButton(withTitle: "Cancel")
        completionHandler(alert.runModal() == .alertFirstButtonReturn ? field.stringValue : nil)
    }

    func webView(_ webView: WKWebView, runOpenPanelWith parameters: WKOpenPanelParameters,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping ([URL]?) -> Void) {
        let panel = NSOpenPanel()
        panel.allowsMultipleSelection = parameters.allowsMultipleSelection
        panel.canChooseDirectories = parameters.allowsDirectories
        completionHandler(panel.runModal() == .OK ? panel.urls : nil)
    }

    // Downloads (exports from the GUI) go to ~/Downloads
    func webView(_ webView: WKWebView, decidePolicyFor navigationResponse: WKNavigationResponse,
                 decisionHandler: @escaping (WKNavigationResponsePolicy) -> Void) {
        decisionHandler(navigationResponse.canShowMIMEType ? .allow : .download)
    }

    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        decisionHandler(navigationAction.shouldPerformDownload ? .download : .allow)
    }

    func webView(_ webView: WKWebView, navigationAction: WKNavigationAction, didBecome download: WKDownload) {
        download.delegate = self
    }

    func webView(_ webView: WKWebView, navigationResponse: WKNavigationResponse, didBecome download: WKDownload) {
        download.delegate = self
    }

    func download(_ download: WKDownload, decideDestinationUsing response: URLResponse, suggestedFilename: String,
                  completionHandler: @escaping (URL?) -> Void) {
        let folder = FileManager.default.urls(for: .downloadsDirectory, in: .userDomainMask)[0]
        var target = folder.appendingPathComponent(suggestedFilename)
        var n = 1
        while FileManager.default.fileExists(atPath: target.path) {
            let base = (suggestedFilename as NSString).deletingPathExtension
            let ext = (suggestedFilename as NSString).pathExtension
            target = folder.appendingPathComponent(ext.isEmpty ? "\(base) \(n)" : "\(base) \(n).\(ext)")
            n += 1
        }
        completionHandler(target)
    }

    func downloadDidFinish(_ download: WKDownload) {
        if let url = download.progress.fileURL { NSWorkspace.shared.activateFileViewerSelecting([url]) }
    }

    // Console messages of the page
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        print("[page] \(message.body)")
        fflush(stdout)
    }

    // MARK: - Test helper

    func snapshot(to path: String) {
        webView.takeSnapshot(with: nil) { image, error in
            if let image, let tiff = image.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
               let png = rep.representation(using: .png, properties: [:]) {
                try? png.write(to: URL(fileURLWithPath: path))
                print("snapshot: \(path)")
            } else {
                print("snapshot failed: \(String(describing: error))")
            }
            fflush(stdout)
            NSApp.terminate(nil)
        }
    }

    // MARK: - Menu

    func buildMenu() {
        let main = NSMenu()

        let appItem = NSMenuItem()
        let appMenu = NSMenu()
        appMenu.addItem(withTitle: "About \(appName)", action: #selector(NSApplication.orderFrontStandardAboutPanel(_:)),
                        keyEquivalent: "")
        appMenu.addItem(.separator())
        appMenu.addItem(withTitle: "Hide \(appName)", action: #selector(NSApplication.hide(_:)), keyEquivalent: "h")
        let others = appMenu.addItem(withTitle: "Hide Others",
                                     action: #selector(NSApplication.hideOtherApplications(_:)), keyEquivalent: "h")
        others.keyEquivalentModifierMask = [.command, .option]
        appMenu.addItem(.separator())
        appMenu.addItem(withTitle: "Quit \(appName)", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        appItem.submenu = appMenu
        main.addItem(appItem)

        // Without an Edit menu copy/paste do not reach the page (terminal, text fields)
        let editItem = NSMenuItem()
        let edit = NSMenu(title: "Edit")
        edit.addItem(withTitle: "Undo", action: Selector(("undo:")), keyEquivalent: "z")
        edit.addItem(withTitle: "Redo", action: Selector(("redo:")), keyEquivalent: "Z")
        edit.addItem(.separator())
        edit.addItem(withTitle: "Cut", action: #selector(NSText.cut(_:)), keyEquivalent: "x")
        edit.addItem(withTitle: "Copy", action: #selector(NSText.copy(_:)), keyEquivalent: "c")
        edit.addItem(withTitle: "Paste", action: #selector(NSText.paste(_:)), keyEquivalent: "v")
        edit.addItem(withTitle: "Select All", action: #selector(NSText.selectAll(_:)), keyEquivalent: "a")
        editItem.submenu = edit
        main.addItem(editItem)

        let viewItem = NSMenuItem()
        let view = NSMenu(title: "View")
        view.addItem(withTitle: "Reload", action: #selector(reload(_:)), keyEquivalent: "r")
        view.addItem(.separator())
        view.addItem(withTitle: "Zoom In", action: #selector(zoomIn(_:)), keyEquivalent: "+")
        view.addItem(withTitle: "Zoom Out", action: #selector(zoomOut(_:)), keyEquivalent: "-")
        view.addItem(withTitle: "Actual Size", action: #selector(zoomReset(_:)), keyEquivalent: "0")
        view.addItem(.separator())
        let full = view.addItem(withTitle: "Enter Full Screen", action: #selector(NSWindow.toggleFullScreen(_:)),
                                keyEquivalent: "f")
        full.keyEquivalentModifierMask = [.command, .control]
        viewItem.submenu = view
        main.addItem(viewItem)

        let connItem = NSMenuItem()
        let conn = NSMenu(title: "Connection")
        conn.delegate = self  // filled in menuNeedsUpdate
        conn.addItem(withTitle: "Fixed Address…", action: #selector(changeAddress(_:)), keyEquivalent: "l")
        connItem.submenu = conn
        main.addItem(connItem)

        let windowItem = NSMenuItem()
        let windowMenu = NSMenu(title: "Window")
        windowMenu.addItem(withTitle: "Minimize", action: #selector(NSWindow.miniaturize(_:)), keyEquivalent: "m")
        windowMenu.addItem(withTitle: "Close", action: #selector(NSWindow.performClose(_:)), keyEquivalent: "w")
        windowItem.submenu = windowMenu
        main.addItem(windowItem)
        NSApp.windowsMenu = windowMenu

        NSApp.mainMenu = main
    }
}

let app = NSApplication.shared
let delegate = AppDelegate()
app.delegate = delegate
app.setActivationPolicy(.regular)
app.run()
