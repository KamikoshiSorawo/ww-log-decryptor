#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
鸣潮日志解密工具 (Wuthering Waves Log Decryptor)

支持旧版与新版两种加密格式的《鸣潮》(Wuthering Waves) 客户端日志 Client.log。

把游戏日志 Client.log 复制到本程序所在目录，然后直接运行本程序
（或把日志文件直接拖到本程序图标上），即可得到明文日志 decrypted_Client.log。

命令行用法:
    python decrypt_log.py                  # 自动查找同目录下的 Client.log
    python decrypt_log.py <日志文件路径>     # 手动指定日志文件

游戏日志原始位置:
    <游戏安装目录>\\Wuthering Waves Game\\Client\\Saved\\Logs\\Client.log

日志格式说明:
    加密规则: 每个密文字节按自身奇偶 XOR —— 奇数 ^ 0xA5, 偶数 ^ 0xEF。
    明文日志以 3 字节头 00 54 50 开头。
    旧版: 前 3 字节 00 54 50 为明文, 只有第 4 字节起是密文。
    新版: 整个文件(包括 00 54 50 头)都是密文, 从第 1 字节起解密。
    本工具会自动识别以上两种加密格式以及已经解密的明文日志。
"""

import sys
from pathlib import Path

HEADER = b"\x00TP"            # 明文日志的 3 字节头 (hex: 00 54 50)
OLD_MAGIC = b"\xa5\xef\xa5"   # 早期版本的魔数头
LOG_MARKER = "Log file open"
VERSION = "1.1.1"

# 解密用的代换表: 下标是密文字节, 值是明文。等价于
#   plain = cipher ^ (0xA5 if cipher 为奇数 else 0xEF)
# 用 bytes.translate 在 C 层完成, 10MB 级日志也很快。
_XOR_TABLE = bytes(b ^ (0xA5 if b % 2 == 1 else 0xEF) for b in range(256))

FORMAT_DESCRIPTION = {
    "v2": "新版加密日志（整个文件 XOR，含 00 54 50 头）",
    "v1": "旧版加密日志（明文头 00 54 50 + 正文 XOR）",
    "legacy-magic": "加密日志（A5 EF A5 魔数头 + 正文 XOR）",
    "plain-header": "已是明文日志（含 00 54 50 头）",
    "plain": "已是明文日志",
}


def ensure_utf8_console() -> None:
    """让中文 Windows 控制台也能正常打印 emoji，避免编码报错。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def app_dir() -> Path:
    """程序所在目录：打包成 exe 后即 exe 所在目录；以脚本运行时即脚本所在目录。"""
    if getattr(sys, "frozen", False):  # PyInstaller 打包
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def _xor_bytes(data: bytes) -> bytes:
    """按「奇数密文字节 ^0xA5、偶数密文字节 ^0xEF」逐字节解密。"""
    return data.translate(_XOR_TABLE)


def _looks_like_log(data: bytes) -> bool:
    """粗略判断字节串是否是正常可读的日志文本。"""
    sample = data[:8192].decode("utf-8", errors="ignore")
    if len(sample) < 8:
        return False
    printable = sum(1 for ch in sample if ch.isprintable() or ch in "\r\n\t")
    if printable / len(sample) < 0.95:
        return False
    return LOG_MARKER in sample or "[20" in sample[:200] or "Log" in sample[:2000]


