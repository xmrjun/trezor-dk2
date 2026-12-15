# Trezor 固件移植版 · xw1 自制硬件钱包 & STM32U5G9J-DK2（Safe 7 界面 + 简体中文）

本仓库基于 Trezor 官方开源固件（2.13.1）修改，支持两款基于 **STM32U5G9** 的硬件（型号 `D002`），运行 **Trezor Safe 7 界面（eckhart）+ 简体中文**：

- **`xw1`（`-b xw1`）**：从零设计的开源 DIY 硬件钱包（2.8 寸 MIPI 屏 + FT5436 触摸 + nPM1300 电池管理 + OPTIGA Trust M 安全芯片 + nRF52832 蓝牙 THP）。
  - 👉 **硬件原理图、PCB、打板文件、V5 外壳模型与完整复现教程见独立主仓库：[xmrjun/xw1](https://github.com/xmrjun/xw1)**
- **`dk2`（`-b dk2`）**：ST 官方开发板 **STM32U5G9J-DK2**（5 寸 RGB 竖屏 + GT911 触摸 + 可选外接 OPTIGA 扩展板）。
  - 👉 **DK2 编译、刷机与踩坑记录见：[dk2/README.md](dk2/README.md)**

### 快速编译（必须使用自生成密钥）

```bash
# 1. 生成属于你自己的主控签名密钥（切勿放进仓库目录）
.venv/bin/python dk2/keys/gen_keys.py ~/xw1-keys/keys.json xw1

# 2. 编译 xw1 固件（编 DK2 将 BOARD 改为 dk2）
BOARD=xw1 XW_KEYS=~/xw1-keys/keys.json dk2/build.sh
```

> ⚠️ **安全提示**：本分支已禁止静默使用公开开发密钥签名，也禁止自动锁定不可逆的 RDP Level 2。复现者请务必先通过 `dk2/keys/` 和 `dk2/nrf/` 生成并离线保管自己的签名密钥，详见 [xmrjun/xw1](https://github.com/xmrjun/xw1) 中的[固件与加固指南](https://github.com/xmrjun/xw1/blob/main/docs/firmware-and-hardening.md)与 [dk2/keys/README.md](dk2/keys/README.md)。

---

以下为 Trezor 上游原版 README：

---

# Trezor Firmware

![img](https://repository-images.githubusercontent.com/180590388/968e6880-6538-11e9-9da6-4aef78157e94)

## Repository Structure

* **[`ci`](ci/)**: Ancillary files, data, and scripts for the CI pipeline
* **[`common/defs`](common/defs/)**: JSON coin definitions and support tables
* **[`common/protob`](common/protob/)**: Common protobuf definitions for the Trezor protocol
* **[`common/tools`](common/tools/)**: Tools for managing coin definitions and related data
* **[`core`](core/)**: Trezor Core, a firmware implementation for Trezor T, Trezor Safe 3, Trezor Safe 5, and Trezor Safe 7
* **[`crypto`](crypto/)**: Stand-alone cryptography library used by both Trezor Core and the Trezor One firmware
* **[`docs`](docs/)**: Assorted documentation
* **[`legacy`](legacy/)**: Trezor One firmware implementation
* **[`python`](python/)**: Python [client library](https://pypi.org/project/trezor) and the `trezorctl` command
* **[`storage`](storage/)**: NORCOW storage implementation used by both Trezor Core and the Trezor One firmware
* **[`tests`](tests/)**: Firmware unit test suite
* **[`tools`](tools/)**: Miscellaneous build and helper scripts
* **[`vendor`](vendor/)**: Submodules for external dependencies

## Contribute

See [CONTRIBUTING.md](docs/misc/contributing.md).

Using [Conventional Commits](COMMITS.md) is strongly recommended and might be enforced in the future.

Also, please have a look at the docs, either in the `docs` folder or at [docs.trezor.io](https://docs.trezor.io) before contributing. The [misc](docs/misc/index.md) chapter should be read in particular, as it contains useful assorted knowledge.

## Security Vulnerability Disclosure

Please do NOT create publicly viewable issues for suspected security vulnerabilities. See the [Security tab](https://github.com/trezor/trezor-firmware/security/policy) for reporting instructions.

## Documentation

See the `docs` folder or visit [docs.trezor.io](https://docs.trezor.io).
