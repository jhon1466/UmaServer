"""Setup and start the UmaPS server, managed by the desktop application.

    python server/launcher.py --region global|jp [--no-admin] [--reset-venv] [--yes]

Each run, idempotently:
  1. creates server/.venv and installs server/requirements.txt (again only when
     that file changes),
  2. mints a self-signed TLS key/cert for the region (the redirect plugin
     accepts the configured server's certificate, so nothing is installed into
     any trust store),
  3. checks for Rust -- offering to install it via rustup -- and builds the
     race engines when their sources are newer than the binaries,
  4. finds the game install, points MASTER_MDB_PATH at its master.mdb and
     extracts the race course data from its assets (tools/extract_race_assets.py)
     (installing plugin/hachimi_redirect.dll is left to the user; see README),
  5. starts the server, plus the admin panel (opened in your browser) unless
     --no-admin or --reload is given.

Only the standard library is used before the venv exists.
"""

from __future__ import annotations

import argparse
import atexit
import hashlib
import json
import os
import platform
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

SERVER = Path(__file__).resolve().parent
ROOT = SERVER.parent
VENV = SERVER / ".venv"
WINDOWS = os.name == "nt"
MAC = sys.platform == "darwin"
PORTABLE_PYTHON = os.environ.get("UMASERVER_PORTABLE_PYTHON") == "1" or any(Path(sys.executable).parent.glob("*._pth"))
VENV_PY = Path(sys.executable) if PORTABLE_PYTHON else VENV / ("Scripts/python.exe" if WINDOWS else "bin/python")
MIN_PY = (3, 11)

# Unprivileged ports on loopback: no root/admin, no setcap. The plugin is told
# the exact address in its Hachimi menu, so the official port 443 isn't needed.
REGIONS = {
    "global": dict(app="app.main:app", port=8443, admin_port=8189, cert="server", install="UmamusumePrettyDerby",
                   data="UmamusumePrettyDerby_Data", exe="UmamusumePrettyDerby.exe"),
    "jp": dict(app="app.jp.server:app", port=8444, admin_port=8190, cert="jp", install="UmamusumePrettyDerby_Jpn",
               data="UmamusumePrettyDerby_Jpn_Data", exe="UmamusumePrettyDerby_Jpn.exe"),
}
HOST = "127.0.0.1"

ASSUME_YES = False


def say(msg: str = "") -> None:
    print(msg, flush=True)


def step(msg: str) -> None:
    say(f"\n== {msg}")


def ask(question: str) -> bool:
    if ASSUME_YES:
        say(f"{question} [Y/n] y (--yes)")
        return True
    try:
        answer = input(f"{question} [Y/n] ").strip().lower()
    except EOFError:
        return False
    return answer in ("", "y", "yes")


def die(msg: str) -> "None":
    say(f"\nERROR: {msg}")
    sys.exit(1)


def run(cmd: list, **kw) -> None:
    say("  $ " + " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True, **kw)


# --- 1. venv -----------------------------------------------------------------

def ensure_venv(reset: bool) -> None:
    step("Python environment")
    if sys.version_info < MIN_PY:
        die(f"Python {MIN_PY[0]}.{MIN_PY[1]}+ is required (this is {platform.python_version()}).")
    if PORTABLE_PYTHON:
        req = SERVER / "requirements.txt"
        stamp = SERVER / ".portable-requirements.sha256"
        digest = hashlib.sha256(req.read_bytes()).hexdigest()
        if not stamp.exists() or stamp.read_text().strip() != digest:
            run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check",
                 "--no-warn-script-location", "--only-binary=:all:", "--find-links", ROOT / "runtime", "-r", req])
            stamp.write_text(digest)
        say("  ok")
        return
    if reset and VENV.exists():
        shutil.rmtree(VENV)
    if not VENV_PY.exists():
        say(f"  creating {VENV}")
        run([sys.executable, "-m", "venv", VENV])
    req = SERVER / "requirements.txt"
    stamp = VENV / ".requirements.sha256"
    digest = hashlib.sha256(req.read_bytes()).hexdigest()
    if not stamp.exists() or stamp.read_text().strip() != digest:
        run([VENV_PY, "-m", "pip", "install", "--disable-pip-version-check", "-q", "--upgrade", "pip"])
        run([VENV_PY, "-m", "pip", "install", "--disable-pip-version-check", "-q", "-r", req])
        stamp.write_text(digest)
    say("  ok")


