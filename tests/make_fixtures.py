#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_fixtures.py - build synthetic test inputs for preflight.py.

Everything here is fake and generated from scratch: tiny Mach-O files with a
hand-built code-signature blob, fake provisioning profiles, sample projects,
metadata and screenshots. No real app, certificate or account data is used.

  python3 tests/make_fixtures.py <output-dir>
"""
import json
import os
import plistlib
import struct
import sys
import zipfile
import zlib
from datetime import datetime, timedelta, timezone

ARM64 = (0x0100000C, 0)
X86_64 = (0x01000007, 3)
FAKE_TEAM = "ABCDE12345"  # not a real Team ID


def ver(s):
    a, b, c = (list(map(int, s.split("."))) + [0, 0])[:3]
    return (a << 16) | (b << 8) | c


def superblob(identifier, entitlements=None, cert=None, flags=0, team=FAKE_TEAM):
    ident = identifier.encode() + b"\0"
    teamb = team.encode() + b"\0" if team else b""
    hdr_len = 88
    ident_off = hdr_len
    team_off = ident_off + len(ident) if team else 0
    cd_len = hdr_len + len(ident) + len(teamb)
    cd = struct.pack(">IIIIIIIIIBBBBIIIIQ", 0xFADE0C02, cd_len, 0x20400, flags, cd_len, ident_off, 0, 0, 0, 32, 2, 0, 12, 0, 0, team_off, 0, 0)
    cd = cd.ljust(hdr_len, b"\0")
    cd = cd[:48] + struct.pack(">I", team_off) + cd[52:]
    cd += ident + teamb
    blobs = [(0, cd)]
    if entitlements is not None:
        x = plistlib.dumps(entitlements, fmt=plistlib.FMT_XML)
        blobs.append((5, struct.pack(">II", 0xFADE7171, 8 + len(x)) + x))
    if cert:
        c = b"\x30\x82fake-cms" + cert.encode() + b"\0" * 16
        blobs.append((0x10000, struct.pack(">II", 0xFADE0B01, 8 + len(c)) + c))
    head = 12 + 8 * len(blobs)
    index, body, off = b"", b"", head
    for t, b in blobs:
        index += struct.pack(">II", t, off)
        body += b
        off += len(b)
    return struct.pack(">III", 0xFADE0CC0, head + len(body), len(blobs)) + index + body


def thin_macho(cpu, platform=1, minos="12.0", sdk="26.0", sig=None, markers=b""):
    cmds = struct.pack("<IIIIII", 0x32, 24, platform, ver(minos), ver(sdk), 0)
    ncmds = 1
    if sig is not None:
        ncmds += 1
        cmds_len = len(cmds) + 16
    else:
        cmds_len = len(cmds)
    header_len = 32
    payload = b"\0" * 16 + markers + b"\0" * 16
    sig_off = header_len + cmds_len + len(payload)
    sig_off += (16 - sig_off % 16) % 16
    if sig is not None:
        cmds += struct.pack("<IIII", 0x1D, 16, sig_off, len(sig))
    header = struct.pack("<IiiIIIII", 0xFEEDFACF, cpu[0], cpu[1], 2, ncmds, len(cmds), 0x85, 0)
    data = header + cmds + payload
    data = data.ljust(sig_off, b"\0")
    if sig is not None:
        data += sig
    return data


def fat_macho(slices):
    out = struct.pack(">II", 0xCAFEBABE, len(slices))
    offset = 0x4000
    table, bodies = b"", b""
    cur = offset
    for cpu, data in slices:
        table += struct.pack(">iiIII", cpu[0], cpu[1], cur, len(data), 14)
        pad = (0x4000 - len(data) % 0x4000) % 0x4000
        bodies += data + b"\0" * pad
        cur += len(data) + pad
    return (out + table).ljust(offset, b"\0") + bodies


def write(path, data, mode="wb"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode) as f:
        f.write(data)


def wplist(path, obj):
    write(path, plistlib.dumps(obj))


def png(path, w, h, alpha=False):
    color_type = 6 if alpha else 2
    bpp = 4 if alpha else 3
    raw = b"".join(b"\0" + b"\x80" * (w * bpp) for _ in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, color_type, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    write(path, data)


def profile(path, devices=None, all_devices=False, days=200, gta=False):
    p = {"Name": "Fake Profile", "TeamIdentifier": [FAKE_TEAM], "ExpirationDate": datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=days),
         "Entitlements": {"com.apple.application-identifier": FAKE_TEAM + ".com.example.app", "com.apple.security.get-task-allow": gta}}
    if devices:
        p["ProvisionedDevices"] = devices
    if all_devices:
        p["ProvisionsAllDevices"] = True
    write(path, b"\x30\x80fake-cms-header" + plistlib.dumps(p, fmt=plistlib.FMT_XML) + b"\0fake-signature")


VALID_PM = {
    "NSPrivacyTracking": False, "NSPrivacyTrackingDomains": [], "NSPrivacyCollectedDataTypes": [],
    "NSPrivacyAccessedAPITypes": [
        {"NSPrivacyAccessedAPIType": "NSPrivacyAccessedAPICategoryUserDefaults", "NSPrivacyAccessedAPITypeReasons": ["CA92.1"]},
        {"NSPrivacyAccessedAPIType": "NSPrivacyAccessedAPICategorySystemBootTime", "NSPrivacyAccessedAPITypeReasons": ["35F9.1"]},
    ],
}


def good_mac(out):
    app = os.path.join(out, "GoodMac.app", "Contents")
    wplist(os.path.join(app, "Info.plist"), {
        "CFBundleIdentifier": "com.example.goodmac", "CFBundleExecutable": "GoodMac", "CFBundleName": "GoodMac",
        "CFBundleShortVersionString": "1.2.0", "CFBundleVersion": "42", "LSMinimumSystemVersion": "13.0",
        "LSApplicationCategoryType": "public.app-category.productivity", "ITSAppUsesNonExemptEncryption": False,
        "CFBundleIconName": "AppIcon", "CFBundleIconFile": "AppIcon",
        "NSHumanReadableCopyright": "2026 Example",
        "NSDesktopFolderUsageDescription": "Lets you drop files from the Desktop into a project.",
    })
    ents = {"com.apple.security.app-sandbox": True, "com.apple.security.files.user-selected.read-write": True,
            "com.apple.security.network.client": True, "com.apple.application-identifier": FAKE_TEAM + ".com.example.goodmac"}
    markers = b"NSUserDefaults\0_mach_absolute_time\0"
    sig = lambda e, ident: superblob(ident, e, "3rd Party Mac Developer Application: Example Dev (" + FAKE_TEAM + ")", flags=0x10000)
    write(os.path.join(app, "MacOS", "GoodMac"), fat_macho([(X86_64, thin_macho(X86_64, sig=sig(ents, "com.example.goodmac"), markers=markers)),
                                                          (ARM64, thin_macho(ARM64, sig=sig(ents, "com.example.goodmac"), markers=markers))]))
    helper = os.path.join(app, "Library", "LoginItems", "GoodHelper.app", "Contents")
    wplist(os.path.join(helper, "Info.plist"), {"CFBundleIdentifier": "com.example.goodmac.helper", "CFBundleExecutable": "GoodHelper",
                                                "CFBundleShortVersionString": "1.2.0", "CFBundleVersion": "42"})
    write(os.path.join(helper, "MacOS", "GoodHelper"), thin_macho(ARM64, sig=sig({"com.apple.security.app-sandbox": True}, "com.example.goodmac.helper")))
    wplist(os.path.join(app, "Resources", "PrivacyInfo.xcprivacy"), VALID_PM)
    write(os.path.join(app, "Resources", "AppIcon.icns"), b"icns\0\0\0\x10ic10\0\0\0\x08")
    profile(os.path.join(app, "embedded.provisionprofile"))


def bad_mac(out):
    app = os.path.join(out, "BadMac.app", "Contents")
    wplist(os.path.join(app, "Info.plist"), {
        "CFBundleIdentifier": "$(PRODUCT_BUNDLE_IDENTIFIER)", "CFBundleExecutable": "BadMac",
        "CFBundleShortVersionString": "1.0 beta", "CFBundleVersion": "build-7",
        "NSCameraUsageDescription": "", "NSLocationWhenInUseUsageDescription": "Used for weather.",
        "SUFeedURL": "https://example.com/appcast.xml",
    })
    ents = {"com.apple.security.get-task-allow": True, "com.apple.security.device.camera": True,
            "com.apple.security.personal-information.addressbook": True,
            "com.apple.security.temporary-exception.files.absolute-path.read-write": ["/"],
            "com.apple.security.network.server": True, "com.apple.security.cs.disable-library-validation": True}
    markers = b"NSUserDefaults\0_statfs\0NSFileModificationDate\0SPUStandardUpdaterController\0SMJobBless\0"
    write(os.path.join(app, "MacOS", "BadMac"), thin_macho(X86_64, sig=superblob("com.example.badmac", ents, "Developer ID Application: Example Dev (" + FAKE_TEAM + ")"), markers=markers))
    helper = os.path.join(app, "Library", "LoginItems", "BadHelper.app", "Contents")
    wplist(os.path.join(helper, "Info.plist"), {"CFBundleIdentifier": "com.example.badmac.helper", "CFBundleExecutable": "BadHelper",
                                                "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1"})
    write(os.path.join(helper, "MacOS", "BadHelper"), thin_macho(X86_64, sig=superblob("com.example.badmac.helper", {}, None, flags=0x2)))
    write(os.path.join(app, "MacOS", "unsigned-tool"), thin_macho(X86_64, sig=None))
    wplist(os.path.join(app, "Resources", "PrivacyInfo.xcprivacy"), {
        "NSPrivacyTracking": True, "NSPrivacyTrackingDomains": [],
        "NSPrivacyAccessedAPITypes": [
            {"NSPrivacyAccessedAPIType": "NSPrivacyAccessedAPICategoryUserDefaults", "NSPrivacyAccessedAPITypeReasons": ["E174.1"]},
            {"NSPrivacyAccessedAPIType": "NSPrivacyAccessedAPICategoryClipboard", "NSPrivacyAccessedAPITypeReasons": ["XXXX.1"]},
            {"NSPrivacyAccessedAPIType": "NSPrivacyAccessedAPICategoryFileTimestamp", "NSPrivacyAccessedAPITypeReasons": []},
        ]})
    write(os.path.join(app, "Frameworks", "Sparkle.framework", "Versions", "A", "Sparkle"), b"not-macho")
    profile(os.path.join(app, "embedded.provisionprofile"), all_devices=True)


def bad_ipa(out):
    tmp = os.path.join(out, "_ipa", "Payload", "BadPhone.app")
    wplist(os.path.join(tmp, "Info.plist"), {
        "CFBundleIdentifier": "com.example.badphone", "CFBundleExecutable": "BadPhone",
        "CFBundleShortVersionString": "2.0.0", "CFBundleVersion": "3", "MinimumOSVersion": "15.0",
        "NSCameraUsageDescription": "TODO", "NSPhotoLibraryUsageDescription": "Photos",
        "NSDesktopFolderUsageDescription": "Copied from a Mac target by mistake.",
    })
    write(os.path.join(tmp, "BadPhone"), thin_macho(ARM64, platform=2, minos="15.0", sdk="17.5",
                                                   sig=superblob("com.example.badphone", {"get-task-allow": True}, "Apple Development: Example Dev (" + FAKE_TEAM + ")"),
                                                   markers=b"NSUserDefaults\0_mach_absolute_time\0"))
    profile(os.path.join(tmp, "embedded.mobileprovision"), devices=["00008110-000000000000001E"], gta=True)
    ipa = os.path.join(out, "BadPhone.ipa")
    with zipfile.ZipFile(ipa, "w") as z:
        for d, _s, fs in os.walk(os.path.join(out, "_ipa")):
            for f in fs:
                full = os.path.join(d, f)
                z.write(full, os.path.relpath(full, os.path.join(out, "_ipa")))


PBX = """// !$*UTF8*$!
{
	objects = {
		A1 /* Release */ = {
			isa = XCBuildConfiguration;
			buildSettings = {
				CODE_SIGN_ENTITLEMENTS = BadProject/BadProject.entitlements;
				CURRENT_PROJECT_VERSION = 1;
				GENERATE_INFOPLIST_FILE = YES;
				INFOPLIST_KEY_NSMicrophoneUsageDescription = "Records voice memos you attach to notes.";
				MACOSX_DEPLOYMENT_TARGET = 13.0;
				MARKETING_VERSION = "1.0-beta";
				PRODUCT_BUNDLE_IDENTIFIER = com.example.badproject;
				SDKROOT = macosx;
			};
			name = Release;
		};
	};
}
"""

SWIFT = """import SwiftUI
import Sparkle
import AVFoundation