def decrypt_client_log(data: bytes) -> tuple[bytes, str]:
    """识别日志格式并返回 (明文日志正文, 格式标识)。

    格式标识:
        "v2"           新版: 整个文件 XOR, 解出 00 54 50 + 明文日志
        "v1"           旧版: 明文头 00 54 50 + 正文 XOR
        "legacy-magic" 更早期: A5 EF A5 魔数头 + 正文 XOR
        "plain-header" 已是明文, 带 00 54 50 头
        "plain"        已是明文, 无头
        "empty"        空文件
        "unknown"      无法识别
    """
    if not data:
        return data, "empty"

    # 1) 以 00 54 50 开头: 可能是旧版密文, 也可能是已解密的明文
    if data[:3] == HEADER:
        body = data[3:]
        if _looks_like_log(body):
            return body, "plain-header"
        decrypted = _xor_bytes(body)
        if _looks_like_log(decrypted):
            return decrypted, "v1"
        return data, "unknown"

    # 2) 新版: 整个文件都是密文, 解密后应以 00 54 50 开头
    if len(data) > len(HEADER):
        full = _xor_bytes(data)
        if full[:3] == HEADER and _looks_like_log(full[3:]):
            return full[3:], "v2"

    # 3) 早期版本: A5 EF A5 魔数头, 之后为密文
    if data[:3] == OLD_MAGIC:
        body = _xor_bytes(data[3:])
        if _looks_like_log(body):
            return body, "legacy-magic"

    # 4) 已经是明文日志（不带 00 54 50 头）
    if _looks_like_log(data):
        return data, "plain"

    return data, "unknown"


def find_input_path() -> Path | None:
    """定位日志文件：优先命令行参数（支持拖拽），其次程序所在目录下的 Client.log。"""
    if len(sys.argv) > 1:
        p = Path(sys.argv[1])
        if p.is_file():
            return p
        print(f"错误: 指定的文件不存在 -> {p}")
        return None
    for name in ("Client.log", "client.log"):
        p = app_dir() / name
        if p.is_file():
            return p
    return None


def wait_exit() -> None:
    """交互式运行结束时暂停，避免双击 exe 后窗口一闪而过。"""
    try:
        if sys.stdin is not None and sys.stdin.isatty():
            input("\n按回车键退出...")
    except Exception:
        pass


def main() -> None:
    ensure_utf8_console()
    print("=" * 56)
    print("  鸣潮日志解密工具  Wuthering Waves Log Decryptor")
    print(f"  版本: {VERSION}")
    print("=" * 56)

    input_path = find_input_path()
    if input_path is None:
        print()
        print("未找到 Client.log，请把日志文件放到本程序所在文件夹后重试：")
        print(f"  程序目录: {app_dir()}")
        print("也可以把日志文件直接拖到本程序图标上。")
        print()
        print("找不到日志文件？请到游戏安装目录下查找：")
        print("  Wuthering Waves Game\\Client\\Saved\\Logs\\Client.log")
        print("（具体位置以你的实际安装位置为准）")
        wait_exit()
        sys.exit(1)

    try:
        data = input_path.read_bytes()
        print(f"\n读取文件: {input_path.name}")
        print(f"文件大小: {len(data):,} 字节")

        decrypted, fmt = decrypt_client_log(data)
        if fmt in ("unknown", "empty"):
            print()
            if fmt == "empty":
                print("⚠️ 文件为空，没有可解密的内容。")
            else:
                print("⚠️ 未能识别该日志格式：既不是已知的加密格式，也不像明文日志。")
                print("   请确认它是《鸣潮》客户端的 Client.log；若游戏又更换了加密方式，请到项目页反馈。")
            wait_exit()
            sys.exit(1)

        if fmt in ("v2", "v1", "legacy-magic"):
            print(f"🔓 检测到{FORMAT_DESCRIPTION[fmt]}，正在解密...")
        else:
            print(f"📄 文件{FORMAT_DESCRIPTION[fmt]}，无需解密")

        output_path = input_path.with_name(f"decrypted_{input_path.name}")
        output_path.write_bytes(decrypted)
        print("✅ 解密完成！")
        print(f"   输出文件 -> {output_path}")
        print(f"   输出大小 -> {len(decrypted):,} 字节")

        preview = decrypted[:8192].decode("utf-8", errors="ignore")
        if LOG_MARKER in preview:
            print("✅ 校验通过：明文日志开头包含 “Log file open”")
        else:
            print("⚠️ 提示：明文日志开头未见 “Log file open”，请确认日志文件格式是否为本工具支持的格式")
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        wait_exit()
        sys.exit(1)

    wait_exit()


if __name__ == "__main__":
    main()
