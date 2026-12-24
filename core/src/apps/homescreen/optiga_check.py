"""On-device DK2 and xw1 diagnostics. Local confirmation only for migration."""

from typing import TYPE_CHECKING

import trezorui_api
from trezor import config, translations
from trezor.crypto import optiga
from trezor.ui.layouts import CONFIRMED, interact

if TYPE_CHECKING:
    from trezorui_api import StrPropertyType


def _rules_rows(data: bytes, zh: bool) -> list["StrPropertyType"]:
    if len(data) != 48 or not data[0]:
        return []
    rows: list[StrPropertyType] = [
        ("MCU RDP / E140 LcsO", "%02X / %02X" % (data[0], data[1]), False)
    ]
    labels = (
        "E140 D0 写入" if zh else "E140 D0 Change",
        "E140 D1 读取" if zh else "E140 D1 Read",
        "E140 D3 使用" if zh else "E140 D3 Execute",
        "E140 D8 更新" if zh else "E140 D8 Update",
    )
    pos = 2
    for label in labels:
        if pos >= len(data):
            return []
        n = data[pos]
        pos += 1
        if pos + n > len(data):
            return []
        if not n:
            rows.append((label, "-", False))
        for j in range(0, n, 6):
            value = data[pos + j : pos + min(j + 6, n)].hex()
            rows.append((label if not j else label + " +", value, False))
        pos += n
    return rows


def _test_result(code: int, zh: bool) -> str:
    labels = {
        0: "未测试" if zh else "Not tested",
        1: "加密读取通过" if zh else "Protected read OK",
        2: "密钥读取失败" if zh else "Key unavailable",
        3: "芯片重启失败" if zh else "Reset failed",
        4: "未建立加密连接" if zh else "Channel missing",
        5: "加密打开失败" if zh else "Protected open failed",
        6: "加密读取失败" if zh else "Protected read failed",
        7: "连接验证失败" if zh else "Finished not verified",
        17: "I2C 打开失败" if zh else "I2C open failed",
        18: "I2C 发送失败" if zh else "I2C send failed",
        19: "I2C 读取失败" if zh else "I2C read failed",
        20: "芯片正使用中" if zh else "Chip busy",
        21: "等待时间过长" if zh else "Timeout",
        23: "CRC 错误" if zh else "CRC error",
        24: "连接返回异常" if zh else "Unexpected response",
    }
    return labels.get(code, ("错误 " if zh else "Error ") + str(code))


def _detail_rows(details: int, results: int, zh: bool) -> list["StrPropertyType"]:
    unknown = "未知" if zh else "Unknown"
    kind = details & 511
    used = (details >> 9) & 511
    capacity = (details >> 18) & 511
    access = {
        1: "允许" if zh else "Always",
        2: "不允许" if zh else "Never",
        3: "需 E140 加密" if zh else "Needs E140 channel",
        4: "其他条件" if zh else "Other conditions",
    }.get((details >> 27) & 7, unknown)
    label = unknown
    if kind == 0x122:
        label = "配对密钥 0x22" if zh else "Binding 0x22"
    elif kind:
        label = "0x%02X" % (kind & 255)
    length = str(used - 1) if used else "?"
    length += " / " + (str(capacity - 1) if capacity else "?") + " B"
    return [
        ("MCU 密钥测试" if zh else "Device key", _test_result(results & 255, zh), False),
        (
            "公开测试密钥" if zh else "Public example key",
            _test_result((results >> 8) & 255, zh),
            False,
        ),
        ("E140 写入条件" if zh else "E140 change rule", access, False),
        ("E140 数据类型" if zh else "E140 type", label, False),
        ("已用 / 最大" if zh else "Used / max", length, False),
        ("安全事件计数" if zh else "SEC", str((results >> 16) & 255), False),
    ]


