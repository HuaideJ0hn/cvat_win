"""Generate a small overlay for one verified Windows release. No services are started."""
from hashlib import sha256
from pathlib import Path

COMPONENTS = Path(__file__).resolve().parents[1] / "components"
FORMATS = "server/cvat/apps/dataset_manager/formats/"
BUNDLE = "cvat-ui.9eda77f633acb164a368.min.js"


def replace(data, old, new):
    if data.count(old) != 1:
        raise ValueError("Unexpected or ambiguous upstream patch site")
    return data.replace(old, new)


def overlay(read):
    # Keep the private path in the installation, outside the source tree.
    launcher = replace(read("run-cvat.py"), b"    prepare_dependencies(RUNTIME)", b'''    share = Path((ROOT / "local/share.txt").read_text("utf-8-sig").strip())
    if not share.is_absolute() or not share.is_dir():
        raise RuntimeError("Check the image directory in local/share.txt.")
    (STATE / "stop.request").unlink(missing_ok=True)
    prepare_dependencies(RUNTIME)''')
    launcher = replace(launcher, b"        while True:\n            for name, process in children.items():",
                       b'''        while not (STATE / "stop.request").is_file():
            for name, process in children.items():''')
    launcher = replace(launcher, b"            time.sleep(1)\n\n\nif __name__", b'''            time.sleep(1)
        (STATE / "stop.request").unlink(missing_ok=True)
        print("Stopping CVAT via the regular shutdown stack.", flush=True)


if __name__''')
    settings = read("server/cvat_windows_settings.py") + b'''
from pathlib import Path
_share_file = Path(__file__).resolve().parents[1] / "local/share.txt"
SHARE_ROOT = Path(_share_file.read_text("utf-8-sig").strip())
if not SHARE_ROOT.is_absolute() or not SHARE_ROOT.is_dir():
    raise RuntimeError("Check the configured image share.")
'''
    urls = replace(read("server/cvat_windows_urls.py"), b"urlpatterns = [", b"""from local_folders import folders

urlpatterns = [
    path("local-ui/folders/", folders),
    path("local-ui/folders/<slug:key>/", folders),""")
    registry = read(FORMATS + "registry.py") + b'''
# Local format. Keep the original segmentation exporter unchanged.
from .independent_png import export_png
exporter(name="Independent Mask PNG", version="1.0", ext="ZIP")(export_png)
'''
    js = replace(read("web/assets/" + BUNDLE),
                 b"set enabled(e){Aa.removeUnderlyingMaskPixels.enabled=e}",
                 b"set enabled(e){Aa.removeUnderlyingMaskPixels.enabled=!1}")
    js = replace(js, b'icon:r.createElement(c.A,null),onClick:()=>Q(!Z)',
                 b'icon:r.createElement(c.A,null),disabled:!0,title:"Mask overlap protected","aria-label":"Mask overlap protected"')
    if sha256(js).hexdigest() != "12ce85b97152ada70349046f47fe6c435f34031b49031a189db7c4c0893690e1":
        raise ValueError("Unexpected patched UI")
    name = "cvat-ui." + sha256(js).hexdigest()[:20] + ".min.js"
    notes = (COMPONENTS / "web/notes.js").read_bytes()
    guide = "local-cvat-notes." + sha256(notes).hexdigest()[:16] + ".js"
    index = replace(read("web/index.html"), BUNDLE.encode(), name.encode())
    index = replace(index, b"</body>", f'<script defer="defer" src="/assets/{guide}"></script></body>'.encode())
    changes = {
        "run-cvat.py": launcher,
        "server/cvat_windows_settings.py": settings,
        FORMATS + "registry.py": registry,
        FORMATS + "independent_png.py": (COMPONENTS / "export/independent_png.py").read_bytes(),
        "web/assets/" + name: js,
        "web/assets/" + guide: notes,
        "web/index.html": index,
        "server/cvat_windows_urls.py": urls,
        "server/local_folders.py": (COMPONENTS / "windows/local_folders.py").read_bytes(),
        "local/folders.json": (COMPONENTS / "windows/folders.example.json").read_bytes(),
        "local/control.py": (COMPONENTS / "windows/control.py").read_bytes(),
    }
    for cmd in ("启动CVAT.cmd", "关闭CVAT.cmd", "检查CVAT状态.cmd", "查看初始密码.cmd"):
        changes[cmd] = (COMPONENTS / "windows" / cmd).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    for path, data in changes.items():
        if path.endswith(".py"):
            compile(data, path, "exec")
    return changes
