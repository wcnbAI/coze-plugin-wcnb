# coze-plugin-wcnb

在 [Coze](https://www.coze.cn/) 工作流中，通过 [wcnb](https://wcnb.ai) 的 **nanobanana** 能力（`gemini-3-pro-image-preview`）调用文生图接口，作为代码节点或插件使用。

## 功能说明

- 根据文本提示词生成图片，返回 Base64 与 `data:image/png` 形式的数据 URI，便于在 Coze 中展示或后续处理。
- 默认请求地址：`https://wcnb.ai`，也可通过参数覆盖为自建或兼容网关地址。

## 准备工作：获取 API 令牌

1. 打开 **wcnb 控制台**（默认服务域名为 [wcnb.ai](https://wcnb.ai)，若你使用私有化部署，请以实际控制台地址为准）。
2. 进入 **「令牌管理」**（或同类命名的 Token / API Key 管理页面）。
3. **创建新令牌**，按页面提示完成创建后，**复制并妥善保存**；该字符串即下方配置中的 `api_key`。
4. 请勿将令牌提交到公开仓库或分享给他人；在 Coze 中建议使用「密钥 / 环境变量」等安全方式注入，避免写死在可导出的工作流快照里。

## 在 Coze 中使用

### 方式一：代码节点

1. 在画布中添加 **代码** 节点（Python）。
2. 将本仓库中的 `coze.py` 内容粘贴到节点代码区（或按平台要求上传为依赖包，保证能调用到 `main` / `handler`）。
3. 配置节点 **输入参数**（名称需与代码中读取的字段一致）：

| 参数名 | 必填 | 说明 |
|--------|------|------|
| `api_key` | 是 | 在 wcnb 控制台「令牌管理」中创建的令牌。 |
| `prompt` | 是 | 文生图中文或英文提示词。 |
| `base_url` | 否 | 接口根地址，默认 `https://wcnb.ai`。 |

4. 运行节点后，从输出中读取 `image_base64`、`image_data_uri` 等字段（成功时 `success` 为 `true`）。

### 方式二：插件 / 工具

若平台将本脚本发布为「插件」或「HTTP 工具」，请保证入口函数为 **`handler`** 或 **`main`**，且入参结构与上表一致（部分环境会把参数放在 `input` 或 `params` 中，代码已做兼容）。

## 返回值说明

成功时主要字段：

| 字段 | 说明 |
|------|------|
| `success` | `true` 表示生图成功。 |
| `model` | 当前使用的模型名（如 `gemini-3-pro-image-preview`）。 |
| `image_base64` | 图片的 Base64 字符串。 |
| `image_data_uri` | 可直接用于部分组件展示的 `data:image/png;base64,...` 形式。 |
| `image_bytes_len` | 解码后的图片字节长度（便于调试）。 |

失败时包含 `success: false` 与 `error`（以及可能的 `detail` / `raw_response`），请根据报错检查令牌、网络与提示词。

## 注意事项

- **`api_key` 必须为真实令牌**：代码会将密钥放入 HTTP `Authorization` 头，**不能**使用「你的密钥」等中文占位文案，否则可能报错。
- 默认调用路径为：`{base_url}/v1beta/models/gemini-3-pro-image-preview:generateContent`，与 wcnb 当前开放的 Gemini 生图接口一致；若服务端升级路径，请以官方文档为准并酌情修改 `coze.py` 中的 URL 构造方式。
- 单次请求超时时间为 120 秒，生图较慢时请耐心等待或在工作流侧加重试策略。

## 仓库与许可

- 源码：[wcnbAI/coze-plugin-wcnb](https://github.com/wcnbAI/coze-plugin-wcnb)
- 使用本仓库即表示你了解并遵守 wcnb、Coze 各自的服务条款与使用规范。
