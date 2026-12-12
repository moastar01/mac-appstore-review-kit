#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
preflight.py - App Store (macOS first, iOS too) pre-submission checker.

Zero dependencies: Python 3.8+ standard library only. Runs on macOS, Linux and
Windows. On macOS it additionally calls codesign and reads extended attributes;
elsewhere those checks are reported as SKIP and the script falls back to
parsing the Mach-O code signature itself (structure only, no crypto check).

Usage:
  python3 preflight.py <path> [options]

<path> can be:
  - a built app:        MyApp.app  (macOS or iOS layout)
  - an archive:         MyApp.xcarchive
  - an iOS package:     MyApp.ipa
  - an Xcode project folder (the folder that contains *.xcodeproj)
  - a single file:      Info.plist / *.entitlements / PrivacyInfo.xcprivacy

Options:
  --platform macos|ios|auto   Force the target platform (default: auto)
  --metadata FILE.json        Also lint App Store metadata (templates/metadata.example.json)
  --screenshots DIR           Also lint screenshot sizes, count and alpha channels
  --lang en|zh                Report language (default: zh if $LANG starts with zh, else en)
  --format text|md|json       Output format (default: text)
  --strict                    Exit 1 on WARN as well as FAIL
  --no-source                 Skip the source-code heuristics in project mode

Exit codes: 0 = no FAIL (and no WARN with --strict), 1 = problems found, 2 = usage error.

Passing does not guarantee approval. The script catches mechanical problems;
App Review also judges what no script can see. Every finding links to the
Apple source it is based on. Findings marked "heuristic" come from pattern
matching and can be false positives.

