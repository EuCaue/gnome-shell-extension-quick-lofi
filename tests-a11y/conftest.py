import os
import subprocess
import time

import pyatspi
import pytest

UUID = os.environ["QL_UUID"]
SCHEMA_DIR = os.environ["QL_SCHEMA_DIR"]


def wait_until(predicate, timeout=10, interval=0.2):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = predicate()
        if result:
            return result
        time.sleep(interval)
    return predicate()


def app_named(name):
    return wait_until(
        lambda: next(
            (a for a in pyatspi.Registry.getDesktop(0) if a and a.name == name), None
        )
    )


def find(node, role=None, name=None):
    try:
        if (role is None or node.getRoleName() == role) and (
            name is None or node.name == name
        ):
            return node
    except Exception:
        return None
    try:
        for child in node:
            hit = find(child, role, name)
            if hit:
                return hit
    except Exception:
        pass
    return None


def do_action(node, name):
    action = node.queryAction()
    for i in range(action.nActions):
        if action.getName(i) == name:
            action.doAction(i)
            return True
    return False


def set_entry_text(node, text):
    assert node, "text node not found"
    node.queryEditableText().setTextContents(text)
    assert node.queryText().getText(0, -1) == text


def gsettings_get(key):
    return subprocess.run(
        [
            "gsettings",
            "--schemadir",
            SCHEMA_DIR,
            "get",
            "org.gnome.shell.extensions.quick-lofi",
            key,
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


@pytest.fixture(scope="session")
def prefs():
    app = app_named("org.gnome.Shell.Extensions")
    assert app, "prefs application not in AT-SPI tree"
    return wait_until(lambda: find(app, "frame", "Quick Lofi"))
