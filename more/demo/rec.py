"""Drive a real WezTerm window in a sandbox and record it to animated WebP.

Usage from a clip script:
    import rec
    t = rec.Take("demo-shell", home_setup=rec.stowed_home)
    t.start()
    t.type("glo"); t.key("\x05", "Ctrl+E|accept suggestion")
    t.finish(); rec.encode("demo-shell")
"""
import atexit, json, os, random, re, shutil, subprocess, sys, time
from pathlib import Path

KIT = Path(__file__).resolve().parent
RAW = KIT / "raw"                             # recordings, timing and frames; gitignored
REPO = KIT.parents[1]                         # more/demo -> repo root
REAL_HOME = Path.home()
SANDBOX = Path("/private/tmp/dotfiles-demo")  # throwaway, never the real checkout; no /tmp symlink so tools show ~
FAKE_HOME = SANDBOX / "home"
DATA = SANDBOX / "data"                       # own atuin/zoxide data, so real history never shows
WEZ_CONFIG = KIT / "demo-wezterm.lua"           # real config, window sized like the one Bishnu uses
SCREEN = os.environ.get("DEMO_SCREEN", "2")  # avfoundation index of the main display
SCALE = 2                                     # retina backing scale
OUT_W = 1800                                  # final webp width (px)
FPS = 20
BAND = 120                                    # strip under the window for key badges
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def sh(*args, **kw):
    return subprocess.run(args, check=True, capture_output=True, text=True, **kw).stdout


def wez(*args):
    return sh("wezterm", "cli", *args)


def sandbox_env():
    return {**os.environ, "HOME": str(FAKE_HOME), "XDG_DATA_HOME": str(DATA),
            "XDG_STATE_HOME": str(SANDBOX / "state"), "XDG_CACHE_HOME": str(REAL_HOME / ".cache"),
            "TMUX_TMPDIR": str(SANDBOX)}           # own tmux server, real sessions untouched


# ── home setups ──────────────────────────────────────────────────────────
def stowed_home(home):
    """~/dotfiles cloned and stowed, plugins in place: the machine after the hero clip."""
    repo = home / "dotfiles"
    sh("git", "clone", "-q", "-b", "main", str(REPO), str(repo))
    sh("git", "-C", str(repo), "remote", "set-url", "origin", "https://github.com/justbixh/dotfiles.git")
    for rel in ["zsh/.config/zsh/plugins", "tmux/.config/tmux/plugins"]:
        shutil.copytree(REAL_HOME / ".config" / rel.split("/.config/")[1], repo / rel, symlinks=True)
    # these exist on a real machine before stowing, so stow links files into them instead of
    # folding the whole dir into the repo (where herdr/claude runtime files would land)
    for d in [".claude", ".config/herdr"]:
        (home / d).mkdir(parents=True, exist_ok=True)
    subprocess.run(["stow", "fzf", "nvim", "starship", "tmux", "yazi", "wezterm", "git", "zsh", "claude", "herdr"],
                   cwd=repo, env=sandbox_env(), check=True, capture_output=True)
    # untracked bits a real machine has: git identity, lazygit state (no first-run popup), btop theme
    for rel in [".gitconfig.local", "Library/Application Support/lazygit/config.yml",
                "Library/Application Support/lazygit/state.yml", ".config/btop"]:
        src, dst = REAL_HOME / rel, home / rel
        if src.is_dir():
            shutil.copytree(src, dst)
        elif src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dst)
    atuin_cfg = REAL_HOME / ".config/atuin/config.toml"
    if atuin_cfg.exists():
        (home / ".config/atuin").mkdir(parents=True, exist_ok=True)
        shutil.copy(atuin_cfg, home / ".config/atuin/config.toml")


def claude_home(home):
    """claude runs with the real $HOME (its Keychain login is tied to it); edits auto-accepted."""
    (home / ".local.zshrc").write_text(
        f'claude() {{ HOME="{REAL_HOME}" command claude --permission-mode acceptEdits "$@" }}\n')


