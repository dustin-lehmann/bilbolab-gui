# Mac app for a GUI

A small native Mac app that shows one bilbolab-gui application in its own window (WebKit), with its own name and
Dock icon. It finds the GUI in the network by itself. The browser keeps working next to it: the app is just one
more client.

```bash
tools/macos-app/build.sh --name CrazyflieLab --icon path/to/icon.svg
cp -R tools/macos-app/build/CrazyflieLab.app ~/Applications/
```

Options: `--name` (required), `--match` (name or id of the GUI to find, default the app name), `--url` (address to
try while nothing has been found, optional), `--icon` (.svg or .png, square), `--id` (bundle id), `--out` (folder). Needs the Xcode command line tools; an .svg icon needs `rsvg-convert`
(`brew install librsvg`). No Xcode project: `main.swift` is compiled directly.

## Finding the GUI

Every GUI announces itself in the local network: a small JSON message as UDP broadcast on port 8396 every 2 s, with
its id, name (the `title` option, else the name/id) and address (`bilbolab_gui/utils/network/announce.py`; the GUI
option `announce=False` switches it off). The app connects to the GUI whose name or id matches (CrazyflieLab finds
the GUI titled "CrazyflieLab"), wherever it runs, and follows it when it comes back on another address.

- **Connection menu**: all GUIs found right now. Choosing one makes the app look for that one from then on.
  **Find … Automatically** goes back to the built-in one.
- **Fixed Address… (⌘L)**: a fixed host and port instead (remembered; empty goes back to automatic). Needed when
  the GUI runs in another network segment (broadcasts do not pass routers).
- While nothing is found or the address does not answer, the app shows a waiting page and keeps trying. Once the
  page is loaded, the GUI reconnects its websocket by itself when the application restarts.
- On the first start macOS asks whether the app may access the local network: allow it, else it finds nothing.

## In the app

- **Open in Browser (⌘B)** opens the same address in the default browser. **⌘R** reload, **⌘+ / ⌘- / ⌘0** zoom, **⌃⌘F** full screen. Links that open a new window go to the browser,
  downloads to ~/Downloads.
- The app keeps running at full speed in the background (no App Nap), so the live view does not stall.
- Debugging: Safari › Develop › <app name> (the page is inspectable). Started from a terminal
  (`<app>/Contents/MacOS/<name>`), the address it connects to and the page's warnings and errors are printed.
  `--url <address>` fixes the address for one start; `--snapshot <png> [--after <s>] [--eval <js>]` saves a picture of the window and quits
  (tests).

The app uses WebKit (Safari's engine), the browser usually Chrome: small differences in text measurement are
possible.
