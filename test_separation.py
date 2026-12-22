"""Offline checks for platform-specific packaging and cleanup paths."""
import unittest
from pathlib import Path
from xml.etree import ElementTree

def source(name):
    return (Path(__file__).parent / name).read_text()

class Separation(unittest.TestCase):
    def test_broker(self):
        for file in ['src/server.rs', 'src/platform/windows.rs', 'libs/portable/src/main.rs',
                     'res/msi/Package/Components/RustDesk.wxs', 'res/msi/Package/Fragments/CustomActions.wxs']:
            data = source(file)
            self.assertNotRegex(data, r'try_kill_broker|TerminateBrokers|RuntimeBroker_rustdesk|/IM \{(?:broker|process)_exe\}')
            if file.endswith('.wxs'):
                ElementTree.fromstring(data)
        for file in ['libs/portable/src/main.rs', 'src/privacy_mode/win_topmost_window.rs',
                     'res/msi/CustomActions/CustomActions.cpp']:
            self.assertIn('RuntimeBroker_oraxdesk.exe', source(file))
        self.assertIn('TerminateProcess(self.hprocess', source('src/privacy_mode/win_topmost_window.rs'))

    def test_windows_temp(self):
        cleanup = source('src/platform/windows.rs').split('fn try_remove_temp_update_files()')[1].split('pub fn')[0]
        self.assertNotIn('rustdesk', cleanup.lower())
        for file in ['libs/portable/src/main.rs', 'src/platform/windows/verified_update.rs']:
            self.assertIn('"oraxdesk-verified-"', source(file))
        self.assertIn('"oraxdesk-verified-"', cleanup)

    def test_macos_temp(self):
        for file in ['src/platform/macos.rs', 'src/platform/macos/update_temp.rs',
                     'src/platform/privileges_scripts/update.scpt', 'src/updater.rs']:
            self.assertNotIn('.rustdeskupdate', source(file))
            self.assertIn('.oraxdeskupdate', source(file))

    def test_macos_download_temp(self):
        # #3527: the root updater swept RustDesk's own download folders in /tmp.
        for file in ['src/updater.rs', 'src/platform/macos/verified_dmg.rs']:
            self.assertNotRegex(source(file), r'/tmp/\.rustdesk|"\.rustdesk')
        self.assertEqual(source('src/updater.rs').count('.oraxdeskdownload-'), 2)

    def test_own_ports(self):
        common = source('src/common.rs')
        for port in ('ORAX_DIRECT_PORT: i32 = 21128', 'ORAX_LAN_PORT: u16 = 21129'):
            self.assertIn(port, common)
        self.assertNotIn('RENDEZVOUS_PORT', source('src/lan.rs'))
        listen = source('src/rendezvous_mediator.rs').split('fn get_direct_port()')[1].split('\n}')[0]
        self.assertIn('ORAX_DIRECT_PORT', listen)
        self.assertNotIn('RENDEZVOUS_PORT', listen)
        self.assertNotIn('RELAY_PORT + 1', source('src/client.rs'))

    def test_own_id(self):
        seed = source('src/common.rs').split('fn seed_orax_defaults()')[1].split('\n}')[0]
        self.assertIn('orax_id(&Config::get_id())', seed)

    def test_package_never_replaces_rustdesk(self):
        control = source('build.py').split('def generate_control_file')[1].split('\ndef ')[0]
        self.assertIn('Package: oraxdesk', control)
        self.assertNotRegex(control, r'(?m)^(?:Conflicts|Replaces|Breaks|Provides):')
        for script in ('preinst', 'postinst', 'prerm', 'postrm'):
            self.assertNotRegex(source('res/DEBIAN/' + script), r'libsciter|rustdesk')
        # The MSI upgrade code is derived from this name.
        self.assertIn('"--app-name", type=str, default="OraxDesk"', source('res/msi/preprocess.py'))

    def test_drm(self):
        for file in ['build.py', 'libs/scrap/src/common/drmtap_dl.rs', 'res/PKGBUILD',
                     'res/rpm-flutter.spec', 'res/rpm-flutter-suse.spec']:
            self.assertNotIn('/usr/lib/rustdesk', source(file))
            self.assertIn('/usr/lib/oraxdesk/libdrmtap.so.0', source(file))
        self.assertNotIn('pkill', source('res/oraxdesk.service'))