def in_venv() -> bool:
    if PORTABLE_PYTHON:
        return True
    try:
        return Path(sys.prefix).resolve() == VENV.resolve()
    except OSError:
        return False


# --- 2. certificates -----------------------------------------------------------

def ensure_cert(name: str) -> tuple[Path, Path]:
    step("TLS certificate")
    certs = SERVER / "certs"
    key_path, cert_path = certs / f"{name}.key.pem", certs / f"{name}.cert.pem"
    if key_path.exists() and cert_path.exists():
        say(f"  ok ({cert_path.relative_to(ROOT)})")
        return key_path, cert_path

    import datetime
    import ipaddress
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID

    certs.mkdir(parents=True, exist_ok=True)
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, f"UmaPS local {name}")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject).issuer_name(subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=3650))
        .add_extension(x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.IPAddress(ipaddress.ip_address(HOST)),
        ]), critical=False)
        .sign(key, hashes.SHA256())
    )
    key_path.write_bytes(key.private_bytes(serialization.Encoding.PEM,
                                           serialization.PrivateFormat.TraditionalOpenSSL,
                                           serialization.NoEncryption()))
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    if not WINDOWS:
        key_path.chmod(0o600)
    say(f"  created {cert_path.relative_to(ROOT)}")
    return key_path, cert_path


# --- 3. Rust + race engines ----------------------------------------------------

def find_cargo() -> str | None:
    found = shutil.which("cargo")
    if found:
        return found
    home = Path.home() / ".cargo" / "bin" / ("cargo.exe" if WINDOWS else "cargo")
    return str(home) if home.exists() else None


def install_rust() -> None:
    if WINDOWS:
        # The GNU host toolchain ships its own linker, so no Visual Studio
        # Build Tools are needed for the race engines.
        exe = Path(tempfile.gettempdir()) / "rustup-init.exe"
        say("  downloading rustup-init.exe ...")
        urllib.request.urlretrieve("https://win.rustup.rs/x86_64", exe)
        run([exe, "-y", "--profile", "minimal", "--default-host", "x86_64-pc-windows-gnu"])
    else:
        if not shutil.which("curl"):
            die("curl is needed to install Rust. Install curl (or Rust from https://rustup.rs) and re-run.")
        run(["sh", "-c", "curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal"])


def newest_mtime(paths: list[Path]) -> float:
    newest = 0.0
    for p in paths:
        if p.is_file():
            newest = max(newest, p.stat().st_mtime)
        elif p.is_dir():
            for f in p.rglob("*"):
                if f.is_file():
                    newest = max(newest, f.stat().st_mtime)
    return newest


def ensure_engines() -> None:
    step("Race engines (Rust)")
    for crate in ("race_exact_rs", "race_engine_rs"):
        binary = SERVER / crate / "target" / "release" / (crate + (".exe" if WINDOWS else ""))
        if not binary.is_file():
            fallback = ROOT / "runtime" / (crate + (".exe" if WINDOWS else ""))
            if fallback.is_file():
                binary.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(fallback, binary)
        if not binary.is_file():
            die(f"Falta el motor precompilado {crate}. Vuelve a ejecutar la instalación desde UmaPS Admin.")
        say(f"  {crate}: up to date")


# --- 4. game install, master.mdb, Hachimi plugin ---------------------------------

