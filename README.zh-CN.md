# HiCellTek 3GPP Release 19 在线 RRC 与 NAS 协议解码器（Web 网页端 + 批量与 REST API）

**[English](README.md)** · **[简体中文](README.zh-CN.md)** · **[打开中文在线解码器](https://hicelltek.com/zh/decoder/)** · **[一键测试 5G EN-DC CG-ConfigInfo 实测帧](https://hicelltek.com/zh/decoder/#share=eyJ2IjoxLCJ0IjoiNUciLCJwIjoiUlJDIiwiYyI6IkNHX0NPTkZJR19JTkZPIiwiciI6MTgsImQiOiIiLCJoIjoiMTAwODBDMTAxNDAwMDAwMDAwMDAwMDAwMDAwMDAwMDYxMDA5Mjg4RThCQTYifQ)** · **[微信支付 / USDT 预付通行卡](https://hicelltek.com/zh/decoder/#china-prepaid-fast-lane)**

HiCellTek 提供面向 2G GSM、3G UMTS、4G LTE（含 LTE-M、NB-IoT FDD/TDD、eMBMS、C-V2X）与 **5G NR（Rel-15 至最新 Rel-19）** 的在线 Layer 3（RRC / RR / NAS）十六进制报文解码服务与标准 REST API，现已覆盖 **140 种经过现网与规范验证的 3GPP 协议接口**。

> 说明：解码核心为商业闭源云端服务，本仓库仅提供公开接口支持范围与使用示例，不包含任何引擎源码。

## 核心工程能力（开箱即用，无需本地安装配置）

- **完整覆盖 140 种 3GPP 接口（最高支持 Release 19）**：
  - **5G NR（58 种 RRC 接口 + 5GS NAS）**：包含空口逻辑信道、19 种独立 RRC 消息根类型，以及 **3GPP TS 38.331 §11.2.2 全部 8 种节点间 / EN-DC / Xn 容器**（`CG_CONFIG`、`CG_CONFIG_INFO`、`HANDOVER_COMMAND`、`HANDOVER_PREPARATION_INFORMATION`、`UE_RADIO_ACCESS_CAPABILITY_INFORMATION`、`UE_RADIO_PAGING_INFORMATION`、`MEASUREMENT_TIMING_CONFIGURATION`、`CG_CANDIDATE_LIST_R17`）。
  - **4G LTE（39 种 RRC 接口 + EPS NAS）**、**3G UMTS（32 种 RRC 接口 + NAS）**、**2G GSM（7 种 RR 逻辑信道 + NAS）**。
- **自动展开多层嵌套容器**：粘贴一帧 `CG-ConfigInfo`、`CG-Config` 或双连接重配消息，一次同时呈现外层结构与内嵌的 `UE-NR-Capability`、`UE-MRDC-Capability`、`RadioBearerConfig`、`CellGroupConfig` 等子容器，无需手动抠取 `OCTET STRING` 二次重解。
- **直接粘贴各类日志格式**：支持原始十六进制、带 `0x` 前缀字节串、Wireshark 偏移转储（`0000: ...`）及 Base64 文本，浏览器端自动清洗。
- **错误不扣额度与一键修正建议**：选错逻辑信道或上下行方向时不会消耗免费或付费额度，并支持在网页端一键切换至匹配接口重解。
- **团队协同分享与零报文留存**：支持生成免服务端存储的浏览器分享链接（可直接发至企业微信、飞书、Teams 或 Jira 工单），所有报文仅在内存中瞬时解析，绝不留存用户十六进制载荷。

## 10 秒在线实测示例（5G EN-DC `CG-ConfigInfo`）

示例十六进制帧（5G NR / RRC / `CG_CONFIG_INFO` / Rel-18）：

```text
10080C101400000000000000000000061009288E8BA6
```

- **[点击此处在浏览器中一键打开并解码该帧](https://hicelltek.com/zh/decoder/#share=eyJ2IjoxLCJ0IjoiNUciLCJwIjoiUlJDIiwiYyI6IkNHX0NPTkZJR19JTkZPIiwiciI6MTgsImQiOiIiLCJoIjoiMTAwODBDMTAxNDAwMDAwMDAwMDAwMDAwMDAwMDAwMDYxMDA5Mjg4RThCQTYifQ)**
- 更多 5G EN-DC 辅站添加排障说明见：[examples/zh-CN-5g-endc-cg-configinfo.md](examples/zh-CN-5g-endc-cg-configinfo.md)

## 国内工程师专属零摩擦接入方案（单次预付，无自动续费）

只有**解码成功**的请求才会扣减次数；格式错误或信道选错均不扣减额度。

| 方案 | 价格 | 24小时滚动额度 | 周期总额度 | 批量解码 | 适用场景与支付方式 |
| --- | --- | --- | --- | --- | --- |
| **免费体验 (Free)** | **免费** | 3 次 / 24h | 3 次 / 24h | 不含 | 免注册日常单帧网页排障（验证企业邮箱可额外免费解锁 +5 次） |
| **72 小时应急卡** | **€15**（约 ¥118） | 50 帧 / 24h | 100 帧 / 72h | 不含 | 外场割接与突发故障攻关 · **微信扫码 / 银联国际卡 / USDT 单次买断** |
| **Pro 30 天通行卡** | **€39**（约 ¥298） | 500 帧 / 24h | 5,000 帧 / 30天 | 最高 100 帧/次 | 网页免验证码 + 批量 CSV + Python/cURL REST API · **微信扫码 / USDT / 激活码** |
| **Pro 365 天年卡** | **€390**（约 ¥2,980） | 500 帧 / 24h | 5,000 帧 / 30天 | 最高 100 帧/次 | 长期研发与实验室回归测试（立省 2 个月） · **微信扫码 / USDT / 激活码** |
| **Business 企业卡** | **€129 / 30天** 或 **€1,290 / 年** | 2,500 帧 / 24h | 25,000 帧 / 30天 | 最高 500 帧/次 | 多人研发团队与高并发 CI 流水线（最高 10 req/s） |

立即体验或开通通行卡：**[https://hicelltek.com/zh/decoder/](https://hicelltek.com/zh/decoder/)**
