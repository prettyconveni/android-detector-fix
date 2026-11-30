#!/usr/bin/env python3
"""Safely flip one boolean field in HMA-OSS config.json for a single target package.

Why this exists: HMA-OSS keeps its live config at
/data/misc/hide_my_applist_<random>/config.json, owned system:system mode 600.
Hand-editing it with `echo >` breaks owner/SELinux context, and a full re-dump
reformats the whole file. This script does a byte-level single-value replacement,
backs the file up on device, restores owner/mode/context, removes the staging copy
from /data/local/tmp (that directory is scanned by detectors), and reads the value
back to prove the write landed.

Usage:
    python hma_scope_set.py --pkg com.chunqiunativecheck --field hideInstallationSource --value false
    python hma_scope_set.py --pkg com.maple.detect --list
    python hma_scope_set.py --pkg com.maple.detect --field hideInstallationSource --value false --dry-run
"""
import argparse
import base64
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile

ADB = os.environ.get("ADB", "adb")
CONFIG_GLOB = "/data/misc/hide_my_applist_*"
MANAGER_PKG = "org.frknkrc44.hma_oss"
STAGING = "/data/local/tmp/_hma_cfg_new"


def _adb(args, serial, binary=False):
    cmd = [ADB] + (["-s", serial] if serial else []) + args
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError("adb failed: %s\n%s" % (" ".join(cmd), p.stderr.decode("utf-8", "replace")))
    return p.stdout if binary else p.stdout.decode("utf-8", "replace")


def sh(cmd, serial):
    return _adb(["shell", cmd], serial)


def find_config(serial):
    out = sh('su -c "ls -d %s"' % CONFIG_GLOB, serial)
    for line in out.splitlines():
        d = line.strip()
        if not d:
            continue
        try:
            sh('su -c "ls %s/config.json"' % d, serial)
            return "%s/config.json" % d
        except RuntimeError:
            continue
    raise RuntimeError("HMA-OSS config.json not found (is HMA-OSS installed and running as root?)")


def read_text(path, serial):
    out = sh('su -c "base64 %s"' % path, serial)
    return base64.b64decode("".join(out.split())).decode("utf-8")


def read_counts(serial):
    cfg = find_config(serial)
    counts_path = cfg.rsplit("/", 1)[0] + "/filter_count.json"
    try:
        return json.loads(read_text(counts_path, serial))
    except Exception:
        return None


def scope_slice(text, pkg):
    key = '"%s":{' % pkg
    start = text.find(key)
    if start < 0:
        raise RuntimeError("package %s not present in HMA scope" % pkg)
    i = start + len(key) - 1
    depth = 0
    in_str = False
    esc = False
    for pos in range(i, len(text)):
        ch = text[pos]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return start, pos + 1
    raise RuntimeError("unbalanced braces for %s" % pkg)


def set_field_in_text(text, pkg, field, value):
    """Byte-level replace of one boolean field inside the package's scope object."""
    start, end = scope_slice(text, pkg)
    body = text[start:end]
    pat = re.compile(r'"%s":\s*(true|false)' % re.escape(field))
    m = pat.search(body)
    if not m:
        parsed = json.loads("{" + body + "}")
        fields = ", ".join(sorted(list(parsed.values())[0].keys()))
        raise RuntimeError("field %s not found in %s scope; fields: %s" % (field, pkg, fields))
    old = m.group(1)
    if old == value:
        return text, old
    new_text = text[:start] + body[:m.start()] + '"%s":%s' % (field, value) + body[m.end():] + text[end:]
    json.loads(new_text)  # validate before touching the device
    return new_text, old


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", required=True)
    ap.add_argument("--field")
    ap.add_argument("--value", choices=["true", "false"])
    ap.add_argument("--serial")
    ap.add_argument("--list", action="store_true", help="print current boolean fields for the package")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-restart", action="store_true", help="do not force-stop the target app / HMA manager")
    args = ap.parse_args()

    path = find_config(args.serial)
    print("config: %s" % path)
    text = read_text(path, args.serial)

    if args.list:
        obj = json.loads(text)
        scope = obj.get("scope", {}).get(args.pkg)
        if scope is None:
            print("package not in scope")
            return 1
        for k, v in scope.items():
            if isinstance(v, bool):
                print("  %-32s %s" % (k, "true" if v else "false"))
            elif isinstance(v, list):
                print("  %-32s %s" % (k, v))
        return 0

    if not args.field or not args.value:
        ap.error("--field and --value are required unless --list is used")

    new_text, old = set_field_in_text(text, args.pkg, args.field, args.value)
    if old == args.value:
        print("already %s=%s, nothing to do" % (args.field, old))
        return 0

    if args.dry_run:
        print("dry-run: %s %s -> %s (no write)" % (args.field, old, args.value))
        return 0

    ts = datetime.datetime.now().strftime("%Y%m%d")
    sh('su -c "cp -p %s %s.bak-%s"' % (path, path, ts), args.serial)

    tmp = tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False)
    tmp.write(new_text.encode("utf-8"))
    tmp.close()
    try:
        _adb(["push", tmp.name, STAGING], args.serial)
        sh('su -c "cp %s %s && chown system:system %s && chmod 600 %s && restorecon %s"'
           % (STAGING, path, path, path, path), args.serial)
    finally:
        os.unlink(tmp.name)
        try:
            sh('su -c "rm -f %s"' % STAGING, args.serial)
        except RuntimeError:
            pass

    verify = json.loads(read_text(path, args.serial))["scope"][args.pkg][args.field]
    if bool(verify) != (args.value == "true"):
        raise RuntimeError("write-back verification failed: %s=%s" % (args.field, verify))
    print("ok: %s.%s %s -> %s (backup: %s.bak-%s)" % (args.pkg, args.field, old, args.value, path, ts))

    if not args.no_restart:
        for p in (args.pkg, MANAGER_PKG):
            try:
                sh("am force-stop %s" % p, args.serial)
            except RuntimeError:
                pass
        print("restarted: %s, %s (launch the detector yourself to re-scan)" % (args.pkg, MANAGER_PKG))
        counts = read_counts(args.serial)
        if counts:
            c = counts.get("filterCounts", {}).get(args.pkg)
            if c:
                print("hook counters for %s: %s" % (args.pkg, json.dumps(c, sort_keys=True)))
                print("tip: packageManagerCount should keep growing; the hook family you just changed should stop.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001 - CLI surface
        print("ERROR: %s" % exc, file=sys.stderr)
        sys.exit(1)