License: MIT. (c) moastar - https://moastar.com
"""
from __future__ import annotations

import argparse
import json
import os
import plistlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone

VERSION = "0.2.1"
BT = chr(96)

# --------------------------------------------------------------------------
# Official references (checked 2026-12-11, see references/sources.md)
# --------------------------------------------------------------------------
GL = "https://developer.apple.com/app-store/review/guidelines/"
REF = {
    "guidelines": GL,
    "2.1": GL + "#2.1",
    "2.3": GL + "#2.3",
    "2.4.5": GL + "#2.4.5",
    "2.5": GL + "#2.5",
    "3.1.1": GL + "#3.1.1",
    "4.8": GL + "#4.8",
    "5.1.1": GL + "#5.1.1",
    "sandbox": "https://developer.apple.com/documentation/security/app-sandbox",
    "sandbox_files": "https://developer.apple.com/documentation/security/accessing-files-from-the-macos-app-sandbox",
    "helper": "https://developer.apple.com/documentation/xcode/embedding-a-helper-tool-in-a-sandboxed-app",
    "hardened": "https://developer.apple.com/documentation/security/hardened-runtime",
    "protected": "https://developer.apple.com/documentation/bundleresources/protected-resources",
    "privacy_manifest": "https://developer.apple.com/documentation/bundleresources/privacy-manifest-files",
    "rr_api": "https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api",
    "encryption": "https://developer.apple.com/documentation/bundleresources/information-property-list/itsappusesnonexemptencryption",
    "category": "https://developer.apple.com/documentation/bundleresources/information-property-list/lsapplicationcategorytype",
    "short_version": "https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleshortversionstring",
    "build_version": "https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleversion",
    "min_macos": "https://developer.apple.com/documentation/bundleresources/information-property-list/lsminimumsystemversion",
    "requirements": "https://developer.apple.com/news/upcoming-requirements/",
    "sdk_min": "https://developer.apple.com/support/upcoming-requirements/requirement-20260428a",
    "screenshots": "https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/",
    "pvi": "https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information/",
    "app_info": "https://developer.apple.com/help/app-store-connect/reference/app-information/app-information/",
    "smappservice": "https://developer.apple.com/documentation/servicemanagement/smappservice",
    "app_groups": "https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.security.application-groups",
    "notarize": "https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution",
}

# --------------------------------------------------------------------------
# Data tables (from Apple documentation)
# --------------------------------------------------------------------------
# Required-reason API categories -> approved reason codes (NSPrivacyAccessedAPIType docs)
RR_REASONS = {
    "NSPrivacyAccessedAPICategoryFileTimestamp": {"DDA9.1", "C617.1", "3B52.1", "0A2A.1"},
    "NSPrivacyAccessedAPICategorySystemBootTime": {"35F9.1", "8FFB.1", "3D61.1"},
    "NSPrivacyAccessedAPICategoryDiskSpace": {"85F4.1", "E174.1", "7D9E.1", "B728.1"},
    "NSPrivacyAccessedAPICategoryActiveKeyboards": {"3EC4.1", "54BD.1"},
    "NSPrivacyAccessedAPICategoryUserDefaults": {"CA92.1", "1C8F.1", "C56D.1", "AC6B.1"},
}
SDK_ONLY_REASONS = {"0A2A.1", "C56D.1"}  # "may only be declared by third-party SDKs"

RR_SOURCE_PATTERNS = {
    "NSPrivacyAccessedAPICategoryUserDefaults": r"\b(UserDefaults|NSUserDefaults)\b|@AppStorage\b",
    "NSPrivacyAccessedAPICategorySystemBootTime": r"\b(systemUptime|mach_absolute_time)\b",
    "NSPrivacyAccessedAPICategoryDiskSpace": r"\b(volumeAvailableCapacity\w*Key|volumeTotalCapacityKey|systemFreeSize|systemSize|NSFileSystemFreeSize|NSFileSystemSize|f?statv?fs)\b",
    "NSPrivacyAccessedAPICategoryActiveKeyboards": r"\bactiveInputModes\b",
    "NSPrivacyAccessedAPICategoryFileTimestamp": r"\b(creationDate|contentModificationDateKey|creationDateKey|fileModificationDate|NSFileCreationDate|NSFileModificationDate|NSURLContentModificationDateKey|NSURLCreationDateKey|getattrlist\w*|fgetattrlist|fstatat|lstat|fstat)\b|\.modificationDate\b|\bstat\s*\(",
}
RR_BINARY_MARKERS = {
    "NSPrivacyAccessedAPICategoryUserDefaults": [b"NSUserDefaults"],
    "NSPrivacyAccessedAPICategorySystemBootTime": [b"_mach_absolute_time", b"systemUptime"],
    "NSPrivacyAccessedAPICategoryDiskSpace": [b"_statfs", b"_statvfs", b"_fstatfs", b"NSFileSystemFreeSize", b"NSURLVolumeAvailableCapacity"],
    "NSPrivacyAccessedAPICategoryActiveKeyboards": [b"activeInputModes"],
    "NSPrivacyAccessedAPICategoryFileTimestamp": [b"NSFileModificationDate", b"NSFileCreationDate", b"NSURLContentModificationDateKey", b"NSURLCreationDateKey", b"_getattrlist", b"_fstat", b"_lstat"],
}

# Usage-description keys -> platforms Apple documents them for (protected-resources)
USAGE_KEYS = {
    "NSAppBundlesUsageDescription": "macos", "NSAppDataUsageDescription": "macos",
    "NSAppleEventsUsageDescription": "macos", "NSAppleMusicUsageDescription": "ios,macos",
    "NSAudioCaptureUsageDescription": "macos", "NSBluetoothAlwaysUsageDescription": "ios,macos",
    "NSBluetoothPeripheralUsageDescription": "ios", "NSCalendarsFullAccessUsageDescription": "ios,macos",
    "NSCalendarsUsageDescription": "ios,macos", "NSCalendarsWriteOnlyAccessUsageDescription": "ios,macos",
    "NSCameraUsageDescription": "ios,macos", "NSContactsUsageDescription": "ios,macos",
    "NSDesktopFolderUsageDescription": "macos", "NSDocumentsFolderUsageDescription": "macos",
    "NSDownloadsFolderUsageDescription": "macos", "NSFaceIDUsageDescription": "ios",
    "NSFileProviderDomainUsageDescription": "macos", "NSFileProviderPresenceUsageDescription": "macos",
    "NSHealthShareUsageDescription": "ios", "NSHealthUpdateUsageDescription": "ios",
    "NSHomeKitUsageDescription": "ios", "NSLocalNetworkUsageDescription": "ios,macos",
    "NSLocationAlwaysAndWhenInUseUsageDescription": "ios", "NSLocationAlwaysUsageDescription": "ios",
    "NSLocationUsageDescription": "ios,macos", "NSLocationWhenInUseUsageDescription": "ios",
    "NSMicrophoneUsageDescription": "ios,macos", "NSMotionUsageDescription": "ios,macos",
    "NSNetworkVolumesUsageDescription": "macos", "NSPhotoLibraryAddUsageDescription": "ios",
    "NSPhotoLibraryUsageDescription": "ios,macos", "NSRemindersFullAccessUsageDescription": "ios,macos",
    "NSRemindersUsageDescription": "ios,macos", "NSRemovableVolumesUsageDescription": "macos",
    "NSSiriUsageDescription": "ios", "NSSpeechRecognitionUsageDescription": "ios,macos",
    "NSSystemAdministrationUsageDescription": "macos", "NSSystemExtensionUsageDescription": "ios,macos",
    "NSUserTrackingUsageDescription": "ios", "NSFinancialDataUsageDescription": "ios",
}

# macOS sandbox entitlement -> usage description keys (any one satisfies)
ENT_USAGE = {
    "com.apple.security.device.camera": ["NSCameraUsageDescription"],
    "com.apple.security.device.audio-input": ["NSMicrophoneUsageDescription"],
    "com.apple.security.device.microphone": ["NSMicrophoneUsageDescription"],
    "com.apple.security.personal-information.location": ["NSLocationUsageDescription"],
    "com.apple.security.personal-information.addressbook": ["NSContactsUsageDescription"],
    "com.apple.security.personal-information.calendars": ["NSCalendarsFullAccessUsageDescription", "NSCalendarsUsageDescription", "NSCalendarsWriteOnlyAccessUsageDescription"],
    "com.apple.security.personal-information.photos-library": ["NSPhotoLibraryUsageDescription"],
    "com.apple.security.automation.apple-events": ["NSAppleEventsUsageDescription"],
    "com.apple.security.device.bluetooth": ["NSBluetoothAlwaysUsageDescription"],
}

# Source API (heuristic) -> (platforms, usage keys any-of, label)
API_USAGE = [
    (r"requestAccess\(\s*for:\s*\.video|AVMediaTypeVideo|AVCaptureDevice\.default\([^)]*\.video", "ios,macos", ["NSCameraUsageDescription"], "camera"),
    (r"requestAccess\(\s*for:\s*\.audio|AVMediaTypeAudio|AVAudioRecorder|\.inputNode\b", "ios,macos", ["NSMicrophoneUsageDescription"], "microphone"),
    (r"\bCLLocationManager\b", "ios", ["NSLocationWhenInUseUsageDescription", "NSLocationAlwaysAndWhenInUseUsageDescription"], "location"),
    (r"\bCLLocationManager\b", "macos", ["NSLocationUsageDescription"], "location"),
    (r"\bCNContactStore\b", "ios,macos", ["NSContactsUsageDescription"], "contacts"),
    (r"requestFullAccessToEvents|requestWriteOnlyAccessToEvents|requestAccess\(\s*to:\s*\.event", "ios,macos", ["NSCalendarsFullAccessUsageDescription", "NSCalendarsWriteOnlyAccessUsageDescription", "NSCalendarsUsageDescription"], "calendars"),
    (r"requestFullAccessToReminders|requestAccess\(\s*to:\s*\.reminder", "ios,macos", ["NSRemindersFullAccessUsageDescription", "NSRemindersUsageDescription"], "reminders"),
    (r"\bPHPhotoLibrary\b", "ios,macos", ["NSPhotoLibraryUsageDescription", "NSPhotoLibraryAddUsageDescription"], "photos"),
    (r"\bCBCentralManager\b|\bCBPeripheralManager\b", "ios,macos", ["NSBluetoothAlwaysUsageDescription"], "bluetooth"),
    (r"\bSFSpeechRecognizer\b", "ios,macos", ["NSSpeechRecognitionUsageDescription"], "speech recognition"),
    (r"\bNSAppleScript\b|\bSBApplication\b|\bNSUserAppleScriptTask\b|AESendMessage", "macos", ["NSAppleEventsUsageDescription"], "Apple events"),
    (r"\bATTrackingManager\b", "ios", ["NSUserTrackingUsageDescription"], "App Tracking Transparency"),
    (r"\bLAContext\b", "ios", ["NSFaceIDUsageDescription"], "Face ID"),
    (r"\bNWBrowser\b|\bNetServiceBrowser\b|\bNWListener\b", "ios,macos", ["NSLocalNetworkUsageDescription"], "local network"),
]

MAC_SCREENSHOT_SIZES = {(1280, 800), (1440, 900), (2560, 1600), (2880, 1800)}
EXCLUDE_DIRS = {".git", "Pods", "Carthage", "DerivedData", ".build", "build", "node_modules", "SourcePackages", "vendor", ".swiftpm", "fastlane",
                ".appstore-review", ".claude", ".cursor", ".codex", ".agents", "appstore-review-skill", "mac-appstore-review-kit"}
EXCLUDE_SUFFIX = (".xcodeproj", ".xcworkspace", ".app", ".xcarchive", ".dSYM", ".framework")
SOURCE_EXT = {".swift", ".m", ".mm", ".h", ".c", ".cpp"}

# --------------------------------------------------------------------------
# Messages: id -> (en title, zh title, en fix, zh fix)
# --------------------------------------------------------------------------
M = {
 "parse_error": ("Could not parse {file}", "无法解析 {file}", "Fix the plist/JSON syntax (plutil -lint on macOS).", "修复 plist/JSON 语法（macOS 上可用 plutil -lint 检查）。"),
 "missing_key": ("Info.plist is missing {key}", "Info.plist 缺少 {key}", "Add {key} to the target's Info.plist or build settings.", "在 target 的 Info.plist 或 Build Settings 中补上 {key}。"),
 "unresolved_var": ("{key} still contains an unresolved build variable: {value}", "{key} 里还有未展开的构建变量：{value}", "Built bundles must contain final values. Check the build setting that should expand it.", "打包产物里必须是最终值，检查对应的 Build Setting。"),
 "short_version_bad": ("CFBundleShortVersionString '{value}' is not period-separated integers", "CFBundleShortVersionString「{value}」不是用点分隔的整数", "Use a version such as 1.2.0 (digits and periods only).", "改成 1.2.0 这种只含数字和点的格式。"),
 "short_version_parts": ("CFBundleShortVersionString '{value}' has {n} component(s); Apple documents the format as three integers", "CFBundleShortVersionString「{value}」只有 {n} 段，Apple 文档写的是三段整数", "Prefer Major.Minor.Patch, e.g. 1.0.0, to match Apple's documented format.", "建议用 主.次.修订（例如 1.0.0），与 Apple 文档的格式一致。"),
 "build_version_bad": ("CFBundleVersion '{value}' is not one to three period-separated integers", "CFBundleVersion「{value}」不是 1~3 段点分隔整数", "Use a build number such as 42 or 1.0.42, and increase it for every upload.", "改成 42 或 1.0.42 这种格式，每次上传都要递增。"),
 "no_category": ("LSApplicationCategoryType is missing", "缺少 LSApplicationCategoryType（App 分类）", "Set App Category in the target's General tab; it should match the primary category in App Store Connect.", "在 Target > General 设置 App Category，并与 App Store Connect 主分类一致。"),
 "bad_category": ("LSApplicationCategoryType '{value}' is not a public.app-category.* value", "LSApplicationCategoryType「{value}」不是 public.app-category.* 格式", "Pick a value from Apple's list.", "从 Apple 的分类列表里选一个值。"),
 "no_encryption_key": ("ITSAppUsesNonExemptEncryption is not set", "未设置 ITSAppUsesNonExemptEncryption", "Without it App Store Connect asks the export-compliance questions on every upload. Set NO only if you use no encryption or only exempt encryption; otherwise set YES and follow the documentation flow.", "不设置的话每次上传都要回答出口合规问题。只有不用加密或只用豁免加密时才设 NO，否则设 YES 并按文档准备材料。"),
 "no_min_os": ("{key} is not set", "未设置 {key}", "Declare the minimum OS version you actually test on.", "声明你实际测试过的最低系统版本。"),
 "no_icon": ("No app icon reference found (CFBundleIconName / CFBundleIconFile)", "没有找到 App 图标声明（CFBundleIconName / CFBundleIconFile）", "Add an AppIcon set to the asset catalog and select it as the target's App Icon.", "在 Assets 里添加 AppIcon，并在 target 中设为 App Icon。"),
 "usage_empty": ("{key} is empty or a placeholder: '{value}'", "{key} 为空或是占位文本：「{value}」", "Write a specific sentence: what you access and how the user benefits. Empty or generic purpose strings are a common 5.1.1 rejection.", "写清楚访问什么、对用户有什么用。空的或笼统的说明是 5.1.1 常见被拒原因。"),
 "usage_short": ("{key} is very short: '{value}'", "{key} 太短：「{value}」", "Name the feature that needs this access, e.g. 'Lets you scan documents with the camera.'", "说明是哪个功能需要这个权限，例如「用于拍摄并扫描文档」。"),
 "usage_wrong_platform": ("{key} is not documented for {platform}", "{key} 在 {platform} 上没有文档记载", "Harmless, but often a sign of a copied iOS Info.plist. Remove it if unused.", "通常无害，但可能是从 iOS 工程抄来的，没用到就删掉。"),
 "usage_missing_ent": ("Entitlement {ent} is enabled but none of {keys} is set", "开启了权限 {ent}，但没有设置 {keys} 中的任何一个", "Add the usage description. macOS shows it in the permission prompt; without it access fails or the app is terminated.", "补上用途说明。macOS 弹权限框时会显示它，缺失时访问会失败或 App 被系统终止。"),
 "usage_missing_api": ("Code appears to use {label} ({file}) but none of {keys} is set", "代码似乎用到了 {label}（{file}），但没有设置 {keys}", "Add the matching usage description, or ignore if this code is not in the shipping target.", "补上对应用途说明；如果这段代码不在上架 target 里可以忽略。"),
 "sandbox_off": ("App Sandbox is not enabled (com.apple.security.app-sandbox)", "未开启 App Sandbox（com.apple.security.app-sandbox）", "Mac App Store apps must be sandboxed (Guideline 2.4.5(i)). Add the App Sandbox capability.", "Mac App Store 应用必须开启沙盒（审核指南 2.4.5(i)）。在 Signing & Capabilities 添加 App Sandbox。"),
 "sandbox_ok": ("App Sandbox is enabled", "已开启 App Sandbox", "", ""),
 "nested_sandbox": ("Nested executable {name} is not sandboxed", "内嵌可执行文件 {name} 没有开启沙盒", "Helpers, login items, XPC services and extensions in a Mac App Store app each need the sandbox entitlement (command-line helpers: app-sandbox + com.apple.security.inherit).", "Mac App Store 应用里的 helper、登录项、XPC 服务和扩展都要单独开启沙盒（命令行 helper 需 app-sandbox + com.apple.security.inherit）。"),
 "get_task_allow": ("com.apple.security.get-task-allow is true in {name}", "{name} 里 com.apple.security.get-task-allow 为 true", "This is a debug-signed build. Archive with Release and export via Distribute App > App Store Connect.", "这是调试签名的包。用 Release 配置 Archive，并通过 Distribute App > App Store Connect 导出。"),
 "temp_exception": ("Temporary exception entitlement {ent}", "使用了临时例外权限 {ent}", "Prefer user-selected files, security-scoped bookmarks or app groups. If you keep it, App Store Connect asks for 'App Sandbox information' on each temporary exception: how to assess it, why the app needs it, what it enables (and a Feedback Assistant bug ID if it works around a missing sandbox feature): https://developer.apple.com/help/app-store-connect/reference/app-uploads/app-sandbox-information", "优先改用用户选择文件、security-scoped bookmark 或 App Group。如果保留，App Store Connect 要求为每个临时例外填写“App Sandbox 信息”：如何验证、为什么需要、启用了什么功能（若是为了绕过沙盒缺失的功能，还要附反馈助理的 Bug 编号）：https://developer.apple.com/help/app-store-connect/reference/app-uploads/app-sandbox-information"),
 "risky_ent": ("Entitlement {ent} needs a clear justification", "权限 {ent} 需要充分理由", "{why}", "{why_zh}"),
 "files_all": ("com.apple.security.files.all is enabled", "开启了 com.apple.security.files.all（访问全部文件）", "Broad file access draws scrutiny. Use user-selected access and bookmarks unless the core feature truly needs it, and explain in Review Notes which feature needs it.", "大范围文件访问会被重点审查。除非核心功能确实需要，改用用户选择 + 书签，并在审核备注说明是哪个功能需要。"),
 "app_group_format": ("App group '{value}' does not use group.<name> or <TeamID>.<name>", "App Group「{value}」不是 group.<名称> 或 <TeamID>.<名称> 格式", "Use one of the documented formats.", "改成文档里的两种格式之一。"),
 "hardened_info": ("Hardened Runtime flag is {state}", "Hardened Runtime：{state}", "Not required for Mac App Store builds, but required for Developer ID notarization.", "Mac App Store 不强制；走 Developer ID 公证则必须开启。"),
 "cs_ent": ("Hardened Runtime exception {ent}", "Hardened Runtime 例外权限 {ent}", "Each exception weakens protection. Keep only what you need and document why.", "每个例外都会削弱保护，只保留确实需要的并写明原因。"),
 "quarantine": ("{n} file(s) carry the com.apple.quarantine attribute, e.g. {file}", "{n} 个文件带有 com.apple.quarantine 属性，例如 {file}", "Since 2025-02-18 App Store Connect does not accept macOS uploads containing it. Remove it: xattr -dr com.apple.quarantine <App>.app, then re-sign.", "自 2025-02-18 起，App Store Connect 不接收带此属性的 macOS 包。用 xattr -dr com.apple.quarantine <App>.app 清除后重新签名。"),
 "quarantine_skip": ("Extended attributes not checked on this OS", "当前系统无法检查扩展属性", "Run this check on the Mac that uploads the build.", "请在负责上传的 Mac 上再跑一次。"),
 "unsigned": ("{name} has no code signature", "{name} 没有代码签名", "Archive and export from Xcode (Product > Archive > Distribute App).", "通过 Xcode 的 Product > Archive > Distribute App 导出。"),
 "adhoc": ("{name} is ad-hoc signed", "{name} 是 ad-hoc 签名", "Ad-hoc signatures cannot be uploaded. Sign with your distribution identity via Xcode.", "ad-hoc 签名无法上传，用 Xcode 以分发证书签名。"),
 "cert_kind": ("Signing identity looks like: {kind}", "签名身份看起来是：{kind}", "{advice}", "{advice_zh}"),
 "codesign_fail": ("codesign --verify failed: {err}", "codesign --verify 失败：{err}", "Re-export the archive; do not modify files after signing.", "重新导出；签名后不要再改动包内文件。"),
 "codesign_ok": ("codesign --verify --deep --strict passed", "codesign --verify --deep --strict 通过", "", ""),
 "codesign_skip": ("codesign not available; the signature was parsed but not cryptographically verified", "当前系统没有 codesign：已解析签名结构，但未做密码学校验", "Run on macOS for full verification.", "在 macOS 上运行可完整校验。"),
 "arch": ("Architectures of {name}: {archs}", "{name} 的架构：{archs}", "{advice}", "{advice_zh}"),
 "sdk_old": ("Built with SDK {sdk} ({plat}); uploads need Xcode 26 and the 26 SDKs since 2026-04-28", "使用 SDK {sdk}（{plat}）构建；自 2026-04-28 起上传需 Xcode 26 和 26 版 SDK", "Rebuild with a current Xcode.", "用新版 Xcode 重新构建。"),
 "sdk_info": ("Built for {plat} with SDK {sdk}, minimum OS {minos}", "构建平台 {plat}，SDK {sdk}，最低系统 {minos}", "Compare with the current upload requirements.", "对照当前上传要求确认。"),
 "profile": ("Provisioning profile: {kind}{extra}", "描述文件：{kind}{extra}", "{advice}", "{advice_zh}"),
 "profile_missing": ("No embedded provisioning profile found", "没有找到内嵌描述文件", "Builds exported for App Store Connect include one (embedded.provisionprofile / embedded.mobileprovision). Missing usually means a local or Developer ID build.", "按 App Store Connect 方式导出的包会带描述文件。缺失通常说明是本地包或 Developer ID 包。"),
 "pm_missing": ("No PrivacyInfo.xcprivacy found", "没有找到 PrivacyInfo.xcprivacy", "{advice}", "{advice_zh}"),
 "pm_ok": ("Privacy manifest found: {file}", "找到隐私清单：{file}", "", ""),
 "pm_bad_cat": ("Unknown required-reason category {cat} in {file}", "{file} 中有未知的 Required Reason 类别 {cat}", "Use one of the five documented NSPrivacyAccessedAPICategory* values.", "改成文档列出的 5 个类别之一。"),
 "pm_bad_reason": ("Reason {reason} is not valid for {cat}", "原因代码 {reason} 不属于 {cat}", "Valid codes: {valid}.", "有效代码：{valid}。"),
 "pm_sdk_reason": ("Reason {reason} may only be declared by third-party SDKs ({file})", "原因代码 {reason} 只能由第三方 SDK 声明（{file}）", "Pick an app-level reason that matches your use.", "改用与 App 实际用途相符的原因代码。"),
 "pm_no_reasons": ("{cat} has no reasons in {file}", "{file} 中 {cat} 没有填写原因", "Add at least one approved reason code.", "至少填一个有效原因代码。"),
 "pm_tracking_domains": ("NSPrivacyTracking is true but NSPrivacyTrackingDomains is empty", "NSPrivacyTracking 为 true，但 NSPrivacyTrackingDomains 为空", "List the domains used for tracking, or set tracking to false if you do not track.", "列出用于追踪的域名；不追踪就设为 false。"),
 "pm_undeclared": ("{cat} appears to be used ({where}) but is not declared in the privacy manifest", "似乎用到了 {cat}（{where}），但隐私清单没有声明", "Add an NSPrivacyAccessedAPITypes entry with the reason that matches your use.", "在 NSPrivacyAccessedAPITypes 中添加该类别及匹配的原因代码。"),
 "pm_framework": ("Embedded framework {name} has no privacy manifest", "内嵌框架 {name} 没有隐私清单", "Each bundle whose code uses required-reason APIs needs its own manifest. Update the SDK if its vendor provides one.", "使用 Required Reason API 的每个 bundle 都需要自己的清单；厂商已提供的话升级该 SDK。"),
 "sparkle": ("Sparkle / custom updater detected ({where})", "检测到 Sparkle 或自带更新机制（{where}）", "Mac App Store apps must update only through the Mac App Store (2.4.5(vii)). Exclude the updater from the App Store target.", "Mac App Store 应用只能通过商店更新（2.4.5(vii)），把更新框架从商店版 target 移除。"),
 "root": ("Privilege escalation API detected: {what} ({file})", "检测到提权 API：{what}（{file}）", "Mac App Store apps may not request root or use setuid (2.4.5(v)). Keep this feature for a Developer ID build.", "Mac App Store 应用不得申请 root 或使用 setuid（2.4.5(v)），该功能只放在 Developer ID 版本。"),
 "login_item": ("Launch-at-login code detected: {what} ({file})", "检测到开机启动代码：{what}（{file}）", "Only enable after explicit user consent (2.4.5(iii)): default off, with a visible toggle. SMAppService is the current API on macOS 13+.", "必须用户明确同意后才开启（2.4.5(iii)）：默认关闭，并提供可见开关。macOS 13+ 用 SMAppService。"),
 "accessibility": ("Accessibility / input monitoring / screen capture API: {what} ({file})", "检测到辅助功能 / 输入监控 / 屏幕录制相关 API：{what}（{file}）", "Explain in Review Notes why the core feature needs it and how to grant it; ask only when the feature is used; give a clear indication when recording (2.5.14). Whether a given use is accepted in a sandboxed app needs verification.", "在审核备注说明核心功能为何需要、如何授权；用到时再请求；有记录行为要明确提示（2.5.14）。沙盒应用里具体用法能否通过需核实。"),
 "license_key": ("License key / activation wording found ({file})", "发现许可证 / 激活码相关文字（{file}）", "Mac App Store apps may not require license keys (2.4.5(vi)) and must use In-App Purchase to unlock features (3.1.1).", "Mac App Store 应用不能要求许可证密钥（2.4.5(vi)），解锁功能须用 App 内购买（3.1.1）。"),
 "hidden": ("Possible review-detection / hidden feature switch: '{what}' ({file})", "疑似审核检测 / 隐藏功能开关：「{what}」（{file}）", "Hidden, dormant or undocumented features are grounds for removal (2.5.19). Remove it, or document the feature in Review Notes.", "隐藏、休眠或未说明的功能可导致下架（2.5.19）。删除，或在审核备注里说明。"),
 "private_api": ("Possible private framework use: {what} ({file})", "疑似使用私有框架：{what}（{file}）", "Apps may only use public APIs (2.5.1).", "只能使用公开 API（2.5.1）。"),
 "abs_path": ("Hard-coded user path '{what}' ({file})", "硬编码了用户路径「{what}」（{file}）", "Sandboxed apps cannot read or write outside their container without user selection (2.5.2). Use FileManager URLs, open panels and bookmarks.", "沙盒应用未经用户选择不能读写容器外路径（2.5.2）。改用 FileManager、打开面板和书签。"),
 "placeholder": ("Placeholder text '{what}' found ({file})", "发现占位文本「{what}」（{file}）", "Remove placeholder content before submission (2.1).", "提交前清理占位内容（2.1）。"),
 "other_platform": ("Mention of another platform '{what}' ({file})", "提到了其他平台「{what}」（{file}）", "Do not show other platforms in the app or metadata unless there is approved interactive functionality (2.3.10).", "App 和元数据中不要出现其他平台（2.3.10），除非有经批准的交互功能。"),
 "third_pay": ("Third-party payment SDK reference: {what} ({file})", "引用了第三方支付：{what}（{file}）", "Digital features and content must use In-App Purchase (3.1.1); physical goods and services may use other methods. Review manually.", "数字功能和内容必须用 App 内购买（3.1.1），实物商品和线下服务可用其他支付方式。需人工判断。"),
 "no_delete_account": ("Account creation found but no account deletion", "发现注册账号代码，但没有找到注销账号", "If the app supports account creation it must offer account deletion in the app (5.1.1(v)).", "支持注册账号就必须在 App 内提供注销（5.1.1(v)）。"),
 "social_login": ("Third-party login detected ({what}) without Sign in with Apple", "检测到第三方登录（{what}），未发现 Sign in with Apple", "4.8 requires an equivalent login option that limits data to name and email and allows a private email (Sign in with Apple qualifies), unless an exception applies.", "4.8 要求另外提供一个满足隐私条件的等效登录方式（Sign in with Apple 满足），符合例外情况除外。"),
 "icon_ok": ("App icon set contains a 1024 px image", "AppIcon 含 1024 像素图", "", ""),
 "icon_missing_1024": ("App icon set {file} has no 1024x1024 image", "图标集 {file} 缺少 1024×1024 图片", "Add the 1024 px image (macOS: 512pt @2x; iOS: single size / marketing).", "补上 1024 像素图（macOS：512pt @2x；iOS：单尺寸 / 营销图标）。"),
 "icon_alpha": ("iOS 1024 px icon {file} has an alpha channel", "iOS 1024 像素图标 {file} 带透明通道", "Export the iOS marketing icon without transparency.", "导出不带透明度的 iOS 营销图标。"),
 "icns_no_1024": ("{file} has no 1024 px (ic10) image", "{file} 没有 1024 像素（ic10）图像", "Rebuild the icon from an asset catalog that includes 512pt @2x.", "用包含 512pt @2x 的 AppIcon 重新生成。"),
 "meta_len": ("[{loc}] {field} is {n} {unit}; limit is {limit}", "[{loc}] {field} 为 {n} {unit}，上限 {limit}", "Shorten it.{note}", "请缩短。{note_zh}"),
 "meta_missing": ("[{loc}] {field} is missing", "[{loc}] 缺少 {field}", "Fill it in App Store Connect before submitting.", "提交前在 App Store Connect 填好。"),
 "meta_kw_short": ("[{loc}] keyword '{kw}' is two characters or fewer", "[{loc}] 关键词「{kw}」不超过两个字符", "Apple asks for keywords longer than two characters.", "Apple 要求每个关键词多于两个字符。"),
 "meta_kw_dup": ("[{loc}] keyword '{kw}' repeats the app name", "[{loc}] 关键词「{kw}」与 App 名称重复", "The name and company name are already searchable; spend the bytes on other terms.", "名称和开发者名本身可被搜索，把字节留给别的词。"),
 "meta_price": ("[{loc}] {field} mentions price/promotion: '{what}'", "[{loc}] {field} 提到价格/促销：「{what}」", "Names, subtitles and keywords should not include prices (2.3.7).", "名称、副标题、关键词中不要写价格（2.3.7）。"),
 "meta_platform": ("[{loc}] {field} mentions another platform: '{what}'", "[{loc}] {field} 提到其他平台：「{what}」", "Keep metadata focused on Apple platforms (2.3.10).", "元数据只围绕 Apple 平台（2.3.10）。"),
 "meta_html": ("[{loc}] description contains HTML", "[{loc}] 描述里含有 HTML", "The description is plain text; HTML is not supported.", "描述只支持纯文本，不支持 HTML。"),
 "meta_url": ("{field} '{value}' is not a full http(s) URL", "{field}「{value}」不是完整的 http(s) 链接", "Provide a full URL including the protocol.", "填写包含协议的完整链接。"),
 "meta_ai_cn": ("[{loc}] mentions '{what}' and the app may be offered in China mainland", "[{loc}] 提到「{what}」，而 App 可能在中国大陆上架", "Apps must comply with local law where offered (Guideline 5). Generative AI services in China mainland are subject to local rules; confirm before shipping. Applicability to your app needs verification.", "App 必须遵守上架地区的法律（审核指南第 5 条）。中国大陆的生成式 AI 服务受当地规定约束，上架前请确认；是否适用于你的 App 需核实。"),
 "meta_ok": ("Metadata checked for {n} locale(s)", "已检查 {n} 个语言的元数据", "", ""),
 "shot_size": ("{file}: {w}x{h} is not an accepted Mac size", "{file}：{w}×{h} 不是 Mac 截图允许的尺寸", "Use 1280x800, 1440x900, 2560x1600 or 2880x1800 (16:10).", "使用 1280×800、1440×900、2560×1600 或 2880×1800（16:10）。"),
 "shot_alpha": ("{file} has an alpha channel", "{file} 带透明通道", "Screenshots can't include alpha channels or transparencies.", "截图不能包含透明通道。"),
 "shot_count": ("{n} screenshots in {dir}; allowed 1-10 per size", "{dir} 中有 {n} 张截图；每个尺寸允许 1~10 张", "Keep between 1 and 10.", "保持 1~10 张。"),
 "shot_ok": ("{n} screenshot(s) checked", "已检查 {n} 张截图", "", ""),
 "shot_unknown": ("{file}: could not read image size", "{file}：无法读取图片尺寸", "Use PNG or JPEG.", "使用 PNG 或 JPEG。"),
 "nothing": ("Nothing recognizable at {path}", "{path} 下没有可识别的内容", "Pass a .app, .xcarchive, .ipa, project folder, Info.plist, .entitlements or PrivacyInfo.xcprivacy.", "请传入 .app、.xcarchive、.ipa、工程目录、Info.plist、.entitlements 或 PrivacyInfo.xcprivacy。"),
 "platform": ("Detected: {kind}, platform {platform}", "识别为：{kind}，平台 {platform}", "", ""),
 "info_missing": ("Info.plist not found in {file}", "{file} 里没有 Info.plist", "Is this really a built app? Point the checker at the .app inside Products/Applications, or at the .xcarchive.", "这真的是打包好的 App 吗？请指向 Products/Applications 里的 .app，或直接指向 .xcarchive。"),
 "exe_missing": ("Main executable '{name}' not found", "找不到主可执行文件「{name}」", "CFBundleExecutable must name a file in the bundle. Re-archive in Xcode.", "CFBundleExecutable 必须指向包内存在的文件。请在 Xcode 重新归档。"),
 "exe_bad": ("Main executable '{name}' is not a valid Mach-O file (damaged or truncated?)", "主可执行文件「{name}」不是有效的 Mach-O（文件损坏或不完整？）", "Re-archive and re-export; do not copy builds through tools that alter files.", "重新归档导出；不要用会改动文件的工具拷贝构建产物。"),
 "plist_type": ("{key} has the wrong type in {file} (expected {expected}, found {found})", "{file} 中 {key} 的类型不对（应为 {expected}，实际是 {found}）", "Fix the value type in the target's Info tab or the plist file. The checker ignored this value.", "在 target 的 Info 页或 plist 文件中改正类型。检查器已跳过这个值。"),
 "pm_structure": ("Privacy manifest structure is invalid: {what}", "隐私清单结构不正确：{what}", "Start from templates/PrivacyInfo.xcprivacy and keep the documented keys and types.", "从 templates/PrivacyInfo.xcprivacy 模板开始，保持文档规定的键和类型。"),
 "meta_structure": ("Metadata file must be a JSON object like templates/metadata.example.json", "元数据文件必须是 JSON 对象，格式见 templates/metadata.example.json", "Copy the example file and fill in your values.", "复制示例文件再填写你的内容。"),
 "internal_error": ("Part of the check could not run ({what}): {err}", "部分检查没能完成（{what}）：{err}", "The rest of the report is still valid. Please report this with the file type you used (no private data needed).", "报告其余部分仍然有效。欢迎反馈你使用的文件类型（不需要提供隐私数据）。"),
}

LEVELS = ["FAIL", "WARN", "INFO", "PASS", "SKIP"]


class Report:
    def __init__(self, lang):
        self.lang = lang
        self.items = []

    def add(self, level, code, ref=None, rule=None, heuristic=False, **params):
        en_t, zh_t, en_f, zh_f = M[code]
        p = dict(params)
        p.setdefault("why_zh", p.get("why", ""))
        p.setdefault("advice_zh", p.get("advice", ""))
        p.setdefault("note", "")
        p.setdefault("note_zh", "")
        if self.lang == "zh" and p.get("unit") in ("chars", "bytes"):
            p["unit"] = {"chars": "字符", "bytes": "字节"}[p["unit"]]

        def fmt(s):
            try:
                return s.format(**p)
            except (KeyError, IndexError):
                return s
        zh = self.lang == "zh"
        self.items.append({
            "level": level, "id": code, "rule": rule, "heuristic": heuristic,
            "title": fmt(zh_t if zh else en_t),
            "fix": fmt(zh_f if zh else en_f),
            "ref": REF.get(ref, ref) if ref else None,
        })

    def counts(self):
        c = {k: 0 for k in LEVELS}
        for i in self.items:
            c[i["level"]] += 1
        return c


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def load_plist(path):
    with open(path, "rb") as f:
        data = f.read()
    if not data.strip():
        return {}
    return plistlib.loads(data)


def rel(path, root):
    try:
        return os.path.relpath(path, root)
    except ValueError:
        return path


def walk_files(root, exts=None, names=None):
    for d, subdirs, files in os.walk(root):
        subdirs[:] = [s for s in subdirs if s not in EXCLUDE_DIRS and not s.endswith(EXCLUDE_SUFFIX)]
        for f in files:
            if (names and f in names) or (exts and os.path.splitext(f)[1] in exts):
                yield os.path.join(d, f)


def image_info(path):
    """(width, height, has_alpha) for PNG and JPEG, else None."""
    try:
        with open(path, "rb") as f:
            head = f.read(256 * 1024)
    except OSError:
        return None
    if head[:8] == b"\x89PNG\r\n\x1a\n" and len(head) >= 26:
        w, h = struct.unpack(">II", head[16:24])
        color_type = head[25]
        idat = head.find(b"IDAT")
        trns = head.find(b"tRNS")
        alpha = color_type in (4, 6) or (trns != -1 and (idat == -1 or trns < idat))
        return w, h, alpha
    if head[:2] == b"\xff\xd8":
        i = 2
        while i < len(head) - 9:
            if head[i] != 0xFF:
                i += 1
                continue
            marker = head[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", head[i + 5:i + 9])
                return w, h, False
            seg = struct.unpack(">H", head[i + 2:i + 4])[0]
            i += 2 + seg
    return None


PLACEHOLDERS = {"", "todo", "tbd", "lorem ipsum", "placeholder", "xxx", "test", "description", "usage description", "need access", "需要权限", "待填写", "测试"}


def is_placeholder_usage(v):
    s = (v or "").strip().lower().rstrip(".。")
    return s in PLACEHOLDERS or s.startswith(("todo", "tbd", "lorem", "xxx"))


# --------------------------------------------------------------------------
# Mach-O parsing (thin + fat), code signature, build version
# --------------------------------------------------------------------------
CPU = {0x01000007: "x86_64", 0x0100000C: "arm64", 7: "i386", 12: "arm", 0x0200000C: "arm64_32"}
PLAT = {1: "macOS", 2: "iOS", 3: "tvOS", 4: "watchOS", 6: "Mac Catalyst", 7: "iOS Simulator", 11: "visionOS"}


def _ver(v):
    return "%d.%d.%d" % (v >> 16, (v >> 8) & 0xFF, v & 0xFF)


def parse_macho(path):
    """dict(archs, build=(platform, minos, sdk), sig, data) or None if not Mach-O."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return None
    if len(data) < 32:
        return None
    magic_be = struct.unpack(">I", data[:4])[0]
    slices = []
    if magic_be in (0xCAFEBABE, 0xCAFEBABF):
        n = struct.unpack(">I", data[4:8])[0]
        if n == 0 or n > 30:  # Java class files share 0xCAFEBABE
            return None
        off = 8
        for _ in range(n):
            if magic_be == 0xCAFEBABF:
                cpu, _sub, o, _sz, _al, _r = struct.unpack(">iiQQII", data[off:off + 32])
                off += 32
            else:
                cpu, _sub, o, _sz, _al = struct.unpack(">iiIII", data[off:off + 20])
                off += 20
            slices.append(o)
    else:
        slices.append(0)
    out = {"archs": [], "build": None, "sig": None, "data": data}
    for o in slices:
        info = _parse_thin(data, o)
        if info is None:
            continue
        out["archs"].append(CPU.get(info["cpu"], hex(info["cpu"])))
        if out["build"] is None and info.get("build"):
            out["build"] = info["build"]
        if out["sig"] is None and info.get("sig") is not None:
            out["sig"] = info["sig"]
    if not out["archs"]:
        return None
    return out