def steam_roots() -> list[Path]:
    home = Path.home()
    roots: list[Path] = []
    if WINDOWS:
        for env in ("ProgramFiles(x86)", "ProgramFiles"):
            if os.environ.get(env):
                roots.append(Path(os.environ[env]) / "Steam")
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
                roots.insert(0, Path(winreg.QueryValueEx(k, "SteamPath")[0]))
        except OSError:
            pass
    elif MAC:
        prefix = Path(os.environ.get("UMA_WINEPREFIX", home / "Games" / "steam"))
        roots.append(prefix / "drive_c" / "Program Files (x86)" / "Steam")
    else:
        roots += [home / ".local/share/Steam", home / ".steam/steam",
                  home / ".var/app/com.valvesoftware.Steam/.local/share/Steam"]
    # Extra libraries listed in libraryfolders.vdf.
    libraries: list[Path] = []
    for root in roots:
        libraries.append(root)
        vdf = root / "steamapps" / "libraryfolders.vdf"
        if vdf.exists():
            for line in vdf.read_text(errors="ignore").splitlines():
                parts = line.strip().split('"')
                if len(parts) >= 4 and parts[1] == "path":
                    lib = parts[3].replace("\\\\", "\\")
                    if MAC or not WINDOWS:
                        # Wine-side paths (C:\..., Z:\...) inside a prefix.
                        if lib[1:3] == ":\\":
                            drive = lib[0].lower()
                            rest = lib[3:].replace("\\", "/")
                            lib = ("/" + rest) if drive == "z" else str(root.parents[2] / f"drive_{drive}" / rest)
                    libraries.append(Path(lib))
    seen, unique = set(), []
    for lib in libraries:
        key = str(lib).lower()
        if key not in seen:
            seen.add(key)
            unique.append(lib)
    return unique


def find_game(info: dict) -> Path | None:
    override = os.environ.get("UMA_GAME_DIR")
    if override:
        return Path(override)
    for lib in steam_roots():
        game = lib / "steamapps" / "common" / info["install"]
        if (game / info["exe"]).exists():
            return game
    return None


RACE_ASSETS = {"global": ("race_param_define_global.json", "Global"), "jp": ("race_param_define.json", "JP")}


def ensure_race_assets(region: str, persistent: Path | None) -> None:
    """Course tables + lane curves for the race engine, extracted from the
    user's own install (tools/extract_race_assets.py). Re-extracted after a
    game update changes the asset index."""
    name, label = RACE_ASSETS[region]
    out = SERVER / "data" / name
    meta = persistent / "meta" if persistent else None
    if out.exists() and not (meta and meta.exists() and meta.stat().st_mtime > out.stat().st_mtime):
        say("  race assets: up to date")
        return
    if not (meta and meta.exists()):
        die(f"server/data/{name} is missing and the game's data folder wasn't found to extract it. "
            "Use --game-dir so the launcher can find the game.")
    say("  extracting race course data from your game install ...")
    run([VENV_PY, ROOT / "tools" / "extract_race_assets.py", "--region", label,
         "--persistent", persistent, "--output", out])


