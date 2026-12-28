#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""download_bge_m3.py — 从 ModelScope 下载 BGE-M3 onnx 模型 + tokenizer，并转 int8 量化。

用法:
    python download_bge_m3.py --out <目录>            # 下载 fp16 + 转 int8
    python download_bge_m3.py --out <目录> --no-quant  # 只下载不量化

产物:
    <out>/model_fp16.onnx + model_fp16.onnx_data    (官方 fp16, ~2.27GB)
    <out>/model_int8.onnx                            (int8 量化, ~1.2GB)
    <out>/tokenizer.json / tokenizer_config.json / special_tokens_map.json
    <out>/sentencepiece.bpe.model

依赖: pip install onnxruntime
"""
import argparse
import os
import sys
import time
import urllib.request

REPO = "BAAI/bge-m3"
BASE = f"https://modelscope.cn/api/v1/models/{REPO}/repo?Revision=master&FilePath="

FILES = [
    "onnx/model.onnx",
    "onnx/model.onnx_data",
    "onnx/tokenizer.json",
    "onnx/tokenizer_config.json",
    "onnx/special_tokens_map.json",
    "onnx/sentencepiece.bpe.model",
]


def download(url: str, dest: str) -> None:
    t0 = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=600) as r:
        with open(dest, "wb") as f:
            while True:
                chunk = r.read(1024 * 1024)
                if not chunk:
                    break
                f.write(chunk)
    print(f" {os.path.basename(dest)}: {os.path.getsize(dest)/1024/1024:.0f}MB, {time.time()-t0:.0f}s")


def quantize_int8(model_path: str, data_path: str, out_path: str) -> None:
    """onnxruntime DynamicQuantization: fp16 → int8 (~1.2GB)。"""
    try:
        from onnxruntime.quantization import quantize_dynamic, QuantType
    except ImportError:
        print(" 需要 onnxruntime: pip install onnxruntime")
        sys.exit(1)
    t0 = time.time()
    quantize_dynamic(
        model_input=model_path,
        model_output=out_path,
        weight_type=QuantType.QUInt8,
        extra_options={"WeightSymmetric": False},
    )
    # 大权重在 data 文件里, DynamicQuant 会把量化后权重嵌入 onnx(可能更大);
    # 若 out 太大, 说明量化未生效, 提示用 fp16。
    size = os.path.getsize(out_path) / 1024 / 1024
    print(f" int8 量化完成: {size:.0f}MB, {time.time()-t0:.0f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="输出目录")
    ap.add_argument("--no-quant", action="store_true", help="只下载不量化")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    for f in FILES:
        name = os.path.basename(f)
        dest = os.path.join(args.out, name)
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            print(f" 跳过(已存在): {name}")
            continue
        download(BASE + f, dest)

    if not args.no_quant:
        model = os.path.join(args.out, "model.onnx")
        if os.path.exists(model):
            quantize_int8(model, "", os.path.join(args.out, "model_int8.onnx"))
        else:
            print(" model.onnx 未下载, 跳过量化")
    print("\n完成! 模型文件在", args.out)


if __name__ == "__main__":
    main()
