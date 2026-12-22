#!/usr/bin/python3
"""Keep GNOME portal bindings stable when lock-screen disables extensions.

Only patches the known integration code, never preferences or the app binary.
Rerun after a Superwhisper update; fail loudly if upstream changes this seam.
"""
from pathlib import Path
import sys

MARKER = "# omadebian: keep the portal key set stable across GNOME lock/unlock."
OLD_CHECK = """        if not (gnome() and self.shell):
            return rows
        try:
"""
NEW_CHECK = """        # omadebian: keep the portal key set stable across GNOME lock/unlock.
        if gnome():
            self._omadebian_shell_seen = (
                getattr(self, '_omadebian_shell_seen', False) or self.shell)
            if self._omadebian_shell_seen and not self.shell:
                return [row for row in rows if row is not cancel]
        if not (gnome() and self.shell):
            return rows
        try:
"""
OLD_ERROR = """        except GLib.Error:
            self.shell = False
            return rows
        return [row for row in rows if row is not cancel]
"""
NEW_ERROR = """        except GLib.Error:
            self.shell = False
            if getattr(self, '_omadebian_shell_seen', False):
                return [row for row in rows if row is not cancel]
            return rows
        return [row for row in rows if row is not cancel]
"""


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else (
        Path.home() / ".local/share/superwhisper/app/current/scripts/desktop_portal.py")
    path = path.resolve()
    source = path.read_text()
    if MARKER in source:
        print("Superwhisper portal: lock/unlock patch already applied")
        return
    if source.count(OLD_CHECK) != 1 or source.count(OLD_ERROR) != 1:
        raise SystemExit("Superwhisper portal changed upstream; not patching. Review required.")
    result = source.replace(OLD_CHECK, NEW_CHECK).replace(OLD_ERROR, NEW_ERROR)
    compile(result, str(path), "exec")
    backup = path.with_suffix(".py.omadebian-original")
    if backup.exists():
        raise SystemExit(f"Backup already exists: {backup}; inspect before patching.")
    backup.write_text(source)
    path.write_text(result)
    print(f"Superwhisper portal: lock/unlock patch applied; original: {backup}")


if __name__ == "__main__":
    main()
