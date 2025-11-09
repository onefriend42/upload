@rem 请确保使用Python3.9环境
@rem 请确保已安装git
@rem 请在该脚本所在文件夹下运行此脚本

@echo off

chcp 65001

@rem 请在proxy=之后添加代理url以设置代理, 可确保模型下载成功; 如果不添加, 将不使用代理

set proxy=" "

echo ----------------
echo 🚀 请等待环境安装完成...
echo ----------------

echo ----------------
echo 🔁 同步子模块上游仓库...
echo ----------------
git submodule update --init --recursive

echo ----------------
echo 🔒 创建环境配置文件
echo ----------------

echo MYSQL_CONFIGS = {>env.py
echo    "MYSQL_USER": "root",>>env.py
echo    "MYSQL_PASSWORD": "00000",>>env.py
echo    "MYSQL_DATABASE": "digital_human_app_data">>env.py
echo }>>env.py

echo ----------------
echo 🚀 初始化Python环境...
echo ----------------

python -m venv .
call .\Scripts\Activate
pip install -r requirements.txt
pip install torch==2.0.0+cu118 torchvision==0.15.0 torchaudio==2.0.0 --index-url https://download.pytorch.org/whl/cu118

:: 重置库, 避免冲突
pip uninstall --yes python-ffmpeg
pip uninstall --yes ffmpeg-python

pip install ffmpeg-python

copy .\app\GPT_SoVITS\utils.py .\Lib\site-packages
cd .\app\GPT_SoVITS\pretrained_models
:: 为了防止git拒绝克隆到已存在的文件夹中, 判断文件夹是否已存在。如果已存在, 则更新克隆文件; 如果不存在, 则创建克隆

echo ----------------
echo 🚀 下载语音嵌入表示模型...
echo ----------------

mkdir chinese-hubert-base
cd chinese-hubert-base
if not %proxy% == "" (
    curl --proxy %proxy% https://huggingface.co/TencentGameMate/chinese-hubert-base/resolve/main/preprocessor_config.json -L -o preprocessor_config.json
    curl --proxy %proxy% https://huggingface.co/TencentGameMate/chinese-hubert-base/resolve/main/config.json -L -o config.json
    curl --proxy %proxy% https://huggingface.co/TencentGameMate/chinese-hubert-base/resolve/main/pytorch_model.bin -L -o pytorch_model.bin
) else (
    curl https://huggingface.co/TencentGameMate/chinese-hubert-base/resolve/main/preprocessor_config.json -L -o preprocessor_config.json
    curl https://huggingface.co/TencentGameMate/chinese-hubert-base/resolve/main/config.json -L -o config.json
    curl https://huggingface.co/TencentGameMate/chinese-hubert-base/resolve/main/pytorch_model.bin -L -o pytorch_model.bin
)

cd ..

::set is_exist=0

::if not exist .\chinese-hubert-base (
::    git clone https://huggingface.co/TencentGameMate/chinese-hubert-base
::    mkdir chinese-hubert-base
::    cd chinese-hubert-base
::    curl https://huggingface.co/TencentGameMate/chinese-hubert-base/resolve/main/preprocessor_config.json -L -o preprocessor_config.json
::    curl https://huggingface.co/TencentGameMate/chinese-hubert-base/resolve/main/config.json -L -o config.json
::    curl https://huggingface.co/TencentGameMate/chinese-hubert-base/resolve/main/pytorch_model.bin -L -o pytorch_model.bin
::) else (
::    set is_exist=1
::
::    mkdir chinese-hubert-base-temp
::    if not %proxy% == "" (
::        git clone -c http.proxy=%proxy% https://huggingface.co/TencentGameMate/chinese-hubert-base chinese-hubert-base-temp
::    ) else (
::        git clone https://huggingface.co/TencentGameMate/chinese-hubert-base chinese-hubert-base-temp
::    )
::    xcopy chinese-hubert-base-temp\.git chinese-hubert-base\.git /H /E /S /i
::    echo Y | rmdir /s chinese-hubert-base-temp
::    cd chinese-hubert-base
::    git checkout .
::    set is_exist
::)

::if %is_exist% == 1 (
::    cd ..
::)

echo ----------------
echo 🚀 下载GPT_SoVITS文本转语音模型...
echo ----------------

if not %proxy% == "" (
    curl --proxy %proxy% https://huggingface.co/lj1995/GPT-SoVITS/resolve/main/s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt -L -o s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt
    curl --proxy %proxy% https://huggingface.co/lj1995/GPT-SoVITS/resolve/main/s2G488k.pth -L -o s2G488k.pth
) else (
    curl https://huggingface.co/lj1995/GPT-SoVITS/resolve/main/s1bert25hz-2kh-longer-epoch=D68e-step=D50232.ckpt -L -o s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt
    curl https://huggingface.co/lj1995/GPT-SoVITS/resolve/main/s2G488k.pth -L -o s2G488k.pth
)

echo ----------------
echo 🚀 下载文本分割模型和tokenizer...
echo ----------------

mkdir chinese-roberta-wwm-ext-large
cd chinese-roberta-wwm-ext-large

if not %proxy% == "" (
    curl --proxy %proxy% https://huggingface.co/Iriseg277/chinese-roberta-wwm-ext-large/resolve/main/pytorch_model.bin -L -o pytorch_model.bin
) else (
    curl https://huggingface.co/Iriseg277/chinese-roberta-wwm-ext-large/resolve/main/pytorch_model.bin -L -o pytorch_model.bin
)


cd ../../../..

echo ----------------
echo ✅ 环境安装完毕。现在可以退出了。接下来请检查env.py文件, 看看是否有需要修改的配置。
echo ----------------

pause

exit