def _parse_thin(data, off):
    m = data[off:off + 4]
    if m == b"\xcf\xfa\xed\xfe":
        e, hdr = "<", 32
    elif m == b"\xce\xfa\xed\xfe":
        e, hdr = "<", 28
    else:
        return None
    cpu, _sub, ftype, ncmds, _size = struct.unpack(e + "iiIII", data[off + 4:off + 24])
    res = {"cpu": cpu & 0xFFFFFFFF, "ftype": ftype, "sig": None}
    p = off + hdr
    for _ in range(ncmds):
        if p + 8 > len(data):
            break
        cmd, cmdsize = struct.unpack(e + "II", data[p:p + 8])
        if cmd == 0x32 and p + 20 <= len(data):  # LC_BUILD_VERSION
            plat, minos, sdk = struct.unpack(e + "III", data[p + 8:p + 20])
            res["build"] = (PLAT.get(plat, str(plat)), _ver(minos), _ver(sdk))
        elif cmd in (0x24, 0x25, 0x2F, 0x30) and "build" not in res:  # LC_VERSION_MIN_*
            minos, sdk = struct.unpack(e + "II", data[p + 8:p + 16])
            res["build"] = ({0x24: "macOS", 0x25: "iOS", 0x2F: "tvOS", 0x30: "watchOS"}[cmd], _ver(minos), _ver(sdk))
        elif cmd == 0x1D:  # LC_CODE_SIGNATURE
            dataoff, datasize = struct.unpack(e + "II", data[p + 8:p + 16])
            res["sig"] = parse_signature(data[off + dataoff: off + dataoff + datasize])
        if cmdsize == 0:
            break
        p += cmdsize
    return res


