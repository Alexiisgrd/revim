#!/usr/bin/env python3
"""Tests of install.sh, each in a home folder of its own.

    tests/test_install.py [name...]

VIMS: the vims to test, separated by spaces (default: vim).
REVIM_SOURCE: where the plugins come from (default: GitHub).
The script goes through a real terminal, as `cat install.sh | bash`.
"""
import os, pty, re, select, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "content")]
from plugins import PLUGINS
SCRIPT = ROOT / "dist/install.sh"
VIMS = os.environ.get("VIMS", "vim").split()
ALL = list(PLUGINS)
TAG = "\" >>> revim >>>"

class Home:
    def __init__(s, vim):
        s.dir = Path(tempfile.mkdtemp(prefix="revim-test-")).resolve(); s.vim = vim; s.out = ""
        s.env = {k: v for k, v in os.environ.items() if k not in ("XDG_CONFIG_HOME", "MYVIMRC", "VIMINIT")}
        s.env.update(HOME=str(s.dir), REVIM_VIM=vim, TERM="xterm", LANG="C", LC_ALL="C", GIT_CONFIG_GLOBAL="/dev/null")
    def write(s, f, t):
        p = s.dir / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t)
    def read(s, f): return (s.dir / f).read_text()
    def plugin(s, d, n="foo"):          # a plugin the user already has
        s.write(f"{d}/{n}/plugin/{n}.vim", f"let g:loaded_{n} = 1\ncommand! Cmd{n} echo 1\n")
    def run(s, args="", answers=(), ok=True, env={}):
        """Runs the installer in a terminal, and answers its questions."""
        pid, fd = pty.fork()
        if pid == 0:
            os.chdir(s.dir)
            os.execvpe("bash", ["bash", "-c", f"cat '{SCRIPT}' | bash -s -- {args}"], {**s.env, **env})
        import fcntl, struct, termios
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 100, 0, 0))
        buf = b""; todo = list(answers); seen = 0; end = time.time() + 120
        while time.time() < end:
            if select.select([fd], [], [], .2)[0]:
                try: d = os.read(fd, 65536)
                except OSError: break
                if not d: break
                buf += d
            n = len(re.findall(rb"(?:Your choice|Votre choix) \[\d\] ", buf))
            if n > seen:
                seen = n
                assert todo, "a question too many:\n" + buf.decode()[-800:]
                os.write(fd, todo.pop(0).encode() + b"\n")
        code = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
        s.out = buf.decode(); assert buf.isascii(), "not ASCII"
        assert (code == 0) == ok, f"exit {code}\n{s.out[-1500:]}"
        assert not todo, f"questions not asked: {todo}\n{s.out[-800:]}"
        return s
    def loads(s, names, extra=()):
        """Starts Vim with this home: the commands exist, nothing complains."""
        rc = next((s.dir / f for f in (".vimrc", ".vim/vimrc", ".config/vim/vimrc") if (s.dir / f).exists()), None)
        cmds = [PLUGINS[n]["cmd"] for n in names] + list(extra)
        s.write("check.vim", "redir! > " + str(s.dir / "check.txt") + "\n" + "".join(f"silent echo '{c}' exists('{c}')\n" for c in cmds) + "silent messages\nsilent echo 'COLOR' get(g:, 'colors_name', '')\nredir END\nqa!\n")
        # a real start, in a terminal, with the vimrc Vim finds by itself
        pid, fd = pty.fork()
        if pid == 0:
            os.chdir(s.dir); os.execvpe(s.vim, [s.vim, "-c", "source check.vim"], s.env)
        scr = b""; end = time.time() + 20
        while time.time() < end:
            if select.select([fd], [], [], .3)[0]:
                try: d = os.read(fd, 65536)
                except OSError: break
                if not d: break
                scr += d
                if b"Press ENTER" in scr[-400:]: os.write(fd, b"\r"); scr += b"."*400
        else:
            os.kill(pid, 9); raise AssertionError("Vim did not stop:\n" + scr.decode(errors="replace")[-600:])
        os.waitpid(pid, 0)
        t = s.read("check.txt")
        for c in cmds: assert re.search(rf"^{re.escape(c)} 2$", t, re.M), f"{c} missing\n{t}\n{rc and rc.read_text()}"
        assert not re.search(r"\bE\d+:|Error detected", t + scr.decode(errors="replace")), t + scr.decode(errors="replace")[-800:]
        return t
    def backups(s): return sorted(s.dir.glob(".vim-backup-*"))

