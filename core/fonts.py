"""Cross-platform CJK font detection with auto-download fallback."""
import os
import sys
from pathlib import Path


_CANDIDATES = {
    "win32": [
        "C:/Windows/Fonts/msyh.ttc",       # Microsoft YaHei
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
    ],
    "darwin": [
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
    ],
    "linux": [
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJKsc-Regular.ttf",
    ],
}


def find_cjk_font() -> str:
    """Return path to a usable CJK font. Download WQY Microhei if none found."""
    platform = "linux" if sys.platform.startswith("linux") else sys.platform
    candidates = _CANDIDATES.get(platform, _CANDIDATES["linux"])

    for path in candidates:
        if os.path.exists(path):
            return path

    return _download_wqy()


def _download_wqy() -> str:
    """Download WQY Microhei (~9 MB) as a last resort."""
    import urllib.request

    cache_dir = Path.home() / ".cache" / "pdf_translate_overlay"
    cache_dir.mkdir(parents=True, exist_ok=True)
    font_path = cache_dir / "wqy-microhei.ttc"

    if font_path.exists():
        return str(font_path)

    urls = [
        "https://github.com/anthonyfok/fonts-wqy-microhei/raw/master/wqy-microhei.ttc",
        "https://cdn.jsdelivr.net/gh/anthonyfok/fonts-wqy-microhei@master/wqy-microhei.ttc",
    ]
    for url in urls:
        try:
            print(f"Downloading CJK font from {url} ...")
            urllib.request.urlretrieve(url, str(font_path))
            return str(font_path)
        except Exception:
            continue

    raise RuntimeError(
        "No CJK font found. Install manually:\n"
        "  Ubuntu/Debian: sudo apt install fonts-wqy-microhei\n"
        "  Windows:       already included (msyh.ttc)\n"
        "  macOS:         already included (PingFang / Songti)"
    )
