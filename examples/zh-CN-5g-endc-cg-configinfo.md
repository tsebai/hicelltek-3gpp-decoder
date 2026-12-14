# 5G EN-DC 辅站添加排障：在线一键解开 TS 38.331 CG-ConfigInfo 与 CG-Config 多层嵌套容器

在 5G NSA（EN-DC）辅站添加失败（`SgNB Addition Request Reject`）或 X2 / Xn 跨基站切换联调中，主站与辅站交互的 `CG-ConfigInfo` 和 `CG-Config`（3GPP TS 38.331 §11.2.2）往往把终端频段组合能力（`UE-NR-Capability` / `UE-MRDC-Capability`）和无线承载配置（`RadioBearerConfig`）封装在多层十六进制 `OCTET STRING` 里。手工截取字节再切换根结构二次重解既耗时又极易出错。

在 **[HiCellTek 3GPP Rel-19 在线解码器](https://hicelltek.com/zh/decoder/)** 中，现已支持 2G/3G/4G/5G 共 **140 种 RRC / RR 与 NAS 接口**（覆盖 TS 38.331 §11.2.2 全部 8 类节点间容器，支持 Rel-15 至最新 Rel-19），输入一帧十六进制即可在浏览器中一次展开外层消息与全部内嵌终端能力及承载配置。

## 一键在线实测样本

5G `CG_CONFIG_INFO`（Rel-18）实测十六进制帧：

```text
10080C101400000000000000000000061009288E8BA6
```

- **一键打开预填实测链接（浏览器直接查看完整树状结果，无需安装软件）**：
  [https://hicelltek.com/zh/decoder/#share=eyJ2IjoxLCJ0IjoiNUciLCJwIjoiUlJDIiwiYyI6IkNHX0NPTkZJR19JTkZPIiwiciI6MTgsImQiOiIiLCJoIjoiMTAwODBDMTAxNDAwMDAwMDAwMDAwMDAwMDAwMDAwMDYxMDA5Mjg4RThCQTYifQ](https://hicelltek.com/zh/decoder/#share=eyJ2IjoxLCJ0IjoiNUciLCJwIjoiUlJDIiwiYyI6IkNHX0NPTkZJR19JTkZPIiwiciI6MTgsImQiOiIiLCJoIjoiMTAwODBDMTAxNDAwMDAwMDAwMDAwMDAwMDAwMDAwMDYxMDA5Mjg4RThCQTYifQ)
- **完整中文实战说明**：
  [https://hicelltek.com/zh/blog/5g-en-dc-cg-configinfo-cg-config-3gpp-online-decoder/](https://hicelltek.com/zh/blog/5g-en-dc-cg-configinfo-cg-config-3gpp-online-decoder/)
- **开通微信支付扫码 / USDT 单次预付通行卡（72小时应急卡 €15 / Pro 30天通行卡 €39，无自动续费）**：
  [https://hicelltek.com/zh/decoder/#china-prepaid-fast-lane](https://hicelltek.com/zh/decoder/#china-prepaid-fast-lane)
