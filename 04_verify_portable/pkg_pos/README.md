# 复现包（最小样例）

## 环境

- Python 3.10（`/usr/bin/python3.10`）
- 依赖：numpy、scipy（仅此二者，无其他第三方包）
- CPU 即可，不依赖 GPU

## 可跑步骤（单入口）

```bash
/usr/bin/python3.10 run.py
```

`run.py` 读取 `data/measurements.json`，做单样本 t 检验，打印 JSON 结果，rc=0 即通过。

## 不可跑步骤（需 GPU / 需外部资产，不计入可跑范围）

| 步骤 | 依赖 | 说明 |
|---|---|---|
| `train_full.py`（未随包提供） | 需 GPU | 需 CUDA GPU，不在本包 P2 可跑范围 |
| `fetch_external.py`（未随包提供） | 需外部资产 | 需外部下载数据集，不在本包 P2 可跑范围 |

## 校验

- `manifest.json` 登记每个文件的字节数与 sha256（`manifest.json` 自身除外）。
- `tar` 为 payload 归档（不含 manifest.json），其 sha256 登记在 `manifest.json` 的 `tar` 字段。
- 二进制文件在匿名化扫描中跳过并在报告中列出。
