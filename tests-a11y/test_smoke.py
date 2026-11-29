from conftest import app_named


def test_a11y_desktop_exposes_both_surfaces():
    shell = app_named("gnome-shell")
    prefs = app_named("org.gnome.Shell.Extensions")
    assert shell, "gnome-shell missing from AT-SPI tree"
    assert prefs, "prefs application missing from AT-SPI tree"
