import pyatspi
from conftest import (
    app_named,
    do_action,
    find,
    gsettings_get,
    wait_until,
    set_entry_text,
)


def iter_tree(node):
    yield node
    try:
        for child in node:
            yield from iter_tree(child)
    except Exception:
        pass


def has_action(node, name):
    try:
        action = node.queryAction()
        return any(action.getName(i) == name for i in range(action.nActions))
    except Exception:
        return False


def add_button(prefs):
    candidates = [
        n
        for n in iter_tree(prefs)
        if n.getRoleName() in ("button", "push button")
        and has_action(n, "click")
        and n.name in ("Add", "")
    ]
    assert len(candidates) == 1, (
        f"expected one Add button, got {[(n.getRoleName(), n.name) for n in candidates]}"
    )
    return candidates[0]


def find_toggle(prefs, name):
    for role in ("switch", "check box"):
        node = find(prefs, role, name)
        if node:
            candidates = [n for n in iter_tree(node) if has_action(n, "toggle")]
            return candidates[-1] if candidates else node
    return None


def test_shell_menu_exposes_quick_lofi():
    shell = app_named("gnome-shell")
    assert shell, "gnome-shell missing from AT-SPI tree"
    assert find(shell, "menu", "Quick Lofi"), "Quick Lofi menu missing from Shell tree"


def test_prefs_exposes_combo_and_tabs(prefs):
    assert find(prefs, "combo box", "Default radio")
    assert find(prefs, "page tab", "Radios")
    assert find(prefs, "page tab", "Player")
    assert find(prefs, "page tab", "Interface")


def test_prefs_widgets_are_showing(prefs):
    combo = find(prefs, "combo box", "Default radio")
    assert combo
    state = combo.getState()
    assert state.contains(pyatspi.STATE_VISIBLE)
    assert state.contains(pyatspi.STATE_SHOWING)
    ext = combo.queryComponent().getExtents(pyatspi.DESKTOP_COORDS)
    assert ext.width > 0 and ext.height > 0, ext


def test_switch_toggle_updates_setting(prefs):
    inner = find_toggle(prefs, "Play on Startup")
    assert inner, "startup toggle missing"
    assert inner.getState().contains(pyatspi.STATE_SENSITIVE)
    assert do_action(inner, "toggle")
    assert wait_until(lambda: gsettings_get("play-default-radio-on-startup") == "false")


def test_add_radio_with_name_and_source(prefs):
    before = gsettings_get("radios")
    set_entry_text(find(prefs, "text", "Name (optional)"), "Probe Radio")
    set_entry_text(find(prefs, "text", "Source"), "http://probe")
    assert do_action(add_button(prefs), "click")
    assert wait_until(lambda: gsettings_get("radios") != before)
    assert "Probe Radio" in gsettings_get("radios")


def test_invalid_name_shows_error_without_saving(prefs):
    before = gsettings_get("radios")
    set_entry_text(find(prefs, "text", "Name (optional)"), "x")
    set_entry_text(find(prefs, "text", "Source"), "http://probe-invalid")
    assert do_action(add_button(prefs), "click")
    assert wait_until(lambda: find(prefs, None, "Name must be at least 2 characters"))
    assert gsettings_get("radios") == before
