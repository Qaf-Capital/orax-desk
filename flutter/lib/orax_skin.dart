// Orax Desk skin: palette, device-type icons and wordmark.
//
// Visual layer only. Nothing in here touches the engine, the protocol or any
// behaviour; the rest of the app keeps using the upstream RustDesk code paths.
import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';

/// Display name shown in window titles and the UI. The engine-level app name
/// (config directory, IPC socket) is `OraxDesk`, see `src/common.rs`.
const String kOraxDisplayName = 'Orax Desk';

/// Palette tokens (dark / light).
class OraxColors {
  OraxColors._();

  // dark
  static const Color darkBg = Color(0xFF0A0A0A);
  static const Color darkPanel = Color(0xFF111111);
  static const Color darkElement = Color(0xFF1A1A1A);
  static const Color darkBorder = Color(0xFF2A2A2A);
  static const Color darkText = Color(0xFFF2F2F2);
  static const Color darkMuted = Color(0xFF8A8A8A);
  static const Color darkPrimary = Color(0xFFD4D4D7);
  static const Color darkSuccess = Color(0xFF7FD88F);

  // light
  static const Color lightBg = Color(0xFFF4F4F4);
  static const Color lightPanel = Color(0xFFFFFFFF);
  static const Color lightElement = Color(0xFFFFFFFF);
  static const Color lightBorder = Color(0xFFE5E5E5);
  static const Color lightText = Color(0xFF18181B);
  static const Color lightMuted = Color(0xFF6B6B6B);
  static const Color lightPrimary = Color(0xFF5A5A62);
  static const Color lightButton = Color(0xFF18181B);
  static const Color lightSuccess = Color(0xFF15803D);
}

enum OraxDeviceType { desktop, laptop, server, phone, tablet }

// 24x24 outline icons, stroke only.
const Map<OraxDeviceType, String> _kDeviceIconBody = {
  OraxDeviceType.desktop:
      '<rect x="3" y="4" width="18" height="13" rx="1.5"/><path d="M12 17v3m-4 0h8"/>',
  OraxDeviceType.laptop:
      '<rect x="4" y="4" width="16" height="12" rx="1.5"/><path d="M2 19h20l-2-3H4z"/>',
  OraxDeviceType.server:
      '<rect x="4" y="3" width="16" height="8" rx="1.5"/><rect x="4" y="13" width="16" height="8" rx="1.5"/><path d="M7 7h.01M7 17h.01M11 7h6M11 17h6"/>',
  OraxDeviceType.phone:
      '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 19h2"/>',
  OraxDeviceType.tablet:
      '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M11 19h2"/>',
};

/// Device type for a peer. The RustDesk protocol only reports the platform
/// (OS), not a hardware class, so this maps the reported OS the same way the
/// approved mockups do: tablet OS -> tablet, mobile OS -> phone, anything else
/// -> desktop. An explicit [type] (not sent by stock RustDesk) takes
/// precedence, so laptop / server can be shown once a source for it exists.
OraxDeviceType oraxDeviceType(String platform, {String? type}) {
  final t = (type ?? '').toLowerCase();
  for (final v in OraxDeviceType.values) {
    if (v.name == t) return v;
  }
  final os = platform.toLowerCase();
  if (os.contains('ipad') || os.contains('tablet')) return OraxDeviceType.tablet;
  if (os.contains('android') ||
      os.contains('iphone') ||
      os.contains('ios')) {
    return OraxDeviceType.phone;
  }
  return OraxDeviceType.desktop;
}

/// Outline device-type icon, drawn in [color] (defaults to the text colour).
Widget oraxDeviceIcon(BuildContext context, OraxDeviceType type,
    {double size = 26, Color? color}) {
  final c = color ?? Theme.of(context).textTheme.bodyMedium?.color ?? Colors.grey;
  final svg =
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
      'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
      'stroke-linejoin="round">${_kDeviceIconBody[type]}</svg>';
  return Semantics(
    label: type.name,
    child: SvgPicture.string(svg,
        width: size, height: size, theme: SvgTheme(currentColor: c)),
  );
}

/// "ORAX" dot wordmark followed by "Desk".
class OraxWordmark extends StatelessWidget {
  const OraxWordmark({super.key, this.height = 22});
  final double height;

  @override
  Widget build(BuildContext context) {
    final color = Theme.of(context).textTheme.bodyMedium?.color ?? Colors.grey;
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        SvgPicture.asset('assets/orax-dot-wordmark.svg',
            height: height,
            width: height * 68 / 20,
            theme: SvgTheme(currentColor: color)),
        const SizedBox(width: 10),
        Text('Desk',
            style: TextStyle(
                fontWeight: FontWeight.w600,
                fontSize: 15,
                letterSpacing: -0.3,
                color: color)),
      ],
    );
  }
}