T = {}
def test(f): T[f.__name__] = f; return f
def eq(a, b): assert a == b, f"{a!r} != {b!r}"

@test
def nothing_yet(h):
    "No Vim files at all: Pathogen is suggested, no question on what to keep."
    h.run(answers=[""]); assert "No plugin manager found" in h.out and "Pathogen (suggested)" in h.out
    t = h.loads(ALL); assert re.search("COLOR .*coolor|COLOR .*tokyo", t), t
    eq(len(h.backups()), 0); assert (h.dir / ".vim/bundle/vim-tuner/doc/tags").exists()
    before = h.read(".vimrc"); h.run(answers=["", ""]); eq(h.read(".vimrc"), before); eq(len(h.backups()), 0)
    assert "already had them all" in h.out

@test
def native(h):
    h.run("--manager native"); t = h.loads(ALL); assert re.search("COLOR .*coolor|COLOR .*tokyo", t), t

@test
def fresh_plug(h): h.run("--manager plug --yes"); h.loads(ALL)
@test
def fresh_vundle(h): h.run("--manager vundle --yes"); h.loads(ALL)

@test
def fresh_minpac(h):
    if h.old: return "not on this Vim"
    h.run("--manager minpac --yes"); h.loads(ALL)
@test
def fresh_dein(h):
    if h.old: return "not on this Vim"
    h.run("--manager dein --yes"); h.loads(ALL)

@test
def old_vim_menu(h):
    "minpac and dein are only offered where they work."
    h.run(answers=["1"]); eq("minpac" in h.out, not h.old); eq("dein.vim" in h.out, not h.old)

PATHO = "\" mine\nexecute pathogen#infect()\nsyntax on\nset tabstop=3\n"
def patho(h):
    subprocess.run(["curl", "-fsSL", "--retry", "5", "--create-dirs", "-o", h.dir / ".vim/autoload/pathogen.vim", "https://raw.githubusercontent.com/tpope/vim-pathogen/master/autoload/pathogen.vim"], check=True)
    h.write(".vimrc", PATHO); h.plugin(".vim/bundle")
@test
def pathogen_keep(h):
    patho(h); h.run(answers=["", ""]); assert "found: Pathogen" in h.out
    eq(h.read(".vimrc"), PATHO); h.loads(ALL, [":Cmdfoo"]); eq(len(h.backups()), 0)
@test
def pathogen_config(h):
    patho(h); h.run(answers=["1", "2"]); h.loads(ALL, [":Cmdfoo"])
    assert "tabstop=3" not in h.read(".vimrc"); eq((h.backups()[0] / ".vimrc").read_text(), PATHO)
@test
def pathogen_all(h):
    patho(h); h.run(answers=["1", "3"]); h.loads(ALL); b = h.backups()[0]
    assert not (h.dir / ".vim/bundle/foo").exists() and (b / ".vim/bundle/foo").exists(); eq((b / ".vimrc").read_text(), PATHO)

PLUG = "set nocompatible\n\" call plug#end()\ncall plug#begin('~/.vim/mine')\nPlug 'x/foo'\ncall plug#end()\nset tabstop=3\n"
def plug(h):
    subprocess.run(["curl", "-fsSL", "--retry", "5", "--create-dirs", "-o", h.dir / ".vim/autoload/plug.vim", "https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim"], check=True)
    h.write(".vimrc", PLUG); h.plugin(".vim/mine")
