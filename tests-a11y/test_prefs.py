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
    group = find(prefs, None, "Add a New Radio")
    assert group, "add group missing"
    unnamed = [n for n in iter_tree(group)
               if n.getRoleName() == "button" and not n.name and has_action(n, "click")]
    assert unnamed, "Add button missing"
    return unnamed[0]


def test_shell_menu_exposes_quick_lofi():
    shell = app_named("gnome-shell")
    assert find(shell, "menu", "Quick Lofi"), [a.name for a in shell]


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
    switch = find(prefs, "switch", "Play on Startup")
    assert switch, "startup switch missing"
    candidates = [
        n
        for n in iter_tree(switch)
        if n.getRoleName() == "switch" and has_action(n, "toggle")
    ]
    inner = candidates[-1] if candidates else switch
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

