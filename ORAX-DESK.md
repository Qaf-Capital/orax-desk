# Orax Desk

Orax Desk is a re-skinned build of [RustDesk](https://github.com/rustdesk/rustdesk) 1.5.5
(upstream commit `c8fcee54fa301850cbe22190e0c2dc38ba4f67bf`).

**Based on RustDesk (AGPL-3.0).** The licence is unchanged — see `LICENCE`.

## What the `skin/orax-desk` branch changes

Visual layer and branding only. No engine, protocol or behaviour changes.

* Colours: Orax dark / light palette (`flutter/lib/common.dart`, `flutter/lib/orax_skin.dart`).
* Wordmark in the home pane (`flutter/assets/orax-dot-wordmark.svg`) and Orax app icon (`res/*.png`, `res/icon.ico`).
* Device-type icons (desktop, laptop, server, phone, tablet) on every peer, with the OS shown as text.
  Stock RustDesk reports the OS only, so tablet/phone/desktop are derived from the OS; laptop and
  server are available in the icon set but are not auto-detected without a protocol change.
* App name "Orax Desk": window titles and the desktop entry show "Orax Desk". The engine-level
  name is `OraxDesk` (`ORAX_APP_NAME` in `src/common.rs`), which gives Orax Desk its own config
  directory and IPC socket (`/tmp/OraxDesk-<uid>`) so it never shares state with a RustDesk
  install on the same machine.
* The ID / relay server setting stays configurable exactly as in upstream.

## Behaviour notes (read before shipping)

* Setting the engine name to `OraxDesk` makes upstream treat the build as a *custom client*
  (`is_custom_client()`): the built-in "new version available" check is skipped and a "powered by"
  line is shown on the home pane. Nothing else in the engine/protocol changes. If exact stock
  behaviour is wanted instead, drop `ORAX_APP_NAME` (the UI name then needs a different hook) —
  the trade-off is that Orax Desk would share config/IPC with a stock RustDesk on the same machine.
* Layout is the stock RustDesk layout re-coloured; the restructured layout in the approved
  mockups (two-column "Allow remote control / Control remote desktop") is not implemented.
* Laptop / server / tablet icons exist in the icon set but stock RustDesk reports only the OS, so
  they are not auto-detected (phone and desktop are).
