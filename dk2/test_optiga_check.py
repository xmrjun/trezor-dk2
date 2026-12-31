"""Host-side checks for the on-device page. No hardware or keys required."""

import asyncio
import runpy
import struct
import sys
import unittest
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock, patch

CORE = Path(__file__).resolve().parents[1] / "core"
APP = CORE / "src/apps/homescreen/optiga_check.py"
PLAIN = 1 << 20
SHIELDED = 2 << 20
VERIFIED = 1 << 22
FAILED = 2 << 22
UNAVAILABLE = 3 << 22
DENIED = 1 << 25


class TestOptigaCheck(unittest.TestCase):
    def setUp(self) -> None:
        self.read = Mock()
        self.bind = Mock(return_value=True)
        self.unlocked = True
        self.pages = []
        self.actions = []
        self.confirmations = []
        confirmed = object()

        def confirm(**kwargs: Any) -> nullcontext[object]:
            self.actions.append(kwargs)
            return nullcontext(object())

        def page(**kwargs: Any) -> nullcontext[object]:
            self.pages.append(kwargs["items"])
            return nullcontext(object())

        async def interact(
            layout: object, br_name: str | None, raise_on_cancel: object
        ) -> object:
            self.assertIsNone(br_name)
            self.assertIsNone(raise_on_cancel)
            if self.confirmations and self.confirmations.pop(0):
                return confirmed
            return None

        modules = {
            "trezorui_api": SimpleNamespace(
                show_info_with_cancel=page, confirm_properties=page, confirm_action=confirm
            ),
            "trezor": SimpleNamespace(
                config=SimpleNamespace(is_unlocked=lambda: self.unlocked, has_pin=lambda: True),
                translations=SimpleNamespace(get_language=lambda: "zh-CN"),
            ),
            "trezor.crypto": SimpleNamespace(
                optiga=SimpleNamespace(self_check=self.read, bind_device=self.bind)
            ),
            "trezor.ui.layouts": SimpleNamespace(CONFIRMED=confirmed, interact=interact),
        }
        with patch.dict(sys.modules, modules):
            self.app = runpy.run_path(str(APP))

    def show(self, status: int) -> list[str]:
        self.read.return_value = (status, 0, 0, b"")
        asyncio.run(self.app["show_check"]("安全芯片自检"))
        self.read.assert_called_once_with(False)
        return [value for _, value, _ in self.pages[0]]

    def test_locked_wallet(self) -> None:
        self.unlocked = False
        asyncio.run(self.app["show_check"]("安全芯片自检"))
        self.read.assert_not_called()
        self.assertFalse(self.pages)

    def test_protected_session_with_changeable_binding(self) -> None:
        values = self.show(SHIELDED | VERIFIED | 0x77771)
        self.assertEqual(values[:4], ["加密", "验证通过", "未锁定", "未全部锁定"])

    def test_locked_binding_and_all_operational(self) -> None:
        values = self.show(SHIELDED | VERIFIED | DENIED | 0x77777)
        self.assertEqual(values[2:4], ["已锁定，不可更改", "5/5 通过"])

    def test_ambiguous_access_is_not_locked(self) -> None:
        values = self.show(PLAIN | FAILED | 0x77777)
        self.assertEqual(values[:3], ["明文", "验证失败", "运行中，权限待确认"])

    def test_unreadable_metadata(self) -> None:
        values = self.show(PLAIN | UNAVAILABLE | 0x70777)
        self.assertEqual(values[1], "密钥读取失败")
        self.assertEqual(values[3], "未知")
        self.assertEqual(values[6], "未知")

    def test_failed_status_read(self) -> None:
        self.assertEqual(self.show(0), ["读取失败"])

    def test_no_retry_in_plain_mode(self) -> None:
        self.assertEqual(self.show(PLAIN | 0x11111)[:2], ["明文", "未验证"])

    def test_english(self) -> None:
        rows = self.app["_check_rows"](SHIELDED | VERIFIED | 0x77771, False)
        self.assertEqual([r[1] for r in rows[:2]], ["Shielded", "Verified"])

    def test_xw1_passive_and_cancel(self) -> None:
        self.read.return_value = (PLAIN | (1 << 26) | 1, 0, 1 << 24, b"")
        self.confirmations = [True, False]
        asyncio.run(self.app["show_check"]("安全芯片自检"))
        self.read.assert_called_once_with(False)
        self.assertTrue(self.actions[0]["hold"])
        self.assertEqual(self.pages[0][6][1], "未知")
        self.assertEqual(self.pages[0][8][1], "? / ? B")

    def test_xw1_example_is_not_device_pairing(self) -> None:
        details = 0x122 | (65 << 9) | (65 << 18) | (3 << 27)
        self.read.side_effect = [
            (PLAIN | (1 << 26) | 1, details, 1 << 24, b""),
            (PLAIN | FAILED | 1, details, (1 << 24) | (9 << 16) | 0x107, b""),
        ]
        self.confirmations = [True, True]
        asyncio.run(self.app["show_check"]("安全芯片自检"))
        self.assertEqual([c.args for c in self.read.call_args_list], [(False,), (True,)])
        values = [r[1] for r in self.pages[1]]
        self.assertEqual(values[:2], ["明文", "验证失败"])
        self.assertEqual(values[4:6], ["连接验证失败", "加密读取通过"])
        self.assertEqual(values[6:10], ["需 E140 加密", "配对密钥 0x22", "64 / 64 B", "9"])

    def test_probe_blocked_or_restore_failed(self) -> None:
        self.read.return_value = (PLAIN | 1, 0, (1 << 24) | (20 << 16), b"")
        asyncio.run(self.app["show_check"]("安全芯片自检"))
        self.read.assert_called_once_with(False)
        self.assertEqual(self.pages[0][1][1], "请稍后再试")
        self.assertEqual(self.app["_check_rows"](4 << 22, True)[0][1], "请重新启动")

    def test_different_error_stages(self) -> None:
        code = self.app["_test_result"]
        for zh in (False, True):
            labels = {code(i, zh) for i in (0, 1, 2, 3, 4, 5, 6, 7, 18, 19, 21, 24)}
            self.assertEqual(len(labels), 12)
        row = self.app["_detail_rows"](0x100 | (1 << 9) | (1 << 27), 0, False)
        self.assertEqual([r[1] for r in row[2:5]], ["Always", "0x00", "0 / ? B"])

    def test_rules(self) -> None:
        show = self.app["_rules_rows"]
        data = bytes.fromhex("bb010720e140fd23f1d001ff010000").ljust(48, b"\x00")
        self.assertEqual([r[1] for r in show(data, True)],
                         ["BB / 01", "20e140fd23f1", "d0", "ff", "00", "-"])
        self.assertEqual(show(bytes(48), True), [])
        self.assertEqual(show(bytes([187, 1, 47]) + bytes(45), True), [])

    def test_local_pairing(self) -> None:
        self.read.return_value = (PLAIN | (1 << 27) | 1, 0, 0, b"")
        pm = SimpleNamespace(is_usb_connected=Mock(return_value=False))
        with patch.dict(sys.modules, {"trezorio": SimpleNamespace(pm=pm)}):
            for choices in ([False], [True, False], [True, True]):
                self.confirmations = choices
                asyncio.run(self.app["show_check"]("E140"))
                self.bind.assert_not_called()
            self.assertTrue(self.actions[-1]["hold"])
            pm.is_usb_connected.return_value = True
            self.confirmations = [True, True]
            self.read.side_effect = [
                self.read.return_value,
                (SHIELDED | VERIFIED | 1, 0, 0, b""),
            ]
            asyncio.run(self.app["show_check"]("E140"))
            self.bind.assert_called_once_with()
            self.assertEqual(self.pages[-1][0][1], "加密")

    def test_glyphs(self) -> None:
        text = APP.read_text() + "安全芯片自检"
        needed = {ord(c) for c in text if ord(c) >= 128}
        fonts = list((CORE / "embed/rust/src/ui/display/cjk").glob("*.bin"))
        self.assertTrue(fonts)
        for font in fonts:
            data = font.read_bytes()
            self.assertEqual(data[:4], b"CJK2")
            size = struct.unpack_from("<H", data, 4)[0]
            # after the header and the code table, see cjk.rs
            present = set(struct.unpack_from(f"<{size}H", data, 8 + 2048))
            self.assertFalse(needed - present, font.name)


if __name__ == "__main__":
    unittest.main()
