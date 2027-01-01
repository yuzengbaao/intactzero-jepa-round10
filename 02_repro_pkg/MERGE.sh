#!/bin/sh
# 合并分卷并校验（逐卷 sha256 + 合并后整包 sha256）
# 用法: sh MERGE.sh   （在含 REPRO_PKG.tar.gz.part001..010 的目录里执行）
set -e
cd "$(dirname "$0")"
cat REPRO_PKG.tar.gz.part* > REPRO_PKG.tar.gz
sha256sum -c PARTS.sha256