final class Settings {
    let defaults = UserDefaults.standard
    var isReviewMode: Bool { defaults.bool(forKey: "flag") }
    let exportPath = "/Users/alice/Documents/export"
    func camera() { AVCaptureDevice.requestAccess(for: .video) { _ in } }
    func signUp() {}
    // Enter your license key to unlock Pro
}
"""


def bad_project(out):
    root = os.path.join(out, "BadProject")
    write(os.path.join(root, "BadProject.xcodeproj", "project.pbxproj"), PBX.encode())
    wplist(os.path.join(root, "BadProject", "BadProject.entitlements"), {"com.apple.security.network.client": True, "com.apple.security.application-groups": ["shared.example"]})
    write(os.path.join(root, "BadProject", "Settings.swift"), SWIFT.encode())
    write(os.path.join(root, "BadProject", "en.lproj", "Localizable.strings"), '"welcome" = "Lorem ipsum dolor sit amet. Also on Android!";'.encode())
    icon = os.path.join(root, "BadProject", "Assets.xcassets", "AppIcon.appiconset")
    png(os.path.join(icon, "icon_512.png"), 512, 512)
    write(os.path.join(icon, "Contents.json"), json.dumps({"images": [{"idiom": "mac", "size": "512x512", "scale": "1x", "filename": "icon_512.png"}]}).encode())


def good_project(out):
    root = os.path.join(out, "GoodProject")
    pbx = PBX.replace("1.0-beta", "1.0.0").replace("CURRENT_PROJECT_VERSION = 1;", "CURRENT_PROJECT_VERSION = 1;\n\t\t\t\tENABLE_APP_SANDBOX = YES;\n\t\t\t\tINFOPLIST_KEY_LSApplicationCategoryType = \"public.app-category.productivity\";\n\t\t\t\tINFOPLIST_KEY_ITSAppUsesNonExemptEncryption = NO;\n\t\t\t\tINFOPLIST_KEY_NSCameraUsageDescription = \"Lets you scan paper documents with the Mac camera.\";")
    write(os.path.join(root, "GoodProject.xcodeproj", "project.pbxproj"), pbx.encode())
    wplist(os.path.join(root, "GoodProject", "GoodProject.entitlements"), {"com.apple.security.app-sandbox": True, "com.apple.security.files.user-selected.read-only": True})
    write(os.path.join(root, "GoodProject", "Settings.swift"), b"import AVFoundation\nlet d = UserDefaults.standard\nfunc cam() { AVCaptureDevice.requestAccess(for: .video) { _ in } }\n")
    wplist(os.path.join(root, "GoodProject", "PrivacyInfo.xcprivacy"), VALID_PM)
    icon = os.path.join(root, "GoodProject", "Assets.xcassets", "AppIcon.appiconset")
    png(os.path.join(icon, "icon_1024.png"), 1024, 1024)
    write(os.path.join(icon, "Contents.json"), json.dumps({"images": [{"idiom": "mac", "size": "512x512", "scale": "2x", "filename": "icon_1024.png"}]}).encode())


def metadata_and_shots(out):
    bad = {
        "privacyPolicyUrl": "", "supportUrl": "example.com/support", "copyright": "",
        "locales": {
            "en-US": {"name": "Super Clipboard Manager Pro - Best Free Tool", "subtitle": "Free for a limited time", "keywords": "clipboard,ai,ChatGPT,android,history",
                      "description": "<b>Best</b> clipboard app.", "whatsNew": ""},
            "zh-Hans": {"name": "剪贴板", "subtitle": "安卓同款", "keywords": "剪贴板,历史记录,效率工具,文件中转,截图,拖拽,收集,复制粘贴,笔记,快捷键,菜单栏,免费",
                        "description": "接入 ChatGPT 的剪贴板工具。", "whatsNew": "修复问题"},
        }}
    good = {
        "privacyPolicyUrl": "https://example.com/privacy", "supportUrl": "https://example.com/support", "copyright": "2026 Example",
        "firstVersion": True,
        "locales": {"en-US": {"name": "Example Shelf", "subtitle": "Keep files at hand", "keywords": "files,shelf,drag,drop,clipboard",
                              "description": "A tidy shelf for files you are working with."},
                    "zh-Hans": {"name": "示例收纳架", "subtitle": "常用文件随手放", "keywords": "文件,拖拽,收纳,效率",
                                "description": "把正在处理的文件先放在这里。"}}}
    write(os.path.join(out, "metadata.bad.json"), json.dumps(bad, ensure_ascii=False, indent=2).encode())
    write(os.path.join(out, "metadata.good.json"), json.dumps(good, ensure_ascii=False, indent=2).encode())
    png(os.path.join(out, "shots.bad", "01.png"), 1920, 1080)
    png(os.path.join(out, "shots.bad", "02.png"), 1280, 800, alpha=True)
    png(os.path.join(out, "shots.good", "01.png"), 1280, 800)
    png(os.path.join(out, "shots.good", "02.png"), 1440, 900)


def single_files(out):
    wplist(os.path.join(out, "ios-Info.plist"), {"CFBundleIdentifier": "com.example.x", "CFBundleShortVersionString": "v1.0", "CFBundleVersion": "1",
                                                 "LSRequiresIPhoneOS": True, "NSCameraUsageDescription": "camera", "ITSAppUsesNonExemptEncryption": False})
    write(os.path.join(out, "broken.entitlements"), b"<plist><dict><key>oops</key></dict>")


def main():
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "fixtures-out")
    os.makedirs(out, exist_ok=True)
    good_mac(out)
    bad_mac(out)
    bad_ipa(out)
    bad_project(out)
    good_project(out)
    metadata_and_shots(out)
    single_files(out)
    print(out)


if __name__ == "__main__":
    main()