def _cstr(b, o):
    end = b.find(b"\0", o)
    return b[o:end if end != -1 else len(b)].decode("utf-8", "replace")


def parse_signature(blob):
    info = {"entitlements": None, "flags": 0, "identifier": None, "team": None, "cms": False, "cert_kind": None}
    if len(blob) < 12 or struct.unpack(">I", blob[:4])[0] != 0xFADE0CC0:
        return info
    count = struct.unpack(">I", blob[8:12])[0]
    for i in range(min(count, 64)):
        _t, o = struct.unpack(">II", blob[12 + i * 8: 20 + i * 8])
        if o + 8 > len(blob):
            continue
        magic, length = struct.unpack(">II", blob[o:o + 8])
        b = blob[o:o + length]
        if magic == 0xFADE0C02 and len(b) >= 24:  # CodeDirectory
            version, flags, _h, ident_off = struct.unpack(">IIII", b[8:24])
            info["flags"] = flags
            info["identifier"] = _cstr(b, ident_off) if ident_off else None
            if version >= 0x20200 and len(b) >= 52:
                team_off = struct.unpack(">I", b[48:52])[0]
                if team_off:
                    info["team"] = _cstr(b, team_off)
        elif magic == 0xFADE7171:  # embedded entitlements (XML plist)
            try:
                info["entitlements"] = plistlib.loads(b[8:])
            except Exception:
                info["entitlements"] = {}
        elif magic == 0xFADE0B01:  # CMS signature wrapper
            info["cms"] = length > 8
            info["cert_kind"] = cert_kind_from_bytes(b)
    return info


CERT_KINDS = [
    (b"Apple Mac OS Application Signing", "App Store re-signed (downloaded from the store)"),
    (b"3rd Party Mac Developer Application", "Mac App Distribution (3rd Party Mac Developer Application)"),
    (b"Apple Distribution", "Apple Distribution"),
    (b"iPhone Distribution", "iPhone Distribution"),
    (b"Developer ID Application", "Developer ID Application"),
    (b"Apple Development", "Apple Development"),
    (b"Mac Developer", "Mac Developer (development)"),
    (b"iPhone Developer", "iPhone Developer (development)"),
]


def cert_kind_from_bytes(b):
    for marker, name in CERT_KINDS:
        if marker in b:
            return name
    return None


