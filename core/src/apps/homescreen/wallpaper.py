"""Built-in wallpapers (DK2 and xw1), chosen on the device.

The images live in the Rust part of the firmware (homescreen/wallpaper.rs). Only
a marker, b"XWP" and the wallpaper number, is stored as the homescreen.
"""

import storage.device as storage_device
import trezorui_api
from micropython import const
from trezor import translations, utils
from trezor.ui.layouts import confirm_homescreen, interact
from trezor.wire import ActionCancelled

# select_menu shows at most 6 entries: 5 wallpapers + "next page"
_PAGE = const(5)

# (Chinese, English), same order as WALLPAPERS in wallpaper.rs. Characters must
# be in the glyph tables, see dk2/zh/gen_cjk_font.py.
_NAMES = (
    ("雪竹独行", "Snowy Bamboo"),
    ("越来越有钱", "Getting Richer"),
    ("孤侠望月", "Lone Swordsman"),
    ("招财猫", "Lucky Cat"),
    ("黑金神龙", "Golden Dragon"),
    ("熔金石刻", "Molten Gold"),
    ("武财神", "God of Wealth"),
    ("墨玉貔貅", "Jade Pixiu"),
    ("剑望天城", "City of Gold"),
    ("梁", "Liang"),
)


def _is_zh() -> bool:
    return translations.get_language().startswith("zh")


def menu_title() -> str:
    return "壁纸" if _is_zh() else "Wallpaper"


async def choose_wallpaper() -> bool:
    """List, full-screen preview, confirm. Returns False if nothing was changed."""
    lang = 0 if _is_zh() else 1
    entries = [names[lang] for names in _NAMES]
    entries.append(("恢复默认", "Default")[lang])
    pages = (len(entries) + _PAGE - 1) // _PAGE

    page = 0
    while True:
        first = page * _PAGE
        items = [(name, 0) for name in entries[first : first + _PAGE]]
        shown = len(items)
        items.append((f">> {page + 1}/{pages}", 0))

        with trezorui_api.select_menu(items=items, current=0) as layout:
            choice = await interact(layout, None, raise_on_cancel=None)
        if not isinstance(choice, int):
            return False  # closed
        if choice >= shown:
            page = (page + 1) % pages
            continue

        index = first + choice
        # an empty image stands for the default homescreen
        image = b"XWP" + bytes([index + 1]) if index < len(_NAMES) else b""
        try:
            await confirm_homescreen(image)
        except ActionCancelled:
            continue  # back to the list

        storage_device.set_homescreen(image)
        utils.notify_send(utils.NOTIFY_SETTING_CHANGE)
        return True
