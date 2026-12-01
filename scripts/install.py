"""Install vault resources without replacing files owned by the user."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "obsidian-mcp@2.0.1"


def install_file(dest, content):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as staged:
        tmp = Path(staged.name)
        try:
            staged.write(content)
            staged.flush()
            os.link(tmp, dest)
        except FileExistsError:
            if dest.is_symlink() or not dest.is_file() or dest.read_bytes() != content:
                print(f"Preserved existing file: {dest}")
        finally:
            tmp.unlink(missing_ok=True)


def install(path):
    if not path.strip():
        raise SystemExit("A vault directory is required.")
    vault = Path(path).expanduser().resolve()
    if any(char in str(vault) for char in '`"$\\\n\r'):
        raise SystemExit("Vault path cannot be quoted safely in the installed shell examples.")
    os.umask(0o077)
    for folder in ("+Inbox", "Areas/Work/Projects", "Areas/Work/Meetings",
                   "Areas/Work/Session-Logs", "Areas/Personal", "Areas/Health",
                   "Calendar/Daily", "Calendar/Weekly", "Calendar/Monthly",
                   "System/Templates", "System/Dashboards", "System/Scripts"):
        dest = vault / folder
        if dest.resolve() != dest:
            raise SystemExit(f"Refusing redirected vault directory: {dest}")
        dest.mkdir(parents=True, exist_ok=True)
    engine = ROOT / "scripts/memory.py"
    install_file(vault / "System/Scripts/memory.py", engine.read_bytes())
    subprocess.run([sys.executable, str(engine), "--vault", str(vault), "init"], check=True)
    commands = Path.home() / ".claude/commands"
    for src in [ROOT / "vault-template/CLAUDE.md", *sorted((ROOT / "commands").glob("*.md"))]:
        dest = vault / src.name if src.name == "CLAUDE.md" else commands / src.name
        install_file(dest, src.read_text(encoding="utf-8").replace("VAULT_PATH", str(vault)).encode())
    if not (vault / ".obsidian").is_dir():
        print("Open this directory as a vault in Obsidian before connecting the MCP client.")
    args = ["claude", "mcp", "add", "--scope", "user", "obsidian", "--", "npx", "-y",
            PACKAGE, "serve", "--vault", f"notes={vault}"]
    if not shutil.which("claude"):
        import shlex
        print("After installing Claude Code, register the vault with", shlex.join(args))
    elif subprocess.run(["claude", "mcp", "get", "obsidian"], capture_output=True).returncode == 0:
        print("Preserved existing obsidian MCP registration.")
    else:
        subprocess.run(args, check=True)


if __name__ == "__main__":
    install(sys.argv[1])
