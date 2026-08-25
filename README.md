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
2. 把游戏日志复制到 exe 所在文件夹：

   ```
   E:\Wuthering Waves\Wuthering Waves Game\Client\Saved\Logs\Client.log
   ```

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

- 加密日志以魔数 `A5 EF A5` 开头，或首字节为 `0x00` 且解密后能识别为日志。
- 跳过前 3 字节后，其余每个字节按奇偶 XOR：奇数 `^ 0xA5`，偶数 `^ 0xEF`。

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
put it next to a copy of `Client.log` (normally at
`<Game>\Wuthering Waves Game\Client\Saved\Logs\Client.log`), then double-click it.
A `decrypted_Client.log` file will be created in the same folder.

**Usage (source):** Python 3.10+, stdlib only:

```
python decrypt_log.py [path/to/Client.log]
```

**How it works:** encrypted logs start with the magic bytes `A5 EF A5` (or byte
`0x00` + recognizable decrypted content). After the 3-byte header, each byte is
XORed with `0xA5` (odd) or `0xEF` (even).

---

## License

[MIT](./LICENSE)
