# astrbot_plugin_text_to_image

_🖼️ 长文本智能拦截并自动转换为图片发送的 AstrBot 插件 🖼️_

[![License](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![AstrBot](https://img.shields.io/badge/AstrBot-3.4%2B-orange.svg)](https://github.com/Soulter/AstrBot)
[![GitHub](https://img.shields.io/badge/作者-Radiant303-blue)](https://github.com/Radiant303)

---

## 🤝 插件介绍

`astrbot_plugin_text_to_image` 是一个用于 **自动将大模型长文本回复转换为图片** 的插件。它可以智能拦截超出字数限制的纯文本消息，并将其替换为精美的渲染图片发送给用户。

核心特性如下：

- ⚡ **无感内存渲染**：图片数据完全停留在内存（Bytes）中发送，不读写硬盘，零文件碎片，干净高效。
- 🚀 **异步高并发**：采用 `httpx` 异步请求架构，在进行 T2I（Text-to-Image）转换时绝不阻塞机器人的其他正常对话。
- 🛡️ **防御性鲁棒设计**：内置严格的类型检查（String 校验）与防空保护，若接口异常将自动降级为原文本发送，确保消息永不丢失。
- 📝 **规避刷屏风险**：完美解决大模型输出长代码、长文章时在群聊中造成的“刷屏”困扰，提升社群体验。

---

## 📦 安装

在 AstrBot 插件市场搜索 **astrbot_plugin_text_to_image**，点击安装并启用。

---

## ⚙️ 配置说明

请前往 **AstrBot 插件配置面板** 进行设置。

### 📏 触发字数阈值

**enable_words**

- 控制触发文本转图片的最小字数（字符数）。
- 每次大模型生成回复后，插件会自动统计消息链中的有效纯文本长度。

示例：

| 配置值 | 含义 |
| ------ | ---- |
| 50     | 较短的回复也会被转为图片（适合严格防刷屏） |
| 150    | 中等长度，适合正常的长文过滤（推荐） |
| 500    | 极长文本、长代码或文章时才触发转图 |

---

### 🌐 T2I 后端接口

**base_url**

- 负责将 Markdown/纯文本渲染为图片的 API 接口地址。
- 接口需接收 `text/plain` 格式的 POST 请求，并直接返回图片的二进制字节流（Image Bytes）。

示例：
```text
[https://md.guoliguoli.cc/generate](https://md.guoliguoli.cc/generate)

```

---

### ⏱️ 超时设置

**timeout**

* 请求 T2I 渲染接口的最大等待时间（秒）。
* 超时后插件会自动放弃转图，并触发兜底保护将原文本直接发送出去。

---

## 🧩 配置项总览

| 配置项 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| enable_words | int | `150` | 触发文本转图片的字数阈值 |
| base_url | string | `https://md.guoliguoli.cc/generate` | 渲染接口 API 地址 |
| timeout | int | `30` | 接口请求超时时间（秒） |

---

## 🛠️ 工作原理

插件通过挂载 AstrBot 的装饰器结果过滤器（`@filter.on_decorating_result()`）进行工作：

```text
[大模型生成回复] 
       │
       ▼
[插件安全拦截] ────► 检查字数是否超过 enable_words？
       │
       ├─► (否) ──► 保持原样发送纯文本
       │
       └─► (是) ──► 异步调用 base_url 接口
                     │
                     ├─► [转换成功] ──► 清空原文本 ──► 组装内存图片组件发送
                     │
                     └─► [转换失败] ──► 触发鲁棒兜底 ──► 还原原文本安全发送

```

---

## 🧪 配置示例

### 默认标准配置

```json
{
  "enable_words": 150,
  "base_url": "[https://md.guoliguoli.cc/generate](https://md.guoliguoli.cc/generate)",
  "timeout": 30
}

```

### 效果对比

**未触发插件（字数 < 150）：**

> **Bot**: 今天天气不错，适合出门散步。

**已触发插件（字数 >= 150）：**

> **Bot**: *[发送了一张由文本渲染而成的精美图片 🖼️]*
