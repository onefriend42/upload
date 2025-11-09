#!/bin/bash
# 启动 SMPLitex Flask 服务

cd /root/sj-tmp/SMPLitex

# 激活conda环境（如果需要）
# source /root/miniconda3/etc/profile.d/conda.sh
# conda activate 3dgeneration

# 启动服务
python smplitex_server.py

