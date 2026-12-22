# 鸣潮日志解密工具 (Wuthering Waves Log Decryptor)

一键解密《鸣潮》(Wuthering Waves) 客户端日志 `Client.log`，输出可读的明文日志 `decrypted_Client.log`。
解密完全在本地完成，不上传任何数据。

> 📥 想直接用？到 [Releases](../../releases/latest) 下载 `ww-log-decryptor.exe`，无需安装 Python。

---

## 中文说明

### 这是什么

《鸣潮》游戏客户端写入的日志 `Client.log` 经过 XOR 混淆，直接用记事本打开是乱码。
本工具在本地把日志还原成普通文本，方便查看报错、崩溃信息等。

### 快速开始（exe 用户）

1. 到 [Releases](../../releases/latest) 下载 `ww-log-decryptor.exe`（单文件，免安装）。
2. 把游戏日志 `Client.log` 复制到 exe 所在文件夹（日志一般在游戏安装目录的 `Wuthering Waves Game\Client\Saved\Logs\` 下，具体以你的实际安装位置为准）。
3. 双击 exe（或把 `Client.log` 直接拖到 exe 图标上）。
4. 同目录下生成明文日志 `decrypted_Client.log`，用记事本或任意文本编辑器打开即可。

> 💡 如果杀毒软件误报（PyInstaller 打包的程序常见误报），添加信任即可；本工具不开网络、不写注册表。

### 源码运行

需要 Python 3.10+（仅用标准库，无第三方依赖）：

```
python decrypt_log.py                  # 自动查找同目录下的 Client.log
python decrypt_log.py D:\path\to\Client.log   # 手动指定日志文件
```

### 解密原理

- 加密规则：每个密文字节按自身奇偶 XOR —— 奇数 `^ 0xA5`，偶数 `^ 0xEF`。明文日志以 3 字节头 `00 54 50`（`\x00TP`）开头。
- **旧版日志**：前 3 字节 `00 54 50` 是明文，只有第 4 字节起的正文加密。
- **新版日志**（2026-12 起）：整个文件（包括 3 字节头）一起加密，从第 1 字节起解密，得到 `00 54 50` + 明文日志。
- 工具自动识别新旧两种加密格式以及未加密的明文日志；输出时去掉 3 字节头，得到纯文本日志。

### 更新记录

- **v1.1.1**：移除示例中的固定安装路径，改为通用说明。
- **v1.1.0**：适配新版“整文件加密”的日志格式，同时继续支持旧版格式。
- **v1.0.0**：首个版本。

### 目录结构

```
ww-log-decryptor/
├── decrypt_log.py            # 主程序（源码）
├── README.md                 # 使用说明
└── LICENSE                   # MIT 协议
```

---

## English

A tiny offline tool that decrypts the Wuthering Waves client log (`Client.log`)
into a readable plain-text log (`decrypted_Client.log`).

**Usage (exe):** download `ww-log-decryptor.exe` from [Releases](../../releases/latest),
put it next to a copy of `Client.log` from your game installation (usually under
`Wuthering Waves Game\Client\Saved\Logs\` inside the game folder), then double-click it.
A `decrypted_Client.log` file will be created in the same folder.

**Usage (source):** Python 3.10+, stdlib only:

```
python decrypt_log.py [path/to/Client.log]
```

**How it works:** every ciphertext byte is XORed with `0xA5` (odd byte) or `0xEF`
(even byte); the plaintext log starts with the 3-byte header `00 54 50` (`\x00TP`).

- **Old format:** the first 3 bytes `00 54 50` are plaintext; only the body is encrypted.
- **New format** (since Dec 2026): the whole file, including the 3-byte header, is encrypted.
- Both formats and already-decrypted logs are detected automatically. The 3-byte header is
  stripped from the output.

---

## License

[MIT](./LICENSE)
