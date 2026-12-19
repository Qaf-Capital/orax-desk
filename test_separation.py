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
