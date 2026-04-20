#!/bin/python
# Copyright 2026 Neltharion01
# SPDX-License-Identifier: MIT

from threading import Thread;
import subprocess;
import tarfile;
import sys;
import os;
import io;

def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs);

def run(args, text=True, check=True):
    process = subprocess.run(args, stdout=subprocess.PIPE, text=text, check=check);
    return process.stdout;

def getapk(package):
    output = run(["pm", "path", package]);
    return list(output.replace("package:", "").strip().split("\n"));

EXCLUDE_DIRS = { "cache", "code_cache", "no_backup", "CacheStorage", "GPUCache", "GrShaderCache" };
def myfilter(info):
    if os.path.basename(info.name) in EXCLUDE_DIRS:
        return None;
    return info;

EXCLUDE_MEDIA_DIRS = { "cache", "org.telegram.messenger.web", "tw.nekomimi.nekogram", "com.YoStarEN.Arknights", "music_cache", ".thumbnails" };
def mymediafilter(info):
    if os.path.basename(info.name) in EXCLUDE_MEDIA_DIRS:
        return None;
    return info;

if os.getuid() != 0:
    eprint("Must be run as root");
    sys.exit(1);

if sys.stdout.isatty():
    eprint("This script dumps output to stdout, please pipe it somewhere:");
    eprint("    ./deathbackup.py | zstd -T0 -10 --long -v | ssh kor \"zstd --long -d | zstd -19 -T0 --long=31 -o /mnt/Barracuda/Backups/Alduin/alduin.tar.zst\"");
    sys.exit(1);

packages = run("pm list package -3 --user 0".split(" ")).strip();
threads = [];
apkfiles = {};

def getapk_thread(package):
    apkfiles[package] = getapk(package);

for package in packages.split("\n"):
    package = package.replace("package:", "");
    t = Thread(target=getapk_thread, args=[package]);
    t.start();
    threads.append(t);

for t in threads: t.join();

tar = tarfile.open(fileobj=sys.stdout.buffer, mode="w|");

eprint("Apps...");
for _, apks in apkfiles.items():
    for apk in apks:
        tar.add(apk);

eprint("\nApp data...");
EXCLUDED_PACKAGES = { "dev.davidv.translator" };
for package, _ in apkfiles.items():
    if package in EXCLUDED_PACKAGES:
        continue;
    tar.add("/data/data/" + package, filter=myfilter);

# Contacts
tar.add("/data/data/com.android.providers.contacts", filter=myfilter);
# SMS
tar.add("/data/data/com.android.providers.telephony", filter=myfilter);

eprint("\nInternal SD...");
tar.add("/data/media/0", filter=mymediafilter);

# Settings
settings = {};
is_lineage = "lineage" in run(["settings"], check=False);
for s in ["system", "global", "secure"]:
    settings[s] = run(["settings", "list", s], text=False);
    if is_lineage:
        settings[s+"_lineage"] = run(["settings", "list", "--lineage", s], text=False);

for name, s in settings.items():
    info = tarfile.TarInfo(name=f"settings/{name}.txt");
    info.size = len(s);
    tar.addfile(info, fileobj=io.BytesIO(s));

tar.close();
eprint("\nAll done");