def read_profile(path):
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return None
    s, e = data.find(b"<?xml"), data.find(b"</plist>")
    if s < 0 or e < 0:
        return None
    try:
        return plistlib.loads(data[s:e + 8])
    except Exception:
        return None


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------
def check_info_plist(r, info, platform, built):
    if not isinstance(info, dict):
        return
    required = ["CFBundleIdentifier", "CFBundleShortVersionString", "CFBundleVersion"]
    if built:
        required.append("CFBundleExecutable")
    for k in required:
        if k not in info:
            r.add("FAIL", "missing_key", ref="app_info", key=k)
    if built:
        for k, v in info.items():
            if isinstance(v, str) and re.search(r"\$\([A-Za-z0-9_:]+\)|\$\{[A-Za-z0-9_]+\}", v):
                r.add("FAIL", "unresolved_var", key=k, value=v)
    sv = str(info.get("CFBundleShortVersionString", ""))
    if sv and "$" not in sv:
        if not re.fullmatch(r"\d+(\.\d+)*", sv):
            r.add("FAIL", "short_version_bad", ref="short_version", value=sv)
        elif sv.count(".") != 2:
            r.add("INFO", "short_version_parts", ref="short_version", value=sv, n=sv.count(".") + 1)
    bv = str(info.get("CFBundleVersion", ""))
    if bv and "$" not in bv and not re.fullmatch(r"\d+(\.\d+){0,2}", bv):
        r.add("FAIL", "build_version_bad", ref="build_version", value=bv)
    if "ITSAppUsesNonExemptEncryption" not in info:
        r.add("WARN", "no_encryption_key", ref="encryption")
    if platform == "macos":
        cat = info.get("LSApplicationCategoryType")
        if not cat:
            r.add("WARN", "no_category", ref="category")
        elif not str(cat).startswith("public.app-category.") and "$" not in str(cat):
            r.add("FAIL", "bad_category", ref="category", value=cat)
        if built and "LSMinimumSystemVersion" not in info:
            r.add("WARN", "no_min_os", ref="min_macos", key="LSMinimumSystemVersion")
        if built and not (info.get("CFBundleIconName") or info.get("CFBundleIconFile")):
            r.add("FAIL", "no_icon", ref="2.1")
        if info.get("SUFeedURL") or info.get("SUPublicEDKey"):
            r.add("FAIL", "sparkle", ref="2.4.5", rule="2.4.5(vii)", where="Info.plist SUFeedURL/SUPublicEDKey")
    elif built and "MinimumOSVersion" not in info:
        r.add("WARN", "no_min_os", ref="app_info", key="MinimumOSVersion")
    check_usage_strings(r, info, platform)


def check_usage_strings(r, info, platform):
    for k, v in info.items():
        if not (k.startswith("NS") and k.endswith("UsageDescription")):
            continue
        v = v if isinstance(v, str) else ""
        if "$(" in v:
            continue
        if is_placeholder_usage(v):
            r.add("FAIL", "usage_empty", ref="protected", rule="5.1.1", key=k, value=v)
        elif len(v.strip()) < 12 and not re.search(r"[\u4e00-\u9fff]{6,}", v):
            r.add("WARN", "usage_short", ref="protected", rule="5.1.1", key=k, value=v)
        plats = USAGE_KEYS.get(k)
        if plats and platform not in plats.split(","):
            r.add("INFO", "usage_wrong_platform", ref="protected", key=k, platform=platform)


NETWORK_SERVER_WHY = ("Keep it only if the app really accepts incoming connections (local server, peer-to-peer transfer) and say which feature uses it in Review Notes; unexplained server entitlements are often questioned.",
                      "只有 App 确实要接受入站连接（本地服务、点对点传输）时才保留，并在审核备注写明是哪个功能在用；说不清用途的 server 权限经常被追问。")
STRONG_CS = ("com.apple.security.cs.disable-library-validation", "com.apple.security.cs.allow-dyld-environment-variables", "com.apple.security.cs.disable-executable-page-protection")


def check_entitlements(r, ents, info, platform, name, main=True, release=True):
    if ents is None:
        return
    if platform == "macos":
        sandbox = ents.get("com.apple.security.app-sandbox") is True
        if main:
            if sandbox:
                r.add("PASS", "sandbox_ok", ref="sandbox")
            else:
                r.add("FAIL", "sandbox_off", ref="sandbox", rule="2.4.5(i)")
        elif not sandbox:
            r.add("FAIL", "nested_sandbox", ref="helper", rule="2.4.5(i)", name=name)
        if main and info is not None:
            for ent, keys in ENT_USAGE.items():
                if ents.get(ent) is True and not any(info.get(k) for k in keys):
                    r.add("FAIL", "usage_missing_ent", ref="protected", ent=ent, keys=" / ".join(keys))
        for ent, val in ents.items():
            if ent.startswith("com.apple.security.temporary-exception."):
                r.add("WARN", "temp_exception", ref="sandbox_files", rule="2.4.5(i)", ent=ent)
            elif ent == "com.apple.security.files.all" and val:
                r.add("WARN", "files_all", ref="sandbox_files", rule="2.4.5(i)")
            elif ent == "com.apple.security.network.server" and val is True and main:
                r.add("WARN", "risky_ent", ref="sandbox", ent=ent, why=NETWORK_SERVER_WHY[0], why_zh=NETWORK_SERVER_WHY[1])
            elif ent.startswith("com.apple.security.cs.") and val is True:
                r.add("WARN" if ent in STRONG_CS else "INFO", "cs_ent", ref="hardened", ent=ent)
            elif ent == "com.apple.security.application-groups" and isinstance(val, list):
                for g in val:
                    g = str(g)
                    if not (g.startswith("group.") or re.match(r"^[A-Z0-9]{10}\.", g) or "$(" in g):
                        r.add("WARN", "app_group_format", ref="app_groups", value=g)
    if ents.get("com.apple.security.get-task-allow") is True or ents.get("get-task-allow") is True:
        r.add("FAIL" if release else "INFO", "get_task_allow", ref="helper", name=name)


def check_privacy_manifest(r, path, root):
    try:
        pm = load_plist(path)
    except Exception:
        r.add("FAIL", "parse_error", ref="privacy_manifest", file=rel(path, root))
        return set()
    if not isinstance(pm, dict):
        r.add("FAIL", "pm_structure", ref="privacy_manifest", what="root is not a dictionary")
        return set()
    entries = pm.get("NSPrivacyAccessedAPITypes", []) or []
    if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
        r.add("FAIL", "pm_structure", ref="privacy_manifest", what="NSPrivacyAccessedAPITypes must be an array of dictionaries")
        return set()
    r.add("PASS", "pm_ok", ref="privacy_manifest", file=rel(path, root))
    declared = set()
    if pm.get("NSPrivacyTracking") is True and not pm.get("NSPrivacyTrackingDomains"):
        r.add("WARN", "pm_tracking_domains", ref="privacy_manifest")
    for entry in pm.get("NSPrivacyAccessedAPITypes", []) or []:
        cat = entry.get("NSPrivacyAccessedAPIType")
        reasons = entry.get("NSPrivacyAccessedAPITypeReasons") or []
        if not isinstance(reasons, list):
            reasons = [reasons]
        if not isinstance(cat, str) or cat not in RR_REASONS:
            r.add("FAIL", "pm_bad_cat", ref="rr_api", cat=cat, file=rel(path, root))
            continue
        declared.add(cat)
        if not reasons:
            r.add("FAIL", "pm_no_reasons", ref="rr_api", cat=cat, file=rel(path, root))
        for reason in reasons:
            if reason not in RR_REASONS[cat]:
                r.add("FAIL", "pm_bad_reason", ref="rr_api", reason=reason, cat=cat, valid=", ".join(sorted(RR_REASONS[cat])))
            elif reason in SDK_ONLY_REASONS:
                r.add("WARN", "pm_sdk_reason", ref="rr_api", reason=reason, file=rel(path, root))
    return declared


def pm_missing(r, platform, used):
    if platform == "ios":
        if used:
            lvl = "FAIL"
            adv = "Since 2024-05-01 App Store Connect does not accept apps that use required-reason APIs without declaring them in a privacy manifest. Add PrivacyInfo.xcprivacy to the app target."
            adv_zh = "自 2024-05-01 起，使用 Required Reason API 却未在隐私清单声明的 App 不会被 App Store Connect 接收。请给 App target 添加 PrivacyInfo.xcprivacy。"
        else:
            lvl = "WARN"
            adv = "Add PrivacyInfo.xcprivacy (File > New > File > App Privacy) and declare data collection and any required-reason API use."
            adv_zh = "添加 PrivacyInfo.xcprivacy（File > New > File > App Privacy），声明数据收集和 Required Reason API 用途。"
    else:
        lvl = "WARN" if used else "INFO"
        adv = "Apple's required-reason article currently names iOS, iPadOS, tvOS, visionOS and watchOS. For macOS a manifest is still recommended (it also documents data collection for your privacy label). Whether App Store Connect enforces it for macOS needs verification."
        adv_zh = "Apple 的 Required Reason 文档目前列出的是 iOS、iPadOS、tvOS、visionOS、watchOS。macOS 应用仍建议添加（也方便填写隐私标签）。App Store Connect 是否对 macOS 强制需核实。"
    r.add(lvl, "pm_missing", ref="privacy_manifest", advice=adv, advice_zh=adv_zh)


def check_rr_usage(r, used, declared):
    for cat, where in used.items():
        if cat not in declared:
            r.add("WARN", "pm_undeclared", ref="rr_api", heuristic=True, cat=cat.replace("NSPrivacyAccessedAPICategory", ""), where=where)


SRC_RULES = [
    # (level, id, regex, ref, rule, platform or None)
    ("FAIL", "sparkle", r"\bimport\s+Sparkle\b|\bSPUStandardUpdaterController\b|\bSUUpdater\b|<Sparkle/", "2.4.5", "2.4.5(vii)", "macos"),
    ("FAIL", "root", r"\bAuthorizationExecuteWithPrivileges\b|\bSMJobBless\b|\bsetuid\s*\(|/usr/bin/sudo\b", "2.4.5", "2.4.5(v)", "macos"),
    ("INFO", "login_item", r"\bSMLoginItemSetEnabled\b|\bSMAppService\b|LSSharedFileListInsertItemURL", "smappservice", "2.4.5(iii)", "macos"),
    ("INFO", "accessibility", r"\bAXIsProcessTrusted(WithOptions)?\b|\bCGEvent\.?[tT]apCreate\b|\baddGlobalMonitorForEvents\b|\bCGWindowListCreateImage\b|\bSCStream\b|\bSCScreenshotManager\b|\bCGRequestScreenCaptureAccess\b", "2.5", "2.5.14", "macos"),
    ("WARN", "private_api", r"PrivateFrameworks/|\bdlsym\s*\(\s*RTLD_DEFAULT", "2.5", "2.5.1", None),
    ("WARN", "abs_path", r"\"/Users/[A-Za-z0-9._-]+/|\"~/Library/", "2.5", "2.5.2", "macos"),
    ("WARN", "hidden", r"\b(isReviewMode|isInReview|reviewMode|isAppReview|inReviewPeriod|hideForReview)\b|审核模式|审核期间", "2.5", "2.5.19", None),
    ("WARN", "license_key", r"(?i)\b(license key|serial number|activation code|enter your licen[cs]e)\b|激活码|序列号|注册码", "2.4.5", "2.4.5(vi)", "macos"),
    ("WARN", "third_pay", r"\b(WXApi|WechatOpenSDK|AlipaySDK|STPPaymentHandler|PayPalCheckout)\b", "3.1.1", "3.1.1", None),
]
TEXT_RULES = [
    ("WARN", "placeholder", r"(?i)lorem ipsum", "2.1", "2.1"),
    ("INFO", "other_platform", r"\b(Android|Google Play|Windows Phone)\b", "2.3", "2.3.10"),
]


