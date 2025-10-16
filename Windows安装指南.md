# Windows 系统安装指南

本指南专门为 Windows 用户提供详细的安装和配置步骤。

## 系统要求

- **操作系统**: Windows 7/8/10/11（推荐 Windows 10 或 11）
- **Python 版本**: Python 3.7 - 3.9（推荐 3.8 或 3.9）
- **内存**: 至少 4GB RAM
- **摄像头**: 内置或外接摄像头（可选）

## 安装步骤

### 方法一：使用标准 Python（推荐新手）

#### 1. 安装 Python

1. 访问 Python 官网：https://www.python.org/downloads/
2. 下载 Python 3.8 或 3.9 安装包
3. 运行安装程序
4. **重要**: 勾选 "Add Python to PATH" 选项
5. 选择 "Install Now" 完成安装

#### 2. 验证 Python 安装

打开命令提示符（CMD）或 PowerShell，输入：

```cmd
python --version
```

应该显示类似：`Python 3.8.10`

#### 3. 安装 Visual C++ Redistributable（必需）

OpenCV 需要此组件：

1. 访问：https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist
2. 下载并安装 "vc_redist.x64.exe"（64位系统）或 "vc_redist.x86.exe"（32位系统）

#### 4. 下载项目代码

```cmd
cd C:\Users\你的用户名\Documents
# 如果使用 git
git clone [项目地址]

# 或者直接下载 ZIP 文件并解压
```

#### 5. 安装依赖包

以**管理员权限**打开命令提示符：

```cmd
cd C:\Users\你的用户名\Documents\mask-wearing-detection
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**如果安装 TensorFlow 遇到问题**，尝试安装 CPU 版本：

```cmd
pip install tensorflow-cpu>=2.6.0
```

#### 6. 运行程序

```cmd
python mask_wearing_detection_gui.py
```

首次运行会自动下载模型文件（约10MB），需要网络连接。

---

### 方法二：使用 Anaconda（推荐高级用户）

Anaconda 提供了更好的包管理和环境隔离。

#### 1. 安装 Anaconda

1. 访问：https://www.anaconda.com/products/distribution
2. 下载 Windows 版本安装包
3. 运行安装程序，按默认设置安装

#### 2. 创建虚拟环境

打开 Anaconda Prompt：

```cmd
conda create -n mask-detection python=3.8
conda activate mask-detection
```

#### 3. 安装依赖

```cmd
cd C:\Users\你的用户名\Documents\mask-wearing-detection
pip install -r requirements.txt
```

#### 4. 运行程序

```cmd
python mask_wearing_detection_gui.py
```

## 常见问题及解决方案

### 问题 1: "python 不是内部或外部命令"

**原因**: Python 未添加到系统 PATH

**解决方法**:
1. 重新安装 Python，确保勾选 "Add Python to PATH"
2. 或手动添加到 PATH：
   - 右键 "此电脑" → 属性 → 高级系统设置 → 环境变量
   - 在系统变量中找到 "Path"，添加 Python 安装路径（如 `C:\Python38`）

### 问题 2: 安装包时出现 "error: Microsoft Visual C++ 14.0 is required"

**原因**: 缺少 C++ 编译工具

**解决方法**:
1. 安装 Visual C++ Redistributable（见上方步骤 3）
2. 或安装 Visual Studio Build Tools：
   - 访问：https://visualstudio.microsoft.com/downloads/
   - 下载 "Build Tools for Visual Studio"
   - 安装时选择 "C++ build tools"

### 问题 3: TensorFlow 安装失败

**解决方法**:
```cmd
# 方法 1: 使用 CPU 版本
pip uninstall tensorflow
pip install tensorflow-cpu==2.10.0

# 方法 2: 使用 conda 安装
conda install tensorflow

# 方法 3: 使用预编译的 wheel 文件
# 访问 https://github.com/fo40225/tensorflow-windows-wheel
```

### 问题 4: "DLL load failed" 或 OpenCV 错误

**解决方法**:
1. 确保安装了 Visual C++ Redistributable
2. 重新安装 OpenCV：
```cmd
pip uninstall opencv-python
pip install opencv-python==4.5.5.64
```

### 问题 5: 摄像头无法打开

**解决方法**:
1. 检查摄像头是否被其他应用占用（如 Zoom、Teams、Skype）
2. 检查 Windows 隐私设置：
   - 设置 → 隐私 → 相机
   - 确保允许应用访问相机
3. 更新摄像头驱动程序

### 问题 6: 程序窗口显示乱码

**解决方法**:
1. 确保 Windows 系统支持中文显示
2. 检查系统区域设置：
   - 控制面板 → 时钟和区域 → 区域 → 管理 → 更改系统区域设置
   - 确保设置为 "中文(简体，中国)"

### 问题 7: pip install 速度很慢

**解决方法**: 使用国内镜像源

```cmd
# 临时使用清华镜像
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

# 永久配置镜像（推荐）
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

其他可用镜像：
- 阿里云：https://mirrors.aliyun.com/pypi/simple/
- 腾讯云：https://mirrors.cloud.tencent.com/pypi/simple/
- 豆瓣：https://pypi.douban.com/simple/

### 问题 8: 程序运行时弹出防火墙警告

**解决方法**:
1. 点击"允许访问"
2. 程序需要网络连接来下载人脸检测模型

## 性能优化建议

### 1. 关闭不必要的后台程序
- 在任务管理器中关闭占用 CPU/内存的程序

### 2. 调整摄像头分辨率
如果系统卡顿，可以在代码中降低分辨率（mask_wearing_detection_gui.py 第 299 行）：

```python
# 修改前
if width > 640:
    scale = 640 / width

# 修改后（更低分辨率）
if width > 480:
    scale = 480 / width
```

### 3. 使用独立显卡（如果有）
在 NVIDIA 控制面板中设置 Python 使用独立显卡运行。

## Windows 特定功能

本程序在 Windows 上有以下优化：

1. **DirectShow 后端**: 优先使用 DirectShow 连接摄像头，提供更好的兼容性
2. **字体适配**: 自动使用 Arial 字体以获得最佳显示效果
3. **音频优化**: 针对 Windows 音频系统进行了优化

## 卸载方法

### 如果使用标准 Python 安装：

```cmd
pip uninstall opencv-python numpy tensorflow pillow pygame
```

### 如果使用 Anaconda：

```cmd
conda deactivate
conda remove -n mask-detection --all
```

## 技术支持

如果遇到其他问题：

1. 检查 Python 版本是否符合要求（3.7-3.9）
2. 确保所有依赖包版本兼容
3. 查看错误日志信息
4. 尝试在虚拟环境中重新安装

## 最低配置测试结果

在以下配置上测试通过：
- Windows 10 Home 64位
- Intel Core i3 处理器
- 4GB RAM
- Python 3.8.10
- 集成显卡

## 推荐配置

为获得最佳性能，推荐：
- Windows 10/11 64位
- Intel Core i5 或 AMD Ryzen 5 以上处理器
- 8GB RAM 或更多
- 独立显卡（可选，但会提升性能）
- SSD 硬盘

## 快速启动脚本

为了方便使用，可以创建一个批处理文件 `启动程序.bat`：

```batch
@echo off
cd /d %~dp0
python mask_wearing_detection_gui.py
pause
```

双击此文件即可启动程序。

---

**祝您使用愉快！**
