# Orax Desk identity

Orax Desk is built from RustDesk (AGPL-3.0, copyright notices kept). This file lists what makes the
application a separate program, so that it never reads, changes, replaces or answers for a stock
RustDesk installed on the same computer. Networking and protocol behavior are unchanged.

| What | Stock RustDesk | Orax Desk |
|---|---|---|
| Visible name | RustDesk | **Orax Desk** |
| Engine / app name (`hbb_common::config::APP_NAME`) | `RustDesk` | **`OraxDesk`** (set in `load_custom_client`, `src/common.rs`) |
| URL scheme | `rustdesk://` | **`oraxdesk://`** (`get_uri_prefix()` = lower-cased app name) |
| Bundle / application id | `com.carriez.rustdesk`, `com.carriez.flutter_hbb`, `com.carriez.flutterHbb` | **`dev.oraxcode.oraxdesk`** on macOS, iOS, Android, Linux (GTK application id) and Flatpak |
| Organisation prefix (`hbb_common::config::ORG`, macOS only) | `com.carriez` | **`dev.oraxcode`** (`ORAX_ORG`, `src/common.rs`) |
| Linux binary, unit, desktop files | `rustdesk`, `rustdesk.service`, `rustdesk.desktop` | **`oraxdesk`**, `oraxdesk.service`, `oraxdesk.desktop`, `oraxdesk-link.desktop` |
| Settings folder | `~/.config/rustdesk` (`~/Library/Preferences/com.carriez.RustDesk`) | **`~/.config/oraxdesk`** (`~/Library/Preferences/dev.oraxcode.OraxDesk`) |
| First ID | from the network card, below 2^29 | **the same number + 1,000,000,000** (`orax_id`, `src/common.rs`; phones: random as before) |
| Direct access port (TCP) | 21118 | **21128** (`ORAX_DIRECT_PORT`); type `ip:21118` to reach a stock RustDesk by address |
| LAN discovery port (UDP) | 21119 | **21129** (`ORAX_LAN_PORT`) |
| Update temp folders | `/tmp/.rustdesk*` | **`/tmp/.oraxdesk*`** |

The deb declares no Conflicts/Replaces, so installing it never removes a RustDesk package.

