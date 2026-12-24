# Attribution & License Policy

本仓库全部代码、脚本、配方卡描述、数学瞬态 SFX 与 SVG/HTML 模板均为原创 **MIT License** 作品，**不包含任何第三方受限源码或版权音频**。

## 内置外部公共领域数据

| 文件 | 来源 | 协议 | 说明 |
| :--- | :--- | :--- | :--- |
| `assets/countries-110m.json` | [Natural Earth](https://www.naturalearthdata.com/) `ne_110m_admin_0_countries`（TopoJSON 打包） | **Public Domain（CC0 / 公有领域）** | 用于 177 国真实矢量 3D 地图展示，避免手绘简笔假地图 |

## 理念参考（零源码拷贝）

- 分镜与动效工作流结构思路参考了开源社区中的模块化镜头卡、双段式规划与安全区校验实践。
- `scripts/sfx_source.py` 仅作为 Freesound 公开 **CC0** 音效的检索与溯源登记辅助脚本；仓库内**不分发任何第三方提取音效或未经授权的背景音乐**。

## 明确禁用的依赖与协议

本仓库通过 `scripts/gate_licenses.py` 强制拦截以下风险项（此处仅做协议说明，不含任何对应代码）：

- **永久禁用**：存在争议或未获授权的动效模板包；
- **禁止混编**：`PolyForm Noncommercial`、`AGPL-3.0`、`GPL-3.0`、`BSL 1.1` 源码；
- **禁止声场**：连续 `50–120Hz` 正弦波嗡嗡底噪振荡器，以及任何未获授权的提取音效。