def setup_game(region: str, info: dict, enable_redirect: bool = True) -> None:
    step("Game install")
    game = find_game(info)
    if not game:
        say(f"  {info['install']} not found in any Steam library.")
        say("  Set UMA_GAME_DIR to the game folder (the one with the .exe) and re-run,")
        say("  or point at a master.mdb directly with --mdb.")
        if not os.environ.get("MASTER_MDB_PATH"):
            die("master.mdb is required -- the server reads all game data from it.")
        ensure_race_assets(region, None)
        return
    say(f"  found {game}")
    mdb = game / info["data"] / "Persistent" / "master" / "master.mdb"
    if not os.environ.get("MASTER_MDB_PATH"):
        if not mdb.exists():
            die(f"{mdb} is missing. Start the game once so it downloads its data, then re-run.")
        os.environ["MASTER_MDB_PATH"] = str(mdb)
    if region == "jp" and not os.environ.get("UMA_EN_TEXT_MDB"):
        gl = find_game(REGIONS["global"]) if not os.environ.get("UMA_GAME_DIR") else None
        gl_mdb = gl and gl / REGIONS["global"]["data"] / "Persistent" / "master" / "master.mdb"
        if gl_mdb and gl_mdb.exists():
            os.environ["UMA_EN_TEXT_MDB"] = str(gl_mdb)
        else:
            say("  note: Global isn't installed, so JP career events match on Japanese text only.")
    ensure_race_assets(region, game / info["data"] / "Persistent")
    reset_game_login_for_new_server(region, game / info["data"] / "Persistent")
    _restore_ps_savedata(game, game / info["data"] / "Persistent", mdb, activate=enable_redirect)
    setup_hachimi_redirect(region, info, game, enabled=enable_redirect)


def reset_game_login_for_new_server(region: str, persistent: Path) -> None:
    """A brand-new server (no accounts database yet) does not know the
    viewer_id the game has saved from another server. Logging in with it skips
    tool/signup and the game hangs on "Now Loading" in the onboarding flow.
    Moving the game's login save aside makes it sign up as a new player (name
    entry included). It is kept as SaveData.db.bak, never deleted, and only
    done once per server install."""
    data_dir = SERVER / "data" / ("jp" if region == "jp" else "")
    marker = data_dir / ".game_login_reset"
    if (data_dir / "accounts.sqlite3").exists() or marker.exists():
        return
    save = persistent / "d" / "SaveData.db"
    try:
        if save.is_file():
            backup = save.with_name("SaveData.db.bak")
            if backup.exists():
                backup.unlink()
            save.rename(backup)
            say(f"  game login reset for this new server (backup: {backup})")
        data_dir.mkdir(parents=True, exist_ok=True)
        marker.write_text("1", encoding="utf-8")
    except OSError as e:
        say(f"  warning: could not reset the game login ({e}); close the game and run setup again.")


HACHIMI_RELEASE_URL = "https://github.com/kairusds/Hachimi-Edge/releases/latest/download/hachimi.dll"
HACHIMI_LATEST_API = "https://api.github.com/repos/kairusds/Hachimi-Edge/releases/latest"


def ensure_redirect_plugin(cargo: str | None = None) -> Path | None:
    plugin_dir = ROOT / "plugin" / "hachimi_redirect"
    candidates = [
        plugin_dir / "hachimi_redirect.dll",
        ROOT / "runtime" / "hachimi_redirect.dll",
        plugin_dir / "target" / "release" / "hachimi_redirect.dll",
        plugin_dir / "target" / "x86_64-pc-windows-msvc" / "release" / "hachimi_redirect.dll",
        plugin_dir / "target" / "x86_64-pc-windows-gnu" / "release" / "hachimi_redirect.dll",
    ]
    for c in candidates:
        if c.is_file():
            return c

    say("  aviso: hachimi_redirect.dll no encontrado en runtime/ ni plugin/.")
    return None


def _restore_ps_savedata(game: Path, persistent: Path, mdb: Path, activate: bool = True) -> None:
    """Swap SaveData.db into Private Server mode when starting the server
    (saving the official SaveData.db to SaveData.db.bak), and log a non-blocking
    hint if GameAssembly.dll is newer than master.mdb."""
    d_dir = persistent / "d"
    save = d_dir / "SaveData.db"
    off_bak = d_dir / "SaveData.db.bak"
    ps_bak = d_dir / "SaveData.db.ps_bak"
    marker = d_dir / ".ps_savedata_active"
    if activate and not marker.exists():
        try:
            if save.is_file():
                shutil.copy2(str(save), str(off_bak))
            if ps_bak.is_file():
                shutil.copy2(str(ps_bak), str(save))
                say("  restored private-server SaveData.db from SaveData.db.ps_bak")
            elif save.is_file() and off_bak.is_file():
                # First PS launch while official SaveData.db is present: official is backed up in .bak
                pass
            if d_dir.is_dir():
                marker.write_text("1", encoding="utf-8")
        except OSError as e:
            say(f"  warning: could not swap SaveData.db for private server ({e})")
    assembly = game / "GameAssembly.dll"
    if assembly.is_file() and mdb.is_file() and assembly.stat().st_mtime > mdb.stat().st_mtime + 60:
        say("  note: GameAssembly.dll is newer than master.mdb; if you see missing assets after a Steam update, stop the server and open the game once on official servers to update Persistent.")