What already followed from the app name (RustDesk's own custom-client mechanism, no edit needed):
config directory and files, IPC socket (`/tmp/OraxDesk-<uid>`), log folders, Windows service name,
Windows install folder / `OraxDesk.exe`, Windows registry keys and the URL-protocol key
(`HKCR\oraxdesk`), Linux systemd unit and tray process name, macOS `/Applications/OraxDesk.app`.
Because `APP_NAME` is not `RustDesk`, upstream treats the build as a custom client (no built-in
update check, "powered by" line); see `ORAX-DESK.md`.

## Files touched, by platform

### Common
- `src/common.rs`: new `ORAX_ORG`; `load_custom_client()` also sets `config::ORG`.
- `src/server/dbus.rs`: the session-bus name used to hand `<scheme>://` links to the running window is
  `dev.oraxcode.oraxdesk` (stock keeps `org.rustdesk.rustdesk`); with the shared name a link for one app
  would be delivered to the other app.
- `src/auth_2fa.rs`: authenticator issuer text `Orax Desk`.
- `Cargo.toml`: `[package.metadata.bundle]` name `OraxDesk`, identifier `dev.oraxcode.oraxdesk`
  (the crate and package names stay `rustdesk`, as do `librustdesk.*` and the source folders).
- `docs/IDENTITY.md` (this file).

### Linux
- The Orax launcher accepts an inspected native Orax Desk runner from the deb installation.
  It refuses AppImages for launch, ID lookup, hosting and viewing. The bundled runner cannot
  establish the identity of the outer runtime or AppRun.
- `flutter/linux/CMakeLists.txt`: executable `oraxdesk`, GTK application id `dev.oraxcode.oraxdesk`.
- `flutter/linux/my_application.cc`: window icon name `oraxdesk`.
- `res/rustdesk.desktop`, `res/rustdesk-link.desktop`, `res/rustdesk.service` renamed to
  `res/oraxdesk.desktop`, `res/oraxdesk-link.desktop`, `res/oraxdesk.service`; contents use `oraxdesk`,
  `Orax Desk`, MimeType `x-scheme-handler/oraxdesk` (no `rustdesk` handler), and the service stops only
  `oraxdesk --` processes.
- Packaging recipes pointed at those names (install dir `/usr/share/oraxdesk`, `/usr/bin/oraxdesk`, unit
  `oraxdesk`, icons `oraxdesk`): `build.py` (deb sections), `res/DEBIAN/*`, `res/PKGBUILD`,
  `res/pacman_install`, `res/rpm*.spec`, `appimage/AppImageBuilder-*.yml`.
- Flatpak: `flatpak/rustdesk.json` -> `flatpak/oraxdesk.json`, `flatpak/com.rustdesk.RustDesk.metainfo.xml`
  -> `flatpak/dev.oraxcode.oraxdesk.metainfo.xml` (id `dev.oraxcode.oraxdesk`).
- Clipboard ownership still uses the upstream marker `dyn.com.rustdesk.owner`. DRM builds load `/usr/lib/oraxdesk/libdrmtap.so.0`.

### macOS
- `flutter/macos/Runner/Configs/AppInfo.xcconfig`: `PRODUCT_NAME = OraxDesk`, bundle id.
- `flutter/macos/Runner.xcodeproj/project.pbxproj` (+ `xcshareddata/xcschemes/Runner.xcscheme`):
  bundle id, product `OraxDesk.app`.
- `flutter/macos/Runner/Base.lproj/MainMenu.xib`: Swift module `OraxDesk` (follows `PRODUCT_NAME`).
- `flutter/macos/Runner/Info.plist`: URL scheme `oraxdesk`, URL name = bundle id, display name `Orax Desk`.
- `build.py` builds `OraxDesk.app`. Its create-dmg example is inactive.
- `src/platform/macos.rs`: launchd labels/paths use `ORAX_ORG` (`dev.oraxcode.OraxDesk_service` /
  `_server`) instead of `com.carriez`; the privileged install scripts get the same prefix through
  `correct_app_name()`.

### Windows
- EXE and MSI install, update and removal omit shared driver actions. Orax Desk cannot
  install, change or remove usbmmidd or the RustDesk v4 Printer Driver. Amyuni virtual
  displays are unavailable, including headless and virtual-display privacy mode.
  A printer installation request reports that shared driver setup is unavailable.
- The privacy overlay uses the child handle and PID of `RuntimeBroker_oraxdesk.exe`.
  The stock DLL supplies its window class. Only windows of that live child are renamed
  `OraxDeskPrivacyWindow` and used for visibility and magnifier exclusion. Capture
  rechecks ownership on refresh and fails when no owned window is available.
- `flutter/windows/CMakeLists.txt`: executable `OraxDesk.exe`.
- `flutter/windows/runner/Runner.rc`: product, description, internal and original file names.
- `src/platform/windows.rs`: custom-client staging folder uses the app name; two user-visible strings.
- `build.py`: portable packer entry executable `OraxDesk.exe`.
- MSI (`res/msi`) is not part of the Orax build. If it is ever built, `preprocess.py --app-name OraxDesk`
  derives a different UpgradeCode, service and registry names from the app name.

### Android
- `flutter/android/app/build.gradle`: `applicationId "dev.oraxcode.oraxdesk"` (the Kotlin package and
  `namespace` keep `com.carriez.flutter_hbb`; they are not visible outside the app).
- `AndroidManifest.xml`: labels `Orax Desk`, intent-filter scheme `oraxdesk`; `res/values/strings.xml`.

### iOS
- `flutter/ios/Runner.xcodeproj/project.pbxproj`, `flutter/ios/exportOptions.plist`: bundle id.
- `flutter/ios/Runner/Info.plist`: display name, URL name and scheme `oraxdesk`.

## Not changed (the people building must know)
- `.github/workflows/*` still refer to `RustDesk.app` and `rustdesk.exe`; they are upstream CI and are not used
  for Orax builds. Use `build.py` (or the same commands by hand) and the names above.
- macOS grants (screen recording, accessibility, input monitoring) belong to the bundle id, so they must be
  granted again to `dev.oraxcode.oraxdesk`; the settings folder also moves, so an earlier Orax Desk install starts
  with fresh settings (the default ID server is seeded again on first run).

## How to check a build
- Linux: `oraxdesk --get-id` with `HOME`/`XDG_*` in a scratch folder creates `<scratch>/.config/oraxdesk`;
  `oraxdesk oraxdesk:///` is accepted, `oraxdesk rustdesk:///` is not.
- macOS: `defaults read <app>/Contents/Info CFBundleIdentifier` = `dev.oraxcode.oraxdesk`; the URL types
  list only `oraxdesk`; the app is `OraxDesk.app`.
- Windows: file properties show `Orax Desk`; the installed service and `HKCR\oraxdesk` exist, nothing is
  written to `HKCR\rustdesk`.