def scan_sources(r, root, platform, info_keys):
    rr_used, hits, api_hits = {}, set(), {}
    signup = delete = siwa = False
    social = None
    for path in walk_files(root, exts=SOURCE_EXT | {".strings", ".xcstrings"}):
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue
        rp = rel(path, root)
        if os.path.splitext(path)[1] in SOURCE_EXT:
            for cat, pat in RR_SOURCE_PATTERNS.items():
                if cat not in rr_used and re.search(pat, text):
                    rr_used[cat] = rp
            for pat, plats, keys, label in API_USAGE:
                if platform in plats.split(",") and label not in api_hits and re.search(pat, text):
                    api_hits[label] = (keys, rp)
            for lvl, code, pat, ref, rule, plat in SRC_RULES:
                if plat and plat != platform:
                    continue
                m = re.search(pat, text)
                if m and code not in hits:
                    hits.add(code)
                    r.add(lvl, code, ref=ref, rule=rule, heuristic=True, what=m.group(0).strip('"'), file=rp, where=rp)
            if re.search(r"(?i)\b(signUp|createAccount|createUser|register(User|Account))\b", text):
                signup = True
            if re.search(r"(?i)delete.?account|deleteUser|remove.?account|注销账号|注销帐号|删除账号", text):
                delete = True
            if re.search(r"ASAuthorizationAppleIDProvider|SignInWithAppleButton", text):
                siwa = True
            m = re.search(r"\b(GIDSignIn|FBSDKLoginKit|WXApi\.send|TencentOAuth)\b", text)
            if m:
                social = m.group(0)
        for lvl, code, pat, ref, rule in TEXT_RULES:
            m = re.search(pat, text)
            if m and code not in hits:
                hits.add(code)
                r.add(lvl, code, ref=ref, rule=rule, heuristic=True, what=m.group(0), file=rp)
    for label, (keys, rp) in api_hits.items():
        if not any(k in info_keys for k in keys):
            r.add("FAIL" if platform == "ios" else "WARN", "usage_missing_api", ref="protected", heuristic=True, label=label, file=rp, keys=" / ".join(keys))
    if signup and not delete:
        r.add("WARN", "no_delete_account", ref="5.1.1", rule="5.1.1(v)", heuristic=True)
    if social and not siwa:
        r.add("WARN", "social_login", ref="4.8", rule="4.8", heuristic=True, what=social)
    return rr_used


def check_appiconset(r, root):
    for path in walk_files(root, names={"Contents.json"}):
        if os.path.basename(os.path.dirname(path)) != "AppIcon.appiconset":
            continue
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            r.add("FAIL", "parse_error", file=rel(path, root))
            continue
        d = os.path.dirname(path)
        has1024 = False
        for img in data.get("images", []):
            fn = img.get("filename")
            if not fn:
                continue
            info = image_info(os.path.join(d, fn))
            if info and info[0] >= 1024 and info[1] >= 1024:
                has1024 = True
                ios_icon = img.get("idiom") == "ios-marketing" or (img.get("idiom") == "universal" and img.get("platform") == "ios")
                if ios_icon and info[2]:
                    r.add("FAIL", "icon_alpha", ref="2.1", file=rel(os.path.join(d, fn), root))
        if has1024:
            r.add("PASS", "icon_ok", ref="2.1")
        else:
            r.add("FAIL", "icon_missing_1024", ref="2.1", file=rel(path, root))


def parse_pbxproj(path):
    settings = {}
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return settings
    for m in re.finditer(r"^\s*\"?([A-Za-z0-9_\[\]=*\-]+)\"?\s*=\s*(\"(?:[^\"\\]|\\.)*\"|[^;\n{]+);", text, re.M):
        settings.setdefault(m.group(1), set()).add(m.group(2).strip().strip('"'))
    return settings


def run_project(r, root, platform_opt, use_source):
    projs = []
    for d, subdirs, fs in os.walk(root):
        subdirs[:] = [s for s in subdirs if s not in EXCLUDE_DIRS]
        if "project.pbxproj" in fs:
            projs.append(os.path.join(d, "project.pbxproj"))
    settings = {}
    for p in projs:
        for k, v in parse_pbxproj(p).items():
            settings.setdefault(k, set()).update(v)
    sdk = " ".join(settings.get("SDKROOT", set()) | settings.get("SUPPORTED_PLATFORMS", set()))
    if platform_opt != "auto":
        platform = platform_opt
    elif "macosx" in sdk and "iphoneos" not in sdk:
        platform = "macos"
    elif "iphoneos" in sdk:
        platform = "ios"
    else:
        platform = "macos" if "MACOSX_DEPLOYMENT_TARGET" in settings else "ios"
    r.add("INFO", "platform", kind="Xcode project" if projs else "folder", platform=platform)
    if not projs and not any(os.path.basename(f).endswith("Info.plist") for f in walk_files(root, exts={".plist"})) \
            and not os.path.isfile(os.path.join(root, "Package.swift")):
        r.add("FAIL", "nothing", path=root)
        return platform

    def first(key):
        vals = settings.get(key)
        return sorted(vals)[0] if vals else None

    # Effective Info.plist = Info.plist files + INFOPLIST_KEY_* build settings
    info = {}
    for p in walk_files(root, exts={".plist"}):
        if os.path.basename(p).endswith("Info.plist") and "Tests" not in p:
            try:
                d = load_plist(p)
                if isinstance(d, dict):
                    info.update(d)
            except Exception:
                r.add("FAIL", "parse_error", file=rel(p, root))
    for k in list(settings):
        if k.startswith("INFOPLIST_KEY_"):
            info.setdefault(k[len("INFOPLIST_KEY_"):], first(k))
    for key, setting in [("CFBundleShortVersionString", "MARKETING_VERSION"), ("CFBundleVersion", "CURRENT_PROJECT_VERSION"), ("CFBundleIdentifier", "PRODUCT_BUNDLE_IDENTIFIER")]:
        v = info.get(key)
        if isinstance(v, str):
            m = re.fullmatch(r"\$\((\w+)\)|\$\{(\w+)\}", v)
            if m and first(m.group(1) or m.group(2)):
                info[key] = first(m.group(1) or m.group(2))
        elif first(setting):
            info[key] = first(setting)
    check_info_plist(r, info, platform, built=False)

    ents = {}
    for p in walk_files(root, exts={".entitlements"}):
        try:
            d = load_plist(p)
            if isinstance(d, dict):
                ents.update(d)
        except Exception:
            r.add("FAIL", "parse_error", file=rel(p, root))
    if "YES" in settings.get("ENABLE_APP_SANDBOX", set()):
        ents.setdefault("com.apple.security.app-sandbox", True)
    if platform == "macos" or ents:
        check_entitlements(r, ents, info, platform, "app", main=True, release=False)

    pms = list(walk_files(root, names={"PrivacyInfo.xcprivacy"}))
    declared = set()
    for p in pms:
        declared |= check_privacy_manifest(r, p, root)
    used = scan_sources(r, root, platform, set(info)) if use_source else {}
    if not pms:
        pm_missing(r, platform, bool(used))
    if used:
        check_rr_usage(r, used, declared)
    check_appiconset(r, root)
    return platform


def bundle_parts(app):
    """(platform, info_path, exe_dir, resources_dir, contents_dir)"""
    if os.path.isdir(os.path.join(app, "Contents")):
        c = os.path.join(app, "Contents")
        return "macos", os.path.join(c, "Info.plist"), os.path.join(c, "MacOS"), os.path.join(c, "Resources"), c
    return "ios", os.path.join(app, "Info.plist"), app, app, app


def nested_code(contents, platform, main_exe):
    """Yield (name, executable path) for helpers, login items, XPC services, extensions."""
    roots = ["Library/LoginItems", "Library/LaunchServices", "XPCServices", "PlugIns", "Helpers", "Library/SystemExtensions"] if platform == "macos" else ["PlugIns", "Extensions", "AppClips"]
    for sub in roots:
        d = os.path.join(contents, sub)
        if not os.path.isdir(d):
            continue
        for entry in sorted(os.listdir(d)):
            p = os.path.join(d, entry)
            if os.path.isdir(p):
                _pl, ip, exe_dir, _res, _c = bundle_parts(p)
                try:
                    exe = os.path.join(exe_dir, load_plist(ip).get("CFBundleExecutable", ""))
                except Exception:
                    continue
                if os.path.isfile(exe):
                    yield sub + "/" + entry, exe
            elif os.path.isfile(p):
                yield sub + "/" + entry, p
    if platform == "macos":
        md = os.path.join(contents, "MacOS")
        if os.path.isdir(md):
            for e in sorted(os.listdir(md)):
                if e != main_exe:
                    yield "MacOS/" + e, os.path.join(md, e)


STR_KEYS = ("CFBundleIdentifier", "CFBundleShortVersionString", "CFBundleVersion", "CFBundleExecutable", "CFBundleName",
            "CFBundleDisplayName", "CFBundleIconFile", "CFBundleIconName", "LSApplicationCategoryType", "LSMinimumSystemVersion",
            "MinimumOSVersion", "SUFeedURL", "NSHumanReadableCopyright")


def sanitize_info(r, info, fname):
    """Drop values with the wrong type (reported) so later checks never crash."""
    out = dict(info)
    for k, v in info.items():
        want = None
        if k in STR_KEYS or (k.startswith("NS") and k.endswith("UsageDescription")):
            want, ok = "string", isinstance(v, str)
        elif k == "ITSAppUsesNonExemptEncryption":
            want, ok = "boolean", isinstance(v, bool)
        else:
            continue
        if not ok:
            r.add("FAIL", "plist_type", key=k, file=fname, expected=want, found=type(v).__name__)
            del out[k]
    return out