@test
def plug_keep(h):
    plug(h); h.run(answers=["", ""]); t = h.read(".vimrc"); assert "found: vim-plug" in h.out
    assert t.index("x/foo") < t.index(TAG) < t.index("\ncall plug#end()"); assert "tabstop=3" in t
    h.loads(ALL, [":Cmdfoo"]); assert (h.dir / ".vim/mine/vim-tuner").exists(); eq((h.backups()[0] / ".vimrc").read_text(), PLUG)
    h.run(answers=["", ""]); eq(h.read(".vimrc"), t)
@test
def plug_config(h):
    plug(h); h.run(answers=["", "2"]); t = h.read(".vimrc"); assert "x/foo" in t and "tabstop" not in t; h.loads(ALL, [":Cmdfoo"])
@test
def plug_one(h):
    plug(h); h.run("vim-tick-talk", ["", ""]); h.loads(["vim-tick-talk"], [":Cmdfoo"]); assert "vim-tuner" not in h.read(".vimrc")

@test
def vundle_keep(h):
    subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/VundleVim/Vundle.vim", h.dir / ".vim/bundle/Vundle.vim"], check=True)
    h.write(".vimrc", "filetype off\nset rtp+=~/.vim/bundle/Vundle.vim\ncall vundle#begin()\nPlugin 'VundleVim/Vundle.vim'\nPlugin 'x/foo'\ncall vundle#end()\nfiletype plugin indent on\nset tabstop=3\n")
    h.plugin(".vim/bundle"); h.run(answers=["", ""]); assert "found: Vundle" in h.out; h.loads(ALL, [":Cmdfoo"])
    h.run("--mode config --yes"); assert "x/foo" in h.read(".vimrc") and "tabstop" not in h.read(".vimrc"); h.loads(ALL, [":Cmdfoo"])

@test
def minpac_function(h):
    "minpac inside a function, with a line that continues."
    if h.old: return "not on this Vim"
    subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/k-takata/minpac", h.dir / ".vim/pack/minpac/opt/minpac"], check=True)
    h.write(".vimrc", "function! PackInit() abort\n  packadd minpac\n  call minpac#init({\n    \\ 'verbose': 1})\n  call minpac#add('x/foo')\nendfunction\nset tabstop=3\n"); h.plugin(".vim/pack/minpac/start")
    h.run(answers=["", ""]); t = h.read(".vimrc"); assert t.index("verbose") < t.index(TAG) < t.index("x/foo"); h.loads(ALL, [":Cmdfoo", "*PackInit"][:1])
    h.run("--mode config --yes"); t = h.read(".vimrc"); assert "endfunction" in t and "function! PackInit" in t, t; h.loads(ALL, [":Cmdfoo"])

@test
def dein_keep(h):
    "dein as its README sets it, with the folder in a variable."
    if h.old: return "not on this Vim"
    subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/Shougo/dein.vim", h.dir / ".cache/dein/repos/github.com/Shougo/dein.vim"], check=True)
    h.write(".vimrc", "set nocompatible\nlet s:dein_base = '~/.cache/dein/'\nlet s:dein_src = '~/.cache/dein/repos/github.com/Shougo/dein.vim'\nexecute 'set runtimepath+=' .. s:dein_src\ncall dein#begin(s:dein_base)\ncall dein#add(s:dein_src)\ncall dein#add('x/foo')\ncall dein#end()\nfiletype indent plugin on\nset tabstop=3\n")
    h.plugin(".cache/dein/repos/github.com/x"); h.run(answers=["", ""]); assert "found: dein.vim" in h.out; h.loads(ALL, [":Cmdfoo"])
    h.run("--mode config --yes"); assert "tabstop" not in h.read(".vimrc"); h.loads(ALL, [":Cmdfoo"])