def _restore_official_savedata(game: Path, info: dict) -> None:
    """When stopping the private server, save the PS SaveData.db to
    SaveData.db.ps_bak and restore the official SaveData.db.bak -> SaveData.db."""
    d_dir = game / info["data"] / "Persistent" / "d"
    save = d_dir / "SaveData.db"
    off_bak = d_dir / "SaveData.db.bak"
    ps_bak = d_dir / "SaveData.db.ps_bak"
    marker = d_dir / ".ps_savedata_active"
    if not off_bak.is_file():
        return
    if not marker.exists() and ps_bak.is_file():
        return
    try:
        if save.is_file():
            shutil.copy2(str(save), str(ps_bak))
        shutil.copy2(str(off_bak), str(save))
        if marker.exists():
            marker.unlink()
    except OSError:
        pass


def setup_hachimi_redirect(region: str, info: dict, game: Path, enabled: bool = True) -> None:
    step("Hachimi Edge & redirect plugin setup")

    # 1. On Steam (Windows), Hachimi Edge is cri_mana_vpx.dll in the game root folder
    hachimi_loader = game / "cri_mana_vpx.dll"
    ver_marker = game / "hachimi" / ".hachimi_edge_version"
    latest_tag: str | None = None
    download_url = HACHIMI_RELEASE_URL
    try:
        api_req = urllib.request.Request(
            HACHIMI_LATEST_API,
            headers={"User-Agent": "UmaPS-Launcher", "Accept": "application/vnd.github+json"},
        )
        with urllib.request.urlopen(api_req, timeout=8) as resp:
            rel = json.loads(resp.read().decode("utf-8"))
            latest_tag = str(rel.get("tag_name") or "").strip() or None
            for asset in rel.get("assets") or []:
                if str(asset.get("name") or "").lower() == "hachimi.dll" and asset.get("browser_download_url"):
                    download_url = str(asset["browser_download_url"])
                    break
    except Exception:
        pass

    installed_tag = None
    if ver_marker.is_file():
        try:
            installed_tag = ver_marker.read_text(encoding="utf-8").strip() or None
        except OSError:
            pass

    needs_download = (not hachimi_loader.exists()) or (
        latest_tag is not None and installed_tag != latest_tag
    )
    if needs_download:
        action = "Updating" if hachimi_loader.exists() else "Downloading"
        tag_note = f" ({latest_tag})" if latest_tag else ""
        say(f"  {action} Hachimi Edge{tag_note} from {download_url} ...")
        try:
            req = urllib.request.Request(download_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = resp.read()
            tmp = hachimi_loader.with_suffix(".dll.tmp")
            tmp.write_bytes(data)
            tmp.replace(hachimi_loader)
            if latest_tag:
                ver_marker.parent.mkdir(parents=True, exist_ok=True)
                ver_marker.write_text(latest_tag, encoding="utf-8")
            say(f"  installed Hachimi Edge{tag_note} -> {hachimi_loader.name}")
        except Exception as e:
            say(f"  warning: could not download/update Hachimi Edge automatically ({e}).")
            if not hachimi_loader.exists():
                say("  You can manually download hachimi.dll from Hachimi-Edge releases and save as cri_mana_vpx.dll in the game folder.")
    else:
        tag_note = f" ({installed_tag})" if installed_tag else ""
        say(f"  Hachimi Edge ({hachimi_loader.name}){tag_note}: up to date")

    # 2. Ensure game/hachimi folder exists
    hachimi_dir = game / "hachimi"
    hachimi_dir.mkdir(parents=True, exist_ok=True)

    # 3. Compile / copy hachimi_redirect.dll into game/hachimi
    src_dll = ensure_redirect_plugin(find_cargo())
    dest_dll = hachimi_dir / "hachimi_redirect.dll"
    if src_dll and src_dll.is_file():
        try:
            shutil.copy2(src_dll, dest_dll)
            say(f"  installed hachimi_redirect.dll -> {hachimi_dir}")
        except PermissionError:
            say("  hachimi_redirect.dll is currently locked (is the game running?)")
        except Exception as e:
            say(f"  warning: could not copy hachimi_redirect.dll ({e})")
    elif not dest_dll.exists():
        say("  warning: hachimi_redirect.dll was not found and could not be built.")

    # 4. Configure hachimi/config.json with load_libraries
    cfg_file = hachimi_dir / "config.json"
    cfg = {}
    if cfg_file.exists():
        try:
            cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
        except Exception:
            cfg = {}
    load_libs = cfg.get("load_libraries")
    if not isinstance(load_libs, list):
        load_libs = []
    rel_path = "hachimi\\hachimi_redirect.dll"
    normalized = [p.replace("/", "\\") for p in load_libs]
    if rel_path not in normalized and "hachimi_redirect.dll" not in normalized:
        load_libs.append(rel_path)
        cfg["load_libraries"] = load_libs
        try:
            cfg_file.write_text(json.dumps(cfg, indent=4), encoding="utf-8")
            say("  configured hachimi/config.json (added hachimi\\hachimi_redirect.dll to load_libraries)")
        except Exception as e:
            say(f"  warning: could not write {cfg_file}: {e}")
    else:
        say("  hachimi/config.json: already configured")

    # 5. Configure redirect.cfg in hachimi/ and in game folder
    target_server = f"https://127.0.0.1:{info['port']}"
    for target_cfg in [hachimi_dir / "redirect.cfg", game / "redirect.cfg"]:
        # Keep the plugin's other options (censor, client_log, custom_support...)
        # and only force the two this launcher owns.
        lines = []
        try:
            if target_cfg.is_file():
                lines = [ln for ln in target_cfg.read_text(encoding="utf-8").splitlines()
                         if ln.split("=", 1)[0].strip() not in ("enabled", "server")]
        except Exception:
            lines = []
        cfg_content = "\n".join([f"enabled={'true' if enabled else 'false'}", f"server={target_server}", *lines]) + "\n"
        try:
            target_cfg.write_text(cfg_content, encoding="utf-8")
        except Exception:
            pass
    state_txt = f"redirecting game to {target_server}" if enabled else "temporarily OFF for official asset update"
    say(f"  configured redirect.cfg ({state_txt})")


# --- 5. start --------------------------------------------------------------------

def port_free(port: int) -> bool:
    with socket.socket() as s:
        try:
            s.bind((HOST, port))
            return True
        except OSError:
            return False


def warn_knobs() -> None:
    cfg_path = SERVER / "client_config.json"
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        for knob in ("force_failure_rate", "force_training_gain"):
            if cfg.get(knob) is not None:
                say(f"  TESTING KNOB LIVE: {knob} = {cfg[knob]} (set it to null in server/client_config.json)")


def open_panel_when_ready(port: int, server: subprocess.Popen) -> None:
    """The server hosts the admin panel itself (app/admin_lifecycle.py); open
    it in the browser once it answers."""
    import time
    import webbrowser
    url = f"http://localhost:{port}"
    for _ in range(240):
        if server.poll() is not None:
            return
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                say(f"  admin panel: {url} (opening in your browser)")
                webbrowser.open(url)
                return
        time.sleep(0.5)


def _disable_redirect(info: dict) -> None:
    game = find_game(info)
    if not game:
        return
    for target_cfg in [game / "hachimi" / "redirect.cfg", game / "redirect.cfg"]:
        if target_cfg.is_file():
            try:
                lines = [ln for ln in target_cfg.read_text(encoding="utf-8").splitlines()
                         if ln.split("=", 1)[0].strip() != "enabled"]
                target_cfg.write_text("\n".join(["enabled=false", *lines]) + "\n", encoding="utf-8")
            except Exception:
                pass
    _restore_official_savedata(game, info)


_WIN_CTRL_HANDLER = None


def _install_redirect_cleanup(info: dict) -> None:
    global _WIN_CTRL_HANDLER
    atexit.register(_disable_redirect, info)

    def _on_signal(_signum, _frame):
        _disable_redirect(info)
        raise SystemExit(0)

    for sig_name in ("SIGTERM", "SIGBREAK"):
        sig = getattr(signal, sig_name, None)
        if sig is not None:
            try:
                signal.signal(sig, _on_signal)
            except Exception:
                pass

    if WINDOWS:
        try:
            import ctypes
            handler_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_uint)

            def _ctrl_handler(_ctrl_type):
                _disable_redirect(info)
                return False

            _WIN_CTRL_HANDLER = handler_type(_ctrl_handler)
            ctypes.windll.kernel32.SetConsoleCtrlHandler(_WIN_CTRL_HANDLER, True)
        except Exception:
            pass