def run_app(r, app, platform_opt):
    platform, info_path, exe_dir, res_dir, contents = bundle_parts(app)
    if platform_opt != "auto":
        platform = platform_opt
    r.add("INFO", "platform", kind=".app bundle", platform=platform)
    if not os.path.isfile(info_path):
        r.add("FAIL", "info_missing", file=os.path.basename(app))
        return platform
    try:
        info = load_plist(info_path)
        if not isinstance(info, dict):
            raise ValueError("not a dictionary")
    except Exception:
        r.add("FAIL", "parse_error", file=rel(info_path, app))
        return platform
    info = sanitize_info(r, info, rel(info_path, app))
    check_info_plist(r, info, platform, built=True)
    exe_name = info.get("CFBundleExecutable", "")
    exe = os.path.join(exe_dir, exe_name)
    mo = parse_macho(exe) if exe_name and os.path.isfile(exe) else None
    if exe_name and not os.path.isfile(exe):
        r.add("FAIL", "exe_missing", name=exe_name)
    elif exe_name and not mo:
        r.add("FAIL", "exe_bad", name=exe_name)
    if mo:
        archs = sorted(set(mo["archs"]))
        if platform == "macos":
            if "arm64" not in archs:
                lvl, adv, adv_zh = "WARN", "No arm64 slice: runs under Rosetta on Apple silicon. Build Universal (arm64 + x86_64).", "缺少 arm64：在 Apple 芯片上要走 Rosetta。建议构建通用二进制（arm64 + x86_64）。"
            elif "x86_64" not in archs:
                lvl, adv, adv_zh = "INFO", "arm64 only: Intel Macs cannot run it. Fine if intended; otherwise build Universal.", "只有 arm64：Intel Mac 无法运行。有意为之可以；否则请构建通用二进制。"
            else:
                lvl, adv, adv_zh = "PASS", "Universal binary.", "通用二进制。"
        elif "arm64" in archs:
            lvl, adv, adv_zh = "PASS", "arm64 present.", "包含 arm64。"
        else:
            lvl, adv, adv_zh = "FAIL", "iOS App Store builds must contain arm64.", "iOS 商店包必须包含 arm64。"
        r.add(lvl, "arch", name=exe_name, archs=", ".join(archs), advice=adv, advice_zh=adv_zh)
        if mo["build"]:
            plat, minos, sdk = mo["build"]
            if plat in ("iOS", "tvOS", "watchOS", "visionOS") and int(sdk.split(".")[0]) < 26:
                r.add("FAIL", "sdk_old", ref="sdk_min", sdk=sdk, plat=plat)
            else:
                r.add("INFO", "sdk_info", ref="requirements", plat=plat, sdk=sdk, minos=minos)
        sig = mo["sig"]
        if not sig or not (sig["flags"] or sig["identifier"]):
            r.add("FAIL", "unsigned", ref="2.1", name=exe_name)
        else:
            if sig["flags"] & 0x2:
                r.add("FAIL", "adhoc", ref="2.1", name=exe_name)
            kind = sig.get("cert_kind")
            if kind:
                if platform == "macos" and kind.startswith("Developer ID"):
                    lvl, adv, adv_zh = "FAIL", "Developer ID is for distribution outside the Mac App Store (with notarization). Export via App Store Connect / Mac App Distribution instead.", "Developer ID 用于商店外分发（配合公证）。上架请通过 App Store Connect / Mac App Distribution 导出。"
                elif "development" in kind.lower():
                    lvl, adv, adv_zh = "WARN", "Development signature: export via Distribute App > App Store Connect for submission.", "开发签名：提交前通过 Distribute App > App Store Connect 导出。"
                else:
                    lvl, adv, adv_zh = "PASS", "Looks like a distribution identity.", "看起来是分发证书。"
                r.add(lvl, "cert_kind", kind=kind, advice=adv, advice_zh=adv_zh)
            if platform == "macos":
                r.add("INFO", "hardened_info", ref="hardened", state="on" if sig["flags"] & 0x10000 else "off")
            check_entitlements(r, sig.get("entitlements") or {}, info, platform, exe_name, main=True, release=True)
    for name, path in nested_code(contents, platform, exe_name):
        nm = parse_macho(path)
        if not nm:
            continue
        nsig = nm.get("sig")
        if not nsig or not (nsig["flags"] or nsig["identifier"]):
            r.add("FAIL", "unsigned", ref="2.1", name=name)
        elif nsig["flags"] & 0x2:
            r.add("FAIL", "adhoc", ref="2.1", name=name)
        ne = (nsig or {}).get("entitlements") or {}
        if platform == "macos" or ne:
            check_entitlements(r, ne, None, platform, name, main=False, release=True)
    prof_path = os.path.join(contents, "embedded.provisionprofile" if platform == "macos" else "embedded.mobileprovision")
    if os.path.isfile(prof_path):
        prof = read_profile(prof_path)
        if prof:
            pe = prof.get("Entitlements") or {}
            if prof.get("ProvisionsAllDevices"):
                kind, lvl = "Developer ID / Enterprise", "FAIL"
            elif prof.get("ProvisionedDevices"):
                kind, lvl = "Development or Ad Hoc (%d devices)" % len(prof["ProvisionedDevices"]), "WARN"
            else:
                kind, lvl = "App Store", "PASS"
            if pe.get("get-task-allow") or pe.get("com.apple.security.get-task-allow"):
                lvl = "FAIL"
            extra = ""
            exp = prof.get("ExpirationDate")
            if isinstance(exp, datetime):
                e2 = exp if exp.tzinfo else exp.replace(tzinfo=timezone.utc)
                extra = ", expires %s" % e2.date().isoformat()
                if e2 < datetime.now(timezone.utc):
                    lvl, extra = "FAIL", extra + " (EXPIRED)"
            ok = lvl == "PASS"
            r.add(lvl, "profile", kind=kind, extra=extra, advice="OK" if ok else "Distribution builds must use an App Store provisioning profile.", advice_zh="正常" if ok else "商店包必须使用 App Store 类型的描述文件。")
    else:
        r.add("WARN", "profile_missing", ref="2.1")
    pm_main = os.path.join(res_dir, "PrivacyInfo.xcprivacy")
    declared = check_privacy_manifest(r, pm_main, app) if os.path.isfile(pm_main) else set()
    used = {}
    if mo:
        blob = mo["data"]
        for cat, markers in RR_BINARY_MARKERS.items():
            for mk in markers:
                if mk in blob:
                    used[cat] = "%s: %s" % (exe_name, mk.decode())
                    break
        if platform == "macos":
            for mk, code, rule in [(b"SPUStandardUpdaterController", "sparkle", "2.4.5(vii)"), (b"SUUpdater", "sparkle", "2.4.5(vii)"),
                                   (b"AuthorizationExecuteWithPrivileges", "root", "2.4.5(v)"), (b"SMJobBless", "root", "2.4.5(v)")]:
                if mk in blob:
                    r.add("FAIL", code, ref="2.4.5", rule=rule, heuristic=True, what=mk.decode(), file=exe_name, where=exe_name)
    fw_dir = os.path.join(contents, "Frameworks")
    if os.path.isdir(fw_dir):
        for fw in sorted(os.listdir(fw_dir)):
            if not fw.endswith(".framework"):
                continue
            fp = os.path.join(fw_dir, fw)
            if platform == "macos" and fw.startswith("Sparkle"):
                r.add("FAIL", "sparkle", ref="2.4.5", rule="2.4.5(vii)", where="Frameworks/" + fw)
            cands = [os.path.join(fp, "PrivacyInfo.xcprivacy"), os.path.join(fp, "Resources", "PrivacyInfo.xcprivacy"), os.path.join(fp, "Versions", "A", "Resources", "PrivacyInfo.xcprivacy")]
            found = [c for c in cands if os.path.isfile(c)]
            if found:
                check_privacy_manifest(r, found[0], app)
            else:
                r.add("INFO", "pm_framework", ref="rr_api", name=fw)
    if not os.path.isfile(pm_main):
        pm_missing(r, platform, bool(used))
    if used:
        check_rr_usage(r, used, declared)
    if platform == "macos":
        icon_file = info.get("CFBundleIconFile")
        if icon_file:
            ip = os.path.join(res_dir, icon_file if icon_file.endswith(".icns") else icon_file + ".icns")
            if os.path.isfile(ip):
                with open(ip, "rb") as f:
                    d = f.read()
                if d[:4] == b"icns" and b"ic10" not in d:
                    r.add("WARN", "icns_no_1024", ref="2.1", file=rel(ip, app))
        if hasattr(os, "listxattr") and sys.platform == "darwin":
            q = []
            for d, _s, fs in os.walk(app):
                for p in [d] + [os.path.join(d, f) for f in fs]:
                    try:
                        if "com.apple.quarantine" in os.listxattr(p, follow_symlinks=False):
                            q.append(p)
                    except OSError:
                        pass
            if q:
                r.add("FAIL", "quarantine", ref="requirements", n=len(q), file=rel(q[0], app))
        else:
            r.add("SKIP", "quarantine_skip", ref="requirements")
    if shutil.which("codesign") and sys.platform == "darwin":
        p = subprocess.run(["codesign", "--verify", "--deep", "--strict", "--verbose=2", app], capture_output=True, text=True)
        out = (p.stderr or p.stdout).strip()
        if p.returncode == 0:
            r.add("PASS", "codesign_ok")
        else:
            r.add("FAIL", "codesign_fail", err=out.splitlines()[-1] if out else "error")
    else:
        r.add("SKIP", "codesign_skip")
    return platform


def run_single_file(r, path, platform_opt):
    name = os.path.basename(path)
    platform = platform_opt if platform_opt != "auto" else "macos"
    try:
        data = load_plist(path)
    except Exception:
        r.add("FAIL", "parse_error", file=name)
        return platform
    if name.endswith(".xcprivacy"):
        check_privacy_manifest(r, path, os.path.dirname(path))
    elif name.endswith(".entitlements"):
        r.add("INFO", "platform", kind="entitlements file", platform=platform)
        check_entitlements(r, data, None, platform, name, main=True, release=False)
    else:
        ios_keys = ("UIRequiredDeviceCapabilities", "UILaunchScreen", "UILaunchStoryboardName", "MinimumOSVersion", "UIApplicationSceneManifest", "LSRequiresIPhoneOS")
        if platform_opt == "auto" and any(k in data for k in ios_keys):
            platform = "ios"
        r.add("INFO", "platform", kind="Info.plist", platform=platform)
        check_info_plist(r, data, platform, built=False)
    return platform


# --------------------------------------------------------------------------
# Metadata and screenshots
# --------------------------------------------------------------------------
PRICE_RE = r"(?i)\b(free|sale|discount|\d+% off|cheap)\b|\$\d|免费|限免|打折|特价|促销|[¥￥]\s?\d"
PLATFORM_RE = r"(?i)\b(android|google play|windows|huawei|xiaomi)\b|安卓|鸿蒙|华为应用市场|小米应用商店"
AI_CN_RE = r"(?i)\b(ChatGPT|OpenAI|GPT-?4o?|Claude|Anthropic|Gemini|Midjourney|DALL[·-]?E)\b"