@test
def native_keep(h):
    h.write(".vimrc", "set tabstop=3\n"); h.plugin(".vim/pack/me/start"); h.run(answers=["", ""]); assert "found: Vim packages" in h.out
    eq(h.read(".vimrc"), "set tabstop=3\n"); h.loads(ALL, [":Cmdfoo"]); eq(len(h.backups()), 0)

@test
def linked_vimrc(h):
    "A vimrc that is a link (dotfiles) stays a link; replaced, its target is safe."
    h.write("dotfiles/vimrc", "set tabstop=3\n"); (h.dir / ".vimrc").symlink_to(h.dir / "dotfiles/vimrc")
    h.run("vim-tuner --manager pathogen --yes"); assert (h.dir / ".vimrc").is_symlink() and "pathogen#infect" in h.read("dotfiles/vimrc")
    old = h.read("dotfiles/vimrc"); h.run("vim-tuner --manager pathogen --mode all --yes"); assert not (h.dir / ".vimrc").is_symlink(); eq(h.read("dotfiles/vimrc"), old); h.loads(["vim-tuner"])

@test
def vimrc_in_vim_folder(h):
    h.write(".vim/vimrc", "set tabstop=3\n"); h.run("--manager native --mode all --yes"); assert (h.dir / ".vim/vimrc").exists() and not (h.dir / ".vimrc").exists()
    eq((h.backups()[0] / ".vim/vimrc").read_text(), "set tabstop=3\n"); h.loads(ALL)

@test
def failed_download(h):
    "Nothing changes when a download fails."
    h.write(".vimrc", "set tabstop=3\n"); h.write(".vim/keep", "x")
    h.run("--mode all --yes --manager native", ok=False, env={"REVIM_SOURCE": "file:///nowhere"})
    eq(sorted(p.name for p in h.dir.iterdir()), [".vim", ".vimrc"]); eq(h.read(".vimrc"), "set tabstop=3\n"); eq([p.name for p in (h.dir / ".vim").iterdir()], ["keep"])

@test
def without_git(h):
    "Archives instead of git."
    bin = h.dir / "bin"; bin.mkdir()
    for c in "bash cat grep sed awk cut head tail tr ls sleep mktemp mkdir rm mv cp cmp date dirname uname curl tar gzip stty xcode-select".split():
        if shutil.which(c): (bin / c).symlink_to(shutil.which(c))
    h.run("vim-tick-talk --yes", env={"PATH": str(bin), "REVIM_VIM": shutil.which(h.vim), "REVIM_SOURCE": "https://github.com/Alexiisgrd"})
    h.loads(["vim-tick-talk"])

@test
def french_and_errors(h):
    h.run("--help"); assert "--manager" in h.out
    h.run("vim-nope", ok=False); assert "no ReVim plugin" in h.out
    h.run("vim-tuner --lang fr", ["1"]); assert "Termine." in h.out; h.loads(["vim-tuner"])

def one(job):
    name, vim = job; h = Home(vim)
    v = subprocess.run([vim, "--version"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout
    h.old = "IMproved 8.0" in v and not re.search(r"patches: 1-\d{2,}", v); t0 = time.time()
    try: r = T[name](h) or "ok"
    except Exception as e: r = f"FAILED {type(e).__name__}: {e}"
    finally: shutil.rmtree(h.dir, ignore_errors=True)
    return f"{'8.0' if h.old else Path(vim).name:5} {name:22} {time.time()-t0:5.1f}s  {r}", r.startswith("FAILED")

if __name__ == "__main__":
    jobs = [(n, v) for v in VIMS for n in (sys.argv[1:] or T)]
    with ThreadPoolExecutor(int(os.environ.get("JOBS", 6))) as ex: res = list(ex.map(one, jobs))
    print("\n".join(r for r, _ in res)); bad = sum(b for _, b in res)
    print(f"{len(res) - bad} passed, {bad} failed"); sys.exit(bool(bad))