class SharedWindowsResources(unittest.TestCase):
    def test_no_shared_drivers(self):
        for file in ['src/platform/windows.rs', 'src/core_main.rs', 'src/flutter_ffi.rs',
                     'src/platform/windows/verified_update.rs', 'res/msi/Package/Fragments/ShortcutProperties.wxs',
                     'res/msi/Package/Components/RustDesk.wxs', 'res/msi/Package/Fragments/CustomActions.wxs',
                     'res/msi/CustomActions/CustomActions.def', 'res/msi/CustomActions/CustomActions.cpp',
                     'res/msi/CustomActions/CustomActions.vcxproj']:
            with self.subTest(file=file):
                data = source(file)
                if file.endswith('.wxs'):
                    ElementTree.fromstring(data)
                self.assertNotRegex(data, r'--(?:un)?install-(?:amyuni-idd|remote-printer)|remote_printer::(?:install_update|uninstall)_printer|SetPrinterInstallDefault|RemoveAmyuniIdd|\b(?:Uninstall|Install)Printer\b|RemotePrinter.cpp')
        display = source('src/virtual_display_manager.rs').split('pub mod amyuni_idd')[1].split('mod windows')[0]
        self.assertNotRegex(display, 'usbmmidd|device_io_control|install_driver')

    def test_resolution_request_checks_adapter_before_any_change(self):
        request = source('src/server/connection.rs').split('fn change_resolution(&mut self,')[1].split('pub async fn')[0]
        guard = 'if !virtual_display_manager::can_change_resolution(&name)'
        self.assertIn(guard, request)
        for action in ('change_resolution_if_is_virtual_display(', 'set_last_changed_resolution(',
                       'crate::platform::change_resolution('):
            self.assertIn('return;', request.split(action)[0].split(guard)[1])

    def test_resolution_restore_rechecks_adapter_at_windows_write(self):
        restore = source('src/server/display_service.rs').split('pub fn restore_resolutions()')[1]
        self.assertIn('crate::platform::change_resolution(name,', restore.split('CHANGED_RESOLUTIONS.write')[0])
        write = source('src/platform/windows.rs').split('fn change_resolution_directly(')[1].split('ChangeDisplaySettingsExW(')[0]
        self.assertRegex(write, r'if !crate::virtual_display_manager::can_change_resolution\(name\)\s*\{\s*return Ok\(\(\)\);')

    def test_owned_overlay(self):
        top = source('src/privacy_mode/win_topmost_window.rs')
        self.assertIn('"OraxDeskPrivacyWindow"', top)
        self.assertIn('proc_info.dwProcessId', top)
        self.assertIn('GetWindowThreadProcessId', top)
        self.assertIn('WaitForSingleObject', top)
        self.assertLess(top.index('broker.1 != pid'), top.index('WM_SETTEXT'))
        self.assertLess(top.index('actual != pid'), top.index('WM_SETTEXT'))
        self.assertNotIn('if wait_find_privacy_hwnds(', top)
        self.assertIn('!owned_overlay(hwnd as usize, pid)', top)
        self.assertIn('exclude_owned', source('src/privacy_mode/win_mag.rs'))
        mag = source('libs/scrap/src/dxgi/mag.rs')
        self.assertIn('GetWindowThreadProcessId', mag)
        self.assertLess(mag.index('!check(hwnd as usize, pid)'), mag.index('hwnds.push(hwnd)'))
        self.assertIn('owner.is_some() && hwnds.is_empty()', mag)
        self.assertEqual(mag.count('find_windows(cls, name, owner)'), 2)

if __name__ == '__main__':
    unittest.main()