def lint_metadata(r, path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            meta = json.load(f)
    except Exception:
        r.add("FAIL", "parse_error", file=path)
        return
    if not isinstance(meta, dict):
        r.add("FAIL", "meta_structure")
        return
    locales = meta.get("locales") or {}
    if not isinstance(locales, dict):
        r.add("FAIL", "meta_structure")
        locales = {}
    locales = {k: v for k, v in locales.items() if isinstance(v, dict)}
    bad = [k for k, v in list(meta.items()) + [kv for d in locales.values() for kv in d.items()] if not isinstance(v, (str, bool, dict))]
    if bad:
        r.add("FAIL", "meta_structure")
    meta = {k: v for k, v in meta.items() if isinstance(v, (str, bool, dict))}
    locales = {loc: {k: v for k, v in d.items() if isinstance(v, str)} for loc, d in locales.items()}
    for field in ("privacyPolicyUrl", "supportUrl", "marketingUrl"):
        v = meta.get(field) or next((d.get(field) for d in locales.values() if d.get(field)), None)
        if field != "marketingUrl" and not v:
            r.add("FAIL", "meta_missing", ref="app_info" if field == "privacyPolicyUrl" else "pvi", loc="*", field=field)
        elif v and not re.match(r"^https?://\S+\.\S+", v):
            r.add("FAIL", "meta_url", ref="pvi", field=field, value=v)
    if not meta.get("copyright"):
        r.add("WARN", "meta_missing", ref="pvi", loc="*", field="copyright")
    china = meta.get("chinaMainland", "zh-Hans" in locales)
    first_version = meta.get("firstVersion", False)
    for loc, d in locales.items():
        name = d.get("name", "") or ""
        for field, lim, ref in [("name", 30, "app_info"), ("subtitle", 30, "app_info"), ("promotionalText", 170, "pvi"), ("description", 4000, "pvi"), ("whatsNew", 4000, "pvi")]:
            v = d.get(field)
            if v and len(v) > lim:
                r.add("FAIL", "meta_len", ref=ref, loc=loc, field=field, n=len(v), unit="chars", limit=lim)
        if not name:
            r.add("FAIL", "meta_missing", ref="app_info", loc=loc, field="name")
        elif len(name) < 2:
            r.add("FAIL", "meta_len", ref="app_info", loc=loc, field="name", n=len(name), unit="chars", limit="2-30")
        if not d.get("description"):
            r.add("FAIL", "meta_missing", ref="pvi", loc=loc, field="description")
        if not first_version and not d.get("whatsNew"):
            r.add("WARN", "meta_missing", ref="pvi", loc=loc, field="whatsNew")
        kw = d.get("keywords")
        if not kw:
            r.add("FAIL", "meta_missing", ref="pvi", loc=loc, field="keywords")
        else:
            b = len(kw.encode("utf-8"))
            if b > 100:
                r.add("FAIL", "meta_len", ref="pvi", loc=loc, field="keywords", n=b, unit="bytes", limit=100,
                      note=" Keywords are limited to 100 bytes: one Chinese character takes 3 bytes in UTF-8, so about 33 Chinese characters including commas.",
                      note_zh="关键词上限是 100 字节：UTF-8 下一个汉字占 3 字节，加上逗号大约只能写 33 个汉字。")
            for k in [k.strip() for k in re.split(r"[,，]", kw) if k.strip()]:
                if len(k) <= 2 and not re.search(r"[\u4e00-\u9fff]", k):
                    r.add("WARN", "meta_kw_short", ref="pvi", loc=loc, kw=k)
                if name and k.lower() == name.lower():
                    r.add("INFO", "meta_kw_dup", ref="pvi", loc=loc, kw=k)
        if re.search(r"<(p|br|b|i|a|ul|li|div|span)\b", d.get("description", "") or "", re.I):
            r.add("WARN", "meta_html", ref="pvi", loc=loc)
        for field in ("name", "subtitle", "keywords"):
            m = re.search(PRICE_RE, d.get(field, "") or "")
            if m:
                r.add("WARN", "meta_price", ref="2.3", rule="2.3.7", loc=loc, field=field, what=m.group(0))
        for field in ("name", "subtitle", "keywords", "description", "promotionalText", "whatsNew"):
            m = re.search(PLATFORM_RE, d.get(field, "") or "")
            if m:
                r.add("WARN", "meta_platform", ref="2.3", rule="2.3.10", loc=loc, field=field, what=m.group(0))
        if china:
            blob = " ".join(str(d.get(f, "")) for f in ("name", "subtitle", "keywords", "description", "promotionalText", "whatsNew"))
            m = re.search(AI_CN_RE, blob)
            if m:
                r.add("WARN", "meta_ai_cn", ref="guidelines", rule="5", loc=loc, what=m.group(0))
    r.add("INFO", "meta_ok", n=len(locales))


def lint_screenshots(r, root, platform):
    imgs = []
    for d, _s, fs in os.walk(root):
        group = [os.path.join(d, f) for f in sorted(fs) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
        if len(group) > 10:
            r.add("FAIL", "shot_count", ref="screenshots", n=len(group), dir=rel(d, root))
        imgs += group
    for p in imgs:
        info = image_info(p)
        rp = rel(p, root)
        if not info:
            r.add("WARN", "shot_unknown", ref="screenshots", file=rp)
            continue
        w, h, alpha = info
        if alpha:
            r.add("FAIL", "shot_alpha", ref="screenshots", file=rp)
        if platform == "macos" and (w, h) not in MAC_SCREENSHOT_SIZES:
            r.add("FAIL", "shot_size", ref="screenshots", file=rp, w=w, h=h)
    if imgs:
        r.add("INFO", "shot_ok", n=len(imgs))
    else:
        r.add("FAIL", "shot_count", ref="screenshots", n=0, dir=root)


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------
ICON = {"FAIL": "✗", "WARN": "!", "INFO": "i", "PASS": "✓", "SKIP": "-"}
COLOR = {"FAIL": "31", "WARN": "33", "INFO": "36", "PASS": "32", "SKIP": "90"}


def render(r, fmt, target, platform, top=None):
    order = {k: i for i, k in enumerate(LEVELS)}
    items = sorted(r.items, key=lambda i: order[i["level"]])
    c = r.counts()
    zh = r.lang == "zh"
    summary = "FAIL %d · WARN %d · INFO %d · PASS %d · SKIP %d" % (c["FAIL"], c["WARN"], c["INFO"], c["PASS"], c["SKIP"])
    if fmt == "json":
        return json.dumps({"tool": "preflight.py", "version": VERSION, "target": target, "platform": platform, "summary": c, "findings": items}, ensure_ascii=False, indent=2)
    hidden = 0
    if top is not None and top >= 0 and len(items) > top:
        hidden = len(items) - top
        items = items[:top]
    more = ("… 另有 %d 条未显示（去掉 --top 可看全部）" if zh else "… %d more findings not shown (drop --top to see all)") % hidden
    if fmt == "md":
        lines = ["# " + ("App Store 上架预检报告" if zh else "App Store preflight report"), "",
                 ("- 检查对象：" if zh else "- Target: ") + BT + target + BT, ("- 平台：" if zh else "- Platform: ") + platform, "- " + summary, "",
                 ("| | 级别 | 问题 | 怎么改 | 依据 |" if zh else "| | Level | Finding | Fix | Source |"), "|---|---|---|---|---|"]
        for i in items:
            src = "[%s](%s)" % (i["rule"] or "Apple", i["ref"]) if i["ref"] else (i["rule"] or "")
            t = i["title"] + ((" *(启发式)*" if zh else " *(heuristic)*") if i["heuristic"] else "")
            lines.append("| %s | %s | %s | %s | %s |" % (ICON[i["level"]], i["level"], t.replace("|", "\\|"), i["fix"].replace("|", "\\|"), src))
        if hidden:
            lines += ["", "_" + more + "_"]
        lines += ["", ("_由 preflight.py %s 生成。通过检查不代表一定过审。_" if zh else "_Generated by preflight.py %s. Passing does not guarantee approval._") % VERSION]
        return "\n".join(lines)
    tty = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None

    def col(level, s):
        return "\033[%sm%s\033[0m" % (COLOR[level], s) if tty else s
    lines = [("App Store 上架预检  " if zh else "App Store preflight  ") + target + "  [" + platform + "]", ""]
    for i in items:
        rule = (" [%s]" % i["rule"]) if i["rule"] else ""
        heur = (" (启发式)" if zh else " (heuristic)") if i["heuristic"] else ""
        lines.append("%s %s%s%s" % (col(i["level"], "%s %-4s" % (ICON[i["level"]], i["level"])), i["title"], rule, heur))
        if i["fix"] and i["level"] != "PASS":
            lines.append("         → " + i["fix"])
        if i["ref"] and i["level"] in ("FAIL", "WARN"):
            lines.append("         ↗ " + i["ref"])
    if hidden:
        lines.append("         " + more)
    lines += ["", ("结果：" if zh else "Result: ") + summary,
              "通过检查不代表一定过审，App Review 还会人工判断。" if zh else "Passing does not guarantee approval; App Review also judges what no script can see.",
              "看懂某一条：python3 explain.py --rule <条款号，如 2.4.5>" if zh else "Understand a finding: python3 explain.py --rule <guideline, e.g. 2.4.5>"]
    return "\n".join(lines)


EPILOG = """examples:
  python3 preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive
  python3 preflight.py MyApp.app --lang zh
  python3 preflight.py path/to/MyAppProject              # Xcode project folder
  python3 preflight.py --metadata metadata.json --screenshots shots/
  python3 preflight.py MyApp.xcarchive --format json > report.json
  python3 preflight.py MyApp.app --top 5                 # only the 5 worst findings

exit codes:
  0  no FAIL found
  1  at least one FAIL (with --strict: or a WARN)
  2  bad input or usage (path missing, not an .ipa/zip, no arguments)
  3  part of the check crashed; the report is incomplete (please report it)

understand a finding:  python3 explain.py --rule 2.4.5
"""


def rule_index():
    """preflight code -> [rule ids] from data/rules.json (optional)."""
    try:
        with open(os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "data", "rules.json"), "r", encoding="utf-8") as f:
            rules = json.load(f)["rules"]
    except Exception:
        return {}
    idx = {}
    for r in rules:
        for c in r.get("preflight", []):
            idx.setdefault(c, []).append(r["id"])
    return idx


def main(argv=None):
    ap = argparse.ArgumentParser(prog="preflight.py", description="App Store pre-submission checker (macOS first, iOS too). Zero dependencies. 上架前自检（macOS 优先，也支持 iOS），无需安装任何依赖。", epilog=EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", nargs="?", help=".app / .xcarchive / .ipa / project folder / Info.plist / .entitlements / PrivacyInfo.xcprivacy")
    ap.add_argument("--platform", choices=["auto", "macos", "ios"], default="auto", help="force the platform (default: detect)")
    ap.add_argument("--metadata", help="App Store text as JSON (see templates/metadata.example.json)")
    ap.add_argument("--screenshots", help="folder of screenshots to check")
    ap.add_argument("--lang", choices=["en", "zh"], help="report language (default: from $LANG)")
    ap.add_argument("--format", choices=["text", "md", "json"], default="text", help="text (terminal), md (paste into an issue/PR), json (tools/CI)")
    ap.add_argument("--strict", action="store_true", help="also exit 1 on warnings (for CI)")
    ap.add_argument("--top", type=int, metavar="N", help="show only the first N findings (worst first); the summary still counts everything. Ignored for json")
    ap.add_argument("--no-source", action="store_true", help="skip source-code heuristics in project mode")
    ap.add_argument("--version", action="version", version=VERSION)
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    lang = a.lang or ("zh" if os.environ.get("LANG", "").lower().startswith("zh") else "en")
    r = Report(lang)
    if not (a.path or a.metadata or a.screenshots):
        ap.print_usage(sys.stderr)
        return 2
    platform = a.platform if a.platform != "auto" else "macos"
    target = a.path or a.metadata or a.screenshots
    tmp = None
    crashed = False

    def guard(what, fn, *args):
        nonlocal crashed
        try:
            return fn(*args)
        except Exception as e:  # never crash: record and continue
            crashed = True
            r.add("WARN", "internal_error", what=what, err="%s: %s" % (type(e).__name__, str(e)[:200]))
            return None
    try:
        if a.path:
            p = os.path.abspath(a.path.rstrip("/\\"))
            if not os.path.exists(p):
                print(("路径不存在：%s" if lang == "zh" else "No such path: %s") % p, file=sys.stderr)
                return 2
            if p.endswith(".ipa") and os.path.isfile(p):
                tmp = tempfile.mkdtemp(prefix="preflight-")
                try:
                    with zipfile.ZipFile(p) as z:
                        z.extractall(tmp)
                except (zipfile.BadZipFile, OSError, RuntimeError) as e:
                    print(("这不是有效的 .ipa（zip）文件：%s（%s）" if lang == "zh" else "Not a valid .ipa (zip) file: %s (%s)") % (p, e), file=sys.stderr)
                    return 2
                pay = os.path.join(tmp, "Payload")
                apps = [os.path.join(pay, x) for x in sorted(os.listdir(pay)) if x.endswith(".app")] if os.path.isdir(pay) else []
                if apps:
                    platform = guard("app", run_app, r, apps[0], "ios" if a.platform == "auto" else a.platform) or "ios"
                else:
                    r.add("FAIL", "nothing", path=p)
            elif p.endswith(".xcarchive") and os.path.isdir(p):
                ad = os.path.join(p, "Products", "Applications")
                apps = [os.path.join(ad, x) for x in sorted(os.listdir(ad)) if x.endswith(".app")] if os.path.isdir(ad) else []
                if apps:
                    platform = guard("archive", run_app, r, apps[0], a.platform) or platform
                else:
                    r.add("FAIL", "nothing", path=p)
            elif p.endswith(".app") and os.path.isdir(p):
                platform = guard("app", run_app, r, p, a.platform) or platform
            elif os.path.isfile(p):
                platform = guard("file", run_single_file, r, p, a.platform) or platform
            elif os.path.isdir(p):
                platform = guard("project", run_project, r, p, a.platform, not a.no_source) or platform
        if a.metadata:
            if not os.path.isfile(a.metadata):
                print(("找不到元数据文件：%s" if lang == "zh" else "Metadata file not found: %s") % a.metadata, file=sys.stderr)
                return 2
            guard("metadata", lint_metadata, r, a.metadata)
        if a.screenshots:
            if not os.path.isdir(a.screenshots):
                print(("找不到截图文件夹：%s" if lang == "zh" else "Screenshot folder not found: %s") % a.screenshots, file=sys.stderr)
                return 2
            guard("screenshots", lint_screenshots, r, a.screenshots, platform)
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    idx = rule_index()
    for it in r.items:
        it["rules"] = idx.get(it["id"], [])
    print(render(r, a.format, target, platform, a.top))
    c = r.counts()
    if crashed:
        return 3
    return 1 if c["FAIL"] or (a.strict and c["WARN"]) else 0


if __name__ == "__main__":
    sys.exit(main())