GLOBAL_CDN_MANIFEST = ("https://assets-umamusume-en.akamaized.net/dl/vertical/{}"
                       "/manifests/manifestdat/root.manifest.bsv.lz4")


def _cdn_has(version: int, timeout: float = 2.5) -> bool:
    req = urllib.request.Request(GLOBAL_CDN_MANIFEST.format(version), method="HEAD",
                                 headers={"User-Agent": "UmaServer"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def update_resource_version() -> None:
    """The game only downloads the data version this server announces, and the
    server used to learn newer versions only from the game's own RES-VER header
    -- so it never advanced past the value in client_config.json and new
    banners/content never appeared. Look up the newest data version published
    on the official CDN and announce that instead."""
    from concurrent.futures import ThreadPoolExecutor

    step("Game data version")
    cfg_path = SERVER / "client_config.json"
    try:
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        current = int(str(cfg.get("resource_version") or "0").split(":", 1)[0])
    except Exception as e:
        say(f"  skipped ({e})")
        return
    if not current or not _cdn_has(current):
        say(f"  {current}: CDN not reachable, keeping it")
        return
    best = current
    with ThreadPoolExecutor(max_workers=10) as pool:
        # Step by 100 in parallel batches of 3 until 3 consecutive misses
        for offset in range(0, 30, 3):
            batch = [best + 100 * (i + 1) for i in range(3)]
            hits = [c for c, ok in zip(batch, pool.map(_cdn_has, batch)) if ok]
            if not hits:
                break
            best = max(hits)
        # Fine-tune +10..+90 then +1..+9 in one parallel burst each
        for stride in (10, 1):
            batch = [best + stride * i for i in range(1, 10)]
            hits = [c for c, ok in zip(batch, pool.map(_cdn_has, batch)) if ok]
            if hits:
                best = max(hits)
    if best == current:
        say(f"  {current}: up to date")
        return
    cfg["resource_version"] = str(best)
    cfg_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    say(f"  {current} -> {best} (newest on the official CDN)")


def start(region: str, info: dict, key: Path, cert: Path, reload: bool, admin: bool, open_browser: bool = True) -> None:
    import threading
    os.environ["UMA_REGION"] = region
    os.environ.setdefault("PYTHONUTF8", "1")
    if not admin:
        os.environ["UMA_ADMIN_ENABLED"] = "0"
    if not port_free(info["port"]):
        die(f"port {info['port']} is in use -- is the {region} server already running?")
    arm_port = int(os.environ.get("UMA_JP_ARM_PORT", "8090"))
    if region == "jp" and not port_free(arm_port):
        die(f"port {arm_port} (JP arming channel) is in use -- is another JP server running?")
    warn_knobs()
    if region == "global":
        update_resource_version()
    args = [str(VENV_PY), "-m", "uvicorn", info["app"], "--host", HOST, "--port", str(info["port"]),
            "--ssl-keyfile", str(key), "--ssl-certfile", str(cert)]
    if reload:
        args += ["--reload", "--reload-dir", "app"]
    step(f"Starting the {region} server on https://{HOST}:{info['port']}  (Ctrl-C to stop)")
    say(f"  In the game's Hachimi menu, set the redirect server to https://{HOST}:{info['port']}")
    _install_redirect_cleanup(info)
    server = subprocess.Popen(args, cwd=SERVER)
    if admin and open_browser and os.environ.get("UMA_NO_BROWSER") != "1":
        panel_port = int(os.environ.get("UMA_ADMIN_PORT", info["admin_port"]))
        threading.Thread(target=open_panel_when_ready, args=(panel_port, server), daemon=True).start()
    try:
        code = server.wait()
    except KeyboardInterrupt:
        code = server.wait()  # Ctrl-C reached uvicorn too; let it save and exit
    finally:
        _disable_redirect(info)
    sys.exit(code)


def main() -> None:
    global ASSUME_YES
    ap = argparse.ArgumentParser(description="Set up and start the UmaPS server.")
    ap.add_argument("--region", choices=REGIONS, required=True)
    ap.add_argument("--no-admin", action="store_true", help="don't start the admin panel")
    ap.add_argument("--no-browser", action="store_true", help="don't open the admin panel in a browser")
    ap.add_argument("--setup-only", action="store_true", help="install/configure everything and exit without starting")
    ap.add_argument("--reset-venv", action="store_true", help="recreate server/.venv from scratch")
    ap.add_argument("--reload", action="store_true", help="dev only: restart on code edits")
    ap.add_argument("--mdb", metavar="FILE", help="use this master.mdb instead of the game install's")
    ap.add_argument("--game-dir", metavar="DIR", help="game folder (the one with the .exe), if not auto-detected")
    ap.add_argument("--yes", "-y", action="store_true", help="answer yes to every prompt")
    args = ap.parse_args()
    ASSUME_YES = args.yes
    if args.mdb:
        mdb = Path(args.mdb).expanduser().resolve()
        if not mdb.is_file():
            die(f"--mdb: {mdb} not found")
        os.environ["MASTER_MDB_PATH"] = str(mdb)
    if args.game_dir:
        os.environ["UMA_GAME_DIR"] = str(Path(args.game_dir).expanduser().resolve())
    info = REGIONS[args.region]

    if PORTABLE_PYTHON:
        ensure_venv(False)
    if not in_venv():
        ensure_venv(args.reset_venv)
        env = dict(os.environ, UMAPS_LAUNCHER_STAGE2="1")
        rest = [a for a in sys.argv[1:] if a != "--reset-venv"]
        sys.exit(subprocess.call([str(VENV_PY), __file__, *rest], env=env))

    key, cert = ensure_cert(info["cert"])
    ensure_engines()
    setup_game(args.region, info, enable_redirect=not args.setup_only)
    if args.setup_only:
        step("Setup complete")
        say("  All components, engines, game assets and Hachimi redirect plugin are ready.")
        sys.exit(0)
    start(args.region, info, key, cert, args.reload, not (args.no_admin or args.reload), not args.no_browser)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        die(f"command failed with exit code {e.returncode}")
    except KeyboardInterrupt:
        pass
