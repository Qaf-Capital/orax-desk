# Orax Desk

Orax Desk is a re-skinned build of [RustDesk](https://github.com/rustdesk/rustdesk) 1.5.5
(upstream commit `c8fcee54fa301850cbe22190e0c2dc38ba4f67bf`).

**Based on RustDesk (AGPL-3.0).** The licence is unchanged — see `LICENCE`.

## What the `skin/orax-desk` branch changes

Visual layer and branding, plus one behaviour change: the no-public-server guard (see below).
No protocol changes.

* Colours: Orax dark / light palette (`flutter/lib/common.dart`, `flutter/lib/orax_skin.dart`).
* Wordmark in the home pane (`flutter/assets/orax-dot-wordmark.svg`) and Orax app icon (`res/*.png`, `res/icon.ico`).
* Device-type icons (desktop, laptop, server, phone, tablet) on every peer, with the OS shown as text.
  Stock RustDesk reports the OS only, so tablet/phone/desktop are derived from the OS; laptop and
  server are available in the icon set but are not auto-detected without a protocol change.
* App name "Orax Desk": window titles and the desktop entry show "Orax Desk". The engine-level
  name is `OraxDesk` (`ORAX_APP_NAME` in `src/common.rs`), which gives Orax Desk its own config
  directory and IPC socket (`/tmp/OraxDesk-<uid>`) so it never shares state with a RustDesk
  install on the same machine.
* The ID / relay server setting stays configurable exactly as in upstream; only its *default* changed
  (see the guard below).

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

## No-public-server guard (default ID server is relay.oraxcode.dev; guard applies when it is cleared)

Stock RustDesk falls back to its own public servers when no ID server is configured
(`RENDEZVOUS_SERVERS` = `rs-ny.rustdesk.com` in `libs/hbb_common`, and `https://admin.rustdesk.com`
as API server). Orax Desk must never talk to those, so when **no ID server is configured**
(the user cleared the first-run default) the app contacts nothing:

* **What "configured" means:** the `custom-rendezvous-server` option (user setting or the
  build default) is non-empty
  (`id_server_configured()` in `src/common.rs`). The persisted/cached server of an earlier run and the
  built-in fallback list do not count.
* **When not configured:** no rendezvous registration or heartbeat (`rendezvous_mediator.rs`), no NAT
  test and no STUN/IPv6 probing (`common.rs`), no API/sysinfo/audit/heartbeat (with no ID server the API
  fallback `https://admin.rustdesk.com` is replaced by empty), no connect-by-ID, no ID change and no online-status query for
  remembered peers (`client.rs`, `ui_interface.rs`; they fail with a clear message or show peers as offline). The status line in the main window reads
  "No ID server set - not contacting any server". Connecting by IP address / `host:port` and
  accepting direct-IP connections still work (they never used a server).
* **`id@public` is disabled:** the `public` alias for the public RustDesk servers is refused.
* **Setting a server later works as before:** Settings > Network > ID server (and key). The guard is
  re-evaluated on every registration pass and every connection attempt. (The NAT/STUN test runs at
  start-up, so after a server is set from an empty state it runs on the next start.)
* **The Orax ID server (first-run default):** on its first start the app writes
  `custom-rendezvous-server = relay.oraxcode.dev` and the server's public `key` into the user's own
  options (`seed_orax_defaults()` in `src/common.rs`), with an `orax-defaults-seeded` marker; the relay
  server stays empty (the server is stock hbbs, matchmaking only, no hbbr). They are ordinary user
  settings, changeable in Settings > Network. They are seeded rather than put into `DEFAULT_SETTINGS`
  because a default would silently come back when the user clears the field, which would make the
  "No ID server set" state above unreachable. A server the user already has is never replaced, and a
  marker present means nothing is ever re-seeded (so clearing the field stays cleared). The server's IP
  address is not recorded in this repo, only the host name and the public key. (Upstream's signed
  `custom.txt` cannot be used, it needs RustDesk's signing key.)
* **With a server set, networking is stock:** the NAT test and the public STUN / IPv6 route probes run
  as in upstream RustDesk (third-party STUN lookups and a UDP route probe happen), and the API server is
  derived from the ID server (`host:21114`) unless the user sets one. Only when **no** ID server is set
  is nothing contacted (including STUN and the API). The empty-server fallback to
  `https://admin.rustdesk.com` is the one deliberate deviation.
* **Not changed:** the `hbb_common` submodule (still upstream, so its built-in fallback list and
  `RS_PUB_KEY` constant exist but are unreachable). Links the user clicks in the UI (docs, privacy) open
  the system browser and are not contacts of the app. The built-in update check is already off in
  custom-client mode.