def _check_rows(
    status: int, zh: bool, details: int = 0, results: int = 0
) -> list["StrPropertyType"]:
    # See optiga_self_check(). An unreadable object never counts as locked.
    unknown = "未知" if zh else "Unknown"
    link = (status >> 20) & 3
    probe = (status >> 22) & 7
    if probe == 4:
        return [
            (
                "连接恢复失败" if zh else "Connection error",
                "请重新启动" if zh else "Restart device",
                False,
            )
        ]
    if link not in (1, 2):
        return [("OPTIGA", "读取失败" if zh else "Read failed", False)]

    pairing = {
        0: "未验证" if zh else "Not tested",
        1: "验证通过" if zh else "Verified",
        2: "验证失败" if zh else "Test failed",
        3: "密钥读取失败" if zh else "Key unavailable",
    }.get(probe, unknown)
    if link == 2:
        channel = "加密" if zh else "Shielded"
    else:
        channel = "明文" if zh else "Plain"

    states = [(status >> (4 * i)) & 15 for i in range(5)]
    names = {
        1: "未锁定" if zh else "Creation",
        3: "未锁定" if zh else "Initialization",
        7: "运行中" if zh else "Operational",
        15: "已终止" if zh else "Terminated",
    }
    if all(state == 7 for state in states):
        locks = "5/5 通过" if zh else "5/5 operational"
    elif any(state in (1, 3) for state in states):
        locks = "未全部锁定" if zh else "Not all locked"
    else:
        locks = unknown
    binding = names.get(states[0], unknown)
    if states[0] == 7:
        if status & (1 << 25):
            binding = "已锁定，不可更改" if zh else "Locked, change denied"
        else:
            binding = "运行中，权限待确认" if zh else "Operational, check access"

    rows: list[StrPropertyType] = [
        ("当前 I2C 通信" if zh else "Current I2C", channel, False),
        ("本次开机配对验证" if zh else "Pairing this boot", pairing, False),
        ("配对密钥区 E140" if zh else "Binding E140", binding, False),
        ("锁定检查 (LcsO)" if zh else "Lock check (LcsO)", locks, False),
    ]
    if results & (1 << 24):
        rows[1] = ("本次MCU 配对" if zh else "Device pairing", pairing, False)
        rows.extend(_detail_rows(details, results, zh))
        if ((results >> 16) & 255) >= 20 and not (results & 255):
            rows[1] = (
                "配对测试" if zh else "Pairing test",
                "请稍后再试" if zh else "Try again later",
                False,
            )
    labels = (
        "设备证书 E0E1" if zh else "Device cert E0E1",
        "FIDO 证书 E0E2" if zh else "FIDO cert E0E2",
        "设备密钥 E0F0" if zh else "Device key E0F0",
        "FIDO 密钥 E0F2" if zh else "FIDO key E0F2",
    )
    for i, label in enumerate(labels):
        rows.append((label, names.get(states[i + 1], unknown), False))
    return rows


async def show_check(title: str) -> None:
    zh = translations.get_language().startswith("zh")
    if not config.is_unlocked():
        return
    status, details, results, rules = optiga.self_check(False)
    rows = _check_rows(status, zh, details, results) + _rules_rows(rules, zh)
    if status & (1 << 27) and ((status >> 20) & 3) == 1:
        from trezorio import pm

        with trezorui_api.confirm_properties(
            title=title, items=rows, verb="配对加密" if zh else "Pair device"
        ) as layout:
            if await interact(layout, None, raise_on_cancel=None) is not CONFIRMED:
                return
        with trezorui_api.confirm_action(
            title="配对加密" if zh else "Pair device",
            action=(
                "写入 MCU 配对密钥，不允许直接读取。"
                if zh
                else "Write device key and deny direct read."
            ),
            description=(
                "仅允许加密更新。请不要断开 USB。"
                if zh
                else "Encrypted updates only. Keep USB connected."
            ),
            hold=True,
        ) as layout:
            if await interact(layout, None, raise_on_cancel=None) is not CONFIRMED:
                return
        if not config.is_unlocked() or not config.has_pin():
            return
        if not pm.is_usb_connected():
            rows = [("USB", "请连接 USB" if zh else "Connect USB", False)]
        elif optiga.bind_device():
            status, details, results, rules = optiga.self_check(False)
            rows = _check_rows(status, zh, details, results) + _rules_rows(rules, zh)
        else:
            rows = [("E140", "配对失败" if zh else "Pairing failed", False)]
        with trezorui_api.show_info_with_cancel(title=title, items=rows) as layout:
            await interact(layout, None, raise_on_cancel=None)
        return
    plain = ((status >> 20) & 3) == 1
    untested = ((status >> 22) & 7) == 0
    if status & (1 << 26) and plain and untested and (status & 15) in (1, 3, 7):
        with trezorui_api.confirm_properties(
            title=title, items=rows, verb="验证配对" if zh else "Test pairing"
        ) as layout:
            if await interact(layout, None, raise_on_cancel=None) is not CONFIRMED:
                return
        with trezorui_api.confirm_action(
            title="验证配对" if zh else "Test pairing",
            action=(
                "先测试MCU 密钥，必要时再测试公开测试密钥。"
                if zh
                else "Test device key and, if needed, public example key."
            ),
            description=(
                "不写入密钥。可能增加安全事件计数。"
                if zh
                else "No key writes. May increase SEC."
            ),
            hold=True,
        ) as layout:
            if await interact(layout, None, raise_on_cancel=None) is not CONFIRMED:
                return
        if not config.is_unlocked():
            return
        status, details, results, rules = optiga.self_check(True)
        rows = _rules_rows(rules, zh) + _check_rows(status, zh, details, results)
    with trezorui_api.show_info_with_cancel(title=title, items=rows) as layout:
        await interact(layout, None, raise_on_cancel=None)