def tmux(*args):
    """Run tmux against the sandbox server."""
    r = subprocess.run(["tmux", *args], env=sandbox_env(), capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"tmux {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def seed_history(cmds, dirs=()):
    """Curated history for zsh, autosuggestions and atuin; zoxide knows `dirs`."""
    now = int(time.time())
    lines = [f": {now - (len(cmds) - i) * 1800}:{random.randint(0, 4)};{c}" for i, c in enumerate(cmds)]
    (FAKE_HOME / ".zsh_history").write_text("\n".join(lines) + "\n")
    env = sandbox_env()
    subprocess.run(["atuin", "import", "zsh"], env={**env, "HISTFILE": str(FAKE_HOME / ".zsh_history")},
                   check=True, capture_output=True)
    for d in dirs:
        for _ in range(3):
            subprocess.run(["zoxide", "add", str(d)], env=env, check=True)


class Take:
    def __init__(self, name, home_setup=None, cwd=None):
        self.name = name
        RAW.mkdir(exist_ok=True)
        self.raw = RAW / f"{name}.raw.mp4"
        self.marks = []                        # (t, hold, label) for the key overlay
        self.fast_ranges = []                  # (start, end) played at 2x
        if SANDBOX.exists():
            shutil.rmtree(SANDBOX)
        FAKE_HOME.mkdir(parents=True)
        (DATA / "nvim").parent.mkdir(parents=True)
        (DATA / "nvim").symlink_to(REAL_HOME / ".local/share/nvim")   # installed plugins, nothing downloads
        env = sandbox_env()
        (FAKE_HOME / ".zshenv").write_text(
            "".join(f'export {k}="{env[k]}"\n' for k in ["XDG_DATA_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME", "TMUX_TMPDIR"]))
        (FAKE_HOME / ".config").mkdir()           # like any real machine, so stow doesn't fold it
        if home_setup:
            home_setup(FAKE_HOME)
        self.gui = subprocess.Popen(
            ["wezterm", "--config-file", str(WEZ_CONFIG), "start", "--always-new-process",
             "--cwd", str(cwd or FAKE_HOME), "--",
             "env", f"HOME={FAKE_HOME}", "zsh", "-l"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        self.pane = self._wait_pane()
        time.sleep(1.5)                         # let gui-startup size and place the window
        # focused window = real bar cursor instead of the hollow unfocused block
        subprocess.run(["osascript", "-e", 'tell application "System Events" to set frontmost of '
                        f'(first process whose unix id is {self.gui.pid}) to true'], capture_output=True)
        time.sleep(0.6)
        if not (KIT / "winbounds").exists():
            sh("swiftc", "-O", str(KIT / "winbounds.swift"), "-o", str(KIT / "winbounds"))
        x, y, w, h = map(int, sh(str(KIT / "winbounds"), str(self.gui.pid)).split())
        self.crop = (w * SCALE, h * SCALE, x * SCALE, y * SCALE)
        self.ff = None

    def _wait_pane(self):
        # talk to this window's own socket; the default can point at a stale one
        sock = REAL_HOME / f".local/share/wezterm/gui-sock-{self.gui.pid}"
        for _ in range(100):
            if sock.exists():
                break
            time.sleep(0.1)
        os.environ["WEZTERM_UNIX_SOCKET"] = str(sock)
        for _ in range(100):
            try:
                panes = json.loads(wez("list", "--format", "json"))
                if panes:
                    return str(panes[-1]["pane_id"])
            except subprocess.CalledProcessError:
                pass
            time.sleep(0.1)
        sys.exit("wezterm never came up")

    # ── recording ──────────────────────────────────────────────────────
    def start(self):
        if os.environ.get("DRY"):              # rehearse without recording
            self.t0 = time.time()
            return
        w, h, x, y = self.crop
        prog = RAW / f"{self.name}.progress"
        prog.write_text("")
        self.ff = subprocess.Popen(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-progress", str(prog), "-stats_period", "0.1",
             "-f", "avfoundation", "-capture_cursor", "0", "-pixel_format", "bgr0", "-framerate", "30",
             "-i", f"{SCREEN}:none",
             "-vf", f"crop={w}:{h}:{x}:{y}", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "8",
             "-pix_fmt", "yuv444p", str(self.raw)],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
        atexit.register(self.ff.kill)            # a crashed script must not leave ffmpeg recording
        # t0 = wall clock of video time 0, so marks line up with frames
        deadline = time.time() + 15
        while True:
            if time.time() > deadline or self.ff.poll() is not None:
                sys.exit("ffmpeg never started capturing (Screen Recording permission? another capture running?)")
            m = re.findall(r"out_time_us=(\d+)", prog.read_text())
            if m and int(m[-1]) > 0:
                self.t0 = time.time() - int(m[-1]) / 1e6
                break
            time.sleep(0.05)
        time.sleep(0.5)

    def now(self):
        return time.time() - self.t0

    def fast(self, factor=2):
        """with t.fast(): ...  plays that stretch `factor` times faster."""
        take = self

        class _F:
            def __enter__(s):
                s.a = take.now()

            def __exit__(s, *exc):
                take.fast_ranges.append((s.a, take.now(), factor))
        return _F()

    def mark(self, label, hold=1.8):
        """label 'Ctrl+R|atuin history' -> key caps Ctrl, R and a description."""
        self.marks.append((self.now(), hold, label))

    def finish(self, tail=1.5, close=True):
        time.sleep(tail)
        if self.ff:
            self.ff.communicate(b"q")
        if close:
            subprocess.run(["wezterm", "cli", "kill-pane", "--pane-id", self.pane], capture_output=True)
        json.dump({"marks": self.marks, "fast": self.fast_ranges}, open(RAW / f"{self.name}.marks.json", "w"))
        print(f"raw: {self.raw}")

    # ── input ──────────────────────────────────────────────────────────
    def send(self, s):
        subprocess.run(["wezterm", "cli", "send-text", "--pane-id", self.pane, "--no-paste", s], check=True)

    def type(self, s, cps=20):
        for ch in s:
            self.send(ch)
            time.sleep(max(0.0, random.gauss(1 / cps, 0.25 / cps)))

    def enter(self, pause=0.25):
        time.sleep(pause)
        self.send("\r")

    def key(self, seq, label=None, hold=1.8):
        if label:
            self.mark(label, hold)
        self.send(seq)

    def text(self):
        return wez("get-text", "--pane-id", self.pane)

    def wait_for(self, pattern, timeout=60):
        rx = re.compile(pattern, re.M)
        end = time.time() + timeout
        while time.time() < end:
            if rx.search(self.text()):
                return
            time.sleep(0.15)
        raise TimeoutError(pattern)

    def wait_quiet(self, settle=0.8, timeout=60):
        """Wait until the screen stops changing for `settle` seconds."""
        last, since, end = None, time.time(), time.time() + timeout
        while time.time() < end:
            cur = self.text()
            if cur != last:
                last, since = cur, time.time()
            elif time.time() - since >= settle:
                return
            time.sleep(0.1)


# ── encoding ─────────────────────────────────────────────────────────────
BADGE_CSS = """html,body{margin:0;background:transparent}
.strip{width:%dpx;height:%dpx;display:flex;justify-content:center;align-items:center}
.b{display:flex;align-items:center;gap:14px;font:600 30px/1 "SF Mono",Menlo,monospace;color:#CBE0F0;background:rgba(10,14,18,.82);border:1.5px solid rgba(71,255,156,.45);border-radius:16px;padding:16px 22px;box-shadow:0 8px 24px rgba(0,0,0,.45)}
kbd{font:inherit;color:#011423;background:#47FF9C;border-radius:9px;padding:6px 12px}
.d{color:#8fb3cc;font-weight:500}"""


def frames_dir(out):
    return out.parent


def render_badge(label, out):
    keys, _, desc = label.partition("|")
    caps = "".join(f"<kbd>{k}</kbd>" for k in keys.split("+") if k)
    html = frames_dir(out) / "badge.html"
    html.write_text(f'<!doctype html><meta charset="utf-8"><style>{BADGE_CSS % (OUT_W, BAND)}</style>'
                    f'<div class="strip"><div class="b">{caps}<span class="d">{desc}</span></div></div>')
    sh(CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
       f"--window-size={OUT_W},{BAND}", f"--screenshot={out}", f"file://{html}")


def encode(name, q=90, out=None, kmax=40):
    """raw mp4 -> frames (+ key badges) -> animated webp in assets/, fast ranges at 2x."""
    raw, frames = RAW / f"{name}.raw.mp4", RAW / f"{name}-frames"
    meta = json.load(open(RAW / f"{name}.marks.json"))
    if frames.exists():
        shutil.rmtree(frames)
    frames.mkdir()
    # badges live in a band under the window, so they never cover terminal text
    pad = f",pad=iw:ih+{BAND}:0:0:color=0x191d1f" if meta["marks"] else ""   # opaque: alpha doubles the size
    inputs, chain, last = [], [f"[0]scale={OUT_W}:-2:flags=lanczos{pad}[v0]"], "v0"
    marks = [m for m in meta["marks"] if m[1] > 0.1]   # zero-length stretches get no badge
    for i, (t, hold, label) in enumerate(marks):
        if i + 1 < len(marks):                  # a new badge replaces the previous one
            hold = min(hold, marks[i + 1][0] - t)
        png = frames / f"badge{i}.png"
        render_badge(label, png)
        inputs += ["-i", str(png)]
        chain.append(f"[{last}][{i + 1}]overlay=0:H-h:enable='between(t,{t:.2f},{t + hold:.2f})'[v{i + 1}]")
        last = f"v{i + 1}"
    chain.append(f"[{last}]fps={FPS}[out]")
    sh("ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(raw), *inputs,
       "-filter_complex", ";".join(chain), "-map", "[out]", str(frames / "f%05d.png"))
    files = sorted(frames.glob("f*.png"))
    # sped-up ranges just drop frames
    def factor(i):
        return next((r[2] if len(r) > 2 else 2 for r in meta["fast"] if r[0] <= i / FPS < r[1]), 1)
    keep = [f for i, f in enumerate(files) if i % factor(i) == 0]
    out = out or REPO / "assets" / f"{name}.webp"
    # -exact: lossy frames otherwise alter the "unchanged" pixels and leave smears on later frames;
    # keyframes every kmax frames wipe any drift that remains
    keys = ["-kmin", str(max(1, kmax // 2)), "-kmax", str(kmax)] if kmax else []
    sh("img2webp", "-loop", "0", *keys, "-sharp_yuv", "-lossy", "-exact", "-q", str(q), "-m", "6", "-mixed",
       "-d", str(int(1000 / FPS)), *map(str, keep), "-o", str(out))
    print(f"{out} {out.stat().st_size / 1e6:.2f} MB, {len(keep)} frames")
    return out
