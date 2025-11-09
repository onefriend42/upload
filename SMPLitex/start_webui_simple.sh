#!/bin/bash
# 简化的Automatic1111启动脚本

cd /root/sj-tmp/SMPLitex/stable-diffusion-webui

# 激活conda环境
source /root/miniconda3/etc/profile.d/conda.sh
conda activate 3dgeneration

# 启动WebUI（移除 --xformers，使用稳定的配置）
export COMMANDLINE_ARGS="--api --disable-safe-unpickle --no-half --no-half-vae --listen --port 7860"
python launch.py
