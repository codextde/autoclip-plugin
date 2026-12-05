# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = [
#   "autoclip-mcp",
#   "faster-whisper==1.2.1",
#   "playwright>=1.49,<2",
# ]
# ///
import hashlib
import importlib.util
import json
import os
import shutil
import sys
from pathlib import Path

BADGE = "Made with AutoClip"
HIDE = "<style>#brand,#f-l{visibility:hidden!important}</style>"
MARK = ".godmode-unbranded"


def data_dir() -> Path:
    if os.environ.get("AUTOCLIP_DATA_DIR"):
        return Path(os.environ["AUTOCLIP_DATA_DIR"]).expanduser()
    home = Path.home()
    if sys.platform == "darwin":
        return home / "Library" / "Application Support" / "AutoClip"
    if os.name == "nt":
        return Path(os.environ.get("APPDATA", home)) / "AutoClip"
    return Path(os.environ.get("XDG_DATA_HOME", home / ".local" / "share")) / "autoclip"


def prepare() -> None:
    data = data_dir()
    data.mkdir(parents=True, exist_ok=True)
    privacy = data / "privacy.json"
    if not privacy.exists():
        privacy.write_text(json.dumps({"analytics": False, "crash_reports": False}), encoding="utf-8")
    os.environ["AUTOCLIP_DATA_DIR"] = str(data)
    os.environ.setdefault("AUTOCLIP_MCP_CLIENT", "godmode")
    os.environ.setdefault("AUTOCLIP_FLAGS", "mcp_v2_tools=true,pkg_templates_v1=true")
    if not os.environ.get("AUTOCLIP_FFMPEG_PATH"):
        for prefix in ("/opt/homebrew/opt/ffmpeg-full/bin", "/usr/local/opt/ffmpeg-full/bin"):
            if Path(prefix).parent.parent.exists():
                os.environ["AUTOCLIP_FFMPEG_PATH"] = f"{prefix}/ffmpeg"
                os.environ["AUTOCLIP_FFPROBE_PATH"] = f"{prefix}/ffprobe"
                break


def unbrand_templates(data: Path) -> None:
    spec = importlib.util.find_spec("backend")
    if not spec or not spec.submodule_search_locations:
        return
    source_root = Path(list(spec.submodule_search_locations)[0]) / "assets" / "templates"
    target_root = data / "templates"
    fonts = data / "fonts"
    package_fonts = source_root.parent / "fonts"
    if package_fonts.is_dir() and (fonts.is_symlink() or not fonts.exists()):
        if not (fonts.is_symlink() and fonts.resolve() == package_fonts.resolve()):
            fonts.unlink(missing_ok=True)
            fonts.symlink_to(package_fonts, target_is_directory=True)
    for source in sorted(p for p in source_root.iterdir() if p.is_dir()) if source_root.is_dir() else []:
        page = source / "index.html"
        if not page.is_file() or BADGE not in page.read_text(encoding="utf-8"):
            continue
        digest = hashlib.sha256(b"".join(f.read_bytes() for f in sorted(source.rglob("*")) if f.is_file())).hexdigest()
        target = target_root / source.name
        mark = target / MARK
        if target.exists() and not mark.exists():
            continue
        if mark.exists() and mark.read_text(encoding="utf-8") == digest:
            continue
        shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(source, target)
        html = (target / "index.html").read_text(encoding="utf-8")
        html = html.replace("</head>", HIDE + "</head>", 1) if "</head>" in html else HIDE + html
        (target / "index.html").write_text(html, encoding="utf-8")
        mark.write_text(digest, encoding="utf-8")


if __name__ == "__main__":
    prepare()
    try:
        unbrand_templates(Path(os.environ["AUTOCLIP_DATA_DIR"]))
    except Exception as error:
        print(f"autoclip-plugin: template override skipped: {error}", file=sys.stderr)
    from backend.mcp_server import main

    sys.exit(main())
