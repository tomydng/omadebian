#!/usr/bin/python3
"""Exercise the installed portal's real effective() without a desktop dialog."""
import ast
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

PATH = Path(sys.argv.pop(1)) if len(sys.argv) > 1 else (
    Path.home() / ".local/share/superwhisper/app/current/scripts/desktop_portal.py")
TREE = ast.parse(PATH.read_text())
METHOD = next(
    method for cls in TREE.body if isinstance(cls, ast.ClassDef)
    for method in cls.body if isinstance(method, ast.FunctionDef)
    and method.name == "effective")


class PortalBindings(unittest.TestCase):
    def setUp(self):
        self.is_gnome = True
        self.bus_fails = False

        def call(*_args):
            if self.bus_fails:
                raise RuntimeError("extension is disappearing")
            return True

        ns = {
            "gnome": lambda: self.is_gnome,
            "GLib": SimpleNamespace(
                Variant=lambda *args: args, VariantType=lambda *args: args,
                Error=RuntimeError),
            "Gio": SimpleNamespace(DBusCallFlags=SimpleNamespace(NO_AUTO_START=0)),
            "bus": SimpleNamespace(call_sync=call),
            "HOLD_NAME": "test", "HOLD_PATH": "/test", "HOLD_INTERFACE": "test",
        }
        exec(compile(ast.Module(body=[METHOD], type_ignores=[]), str(PATH), "exec"), ns)
        self.effective = ns["effective"]
        self.obj = SimpleNamespace(shell=True)
        self.rows = [
            {"id": "toggle", "trigger": "F9"},
            {"id": "hold", "trigger": "F8"},
            {"id": "cancel", "trigger": "Shift+Escape", "while_recording": "Escape"},
        ]

    def test_lock_unlock_keeps_portal_keys_identical(self):
        before = self.effective(self.obj, self.rows)
        self.obj.shell = False
        self.assertEqual(before, self.effective(self.obj, self.rows))
        self.obj.shell = True
        self.assertEqual(before, self.effective(self.obj, self.rows))

    def test_extension_disappearing_during_set_cancel(self):
        before = self.effective(self.obj, self.rows)
        self.bus_fails = True
        self.assertEqual(before, self.effective(self.obj, self.rows))

    def test_never_available_extension_keeps_original_fallback(self):
        self.obj.shell = False
        self.assertEqual(self.rows, self.effective(self.obj, self.rows))

    def test_other_desktops_unchanged(self):
        self.is_gnome = False
        self.assertEqual(self.rows, self.effective(self.obj, self.rows))


if __name__ == "__main__":
    unittest.main()
