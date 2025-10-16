# 人脸口罩检测系统 | Face Mask Detection System

一个基于计算机视觉的实时人脸口罩检测系统，支持摄像头实时监控和视频文件分析。

A real-time face mask detection system based on computer vision, supporting live camera monitoring and video file analysis.

## 功能特点 | Features

- ✅ 实时摄像头监控 | Real-time webcam monitoring
- ✅ 视频文件上传分析 | Video file upload analysis
- ✅ 口罩佩戴检测与警报 | Mask wearing detection and alerts
- ✅ 中文图形用户界面 | Chinese GUI
- ✅ 跨平台支持 (Windows/Linux/macOS) | Cross-platform support
- ✅ 音频警报系统 | Audio alert system
- ✅ 检测计数统计 | Detection counting statistics

## 系统要求 | System Requirements

- Python 3.7 - 3.9
- 摄像头（可选）| Webcam (optional)
- 4GB+ RAM
- 联网（首次下载模型）| Internet (for first-time model download)

## 快速开始 | Quick Start

### Windows 用户 | Windows Users

1. 确保已安装 Python 3.8 或 3.9 | Ensure Python 3.8 or 3.9 is installed
2. 双击运行 `启动程序.bat` | Double-click `启动程序.bat`
3. 首次运行会自动下载模型文件 | Models will auto-download on first run

详细安装说明请查看：[Windows安装指南.md](Windows安装指南.md)

For detailed installation: [Windows安装指南.md](Windows安装指南.md)

### Linux/macOS 用户 | Linux/macOS Users

```bash
# 安装依赖 | Install dependencies
pip install -r requirements.txt

# 运行程序 | Run program
python3 mask_wearing_detection_gui.py
```

## 安装依赖 | Installation

```bash
pip install -r requirements.txt
```

依赖包括 | Dependencies include:
- opencv-python >= 4.5.0
- numpy >= 1.19.0
- tensorflow >= 2.6.0
- pillow >= 8.0.0
- pygame >= 2.0.0

## 使用说明 | Usage

### 1. 启动摄像头监控 | Start Webcam Monitoring

点击 "启动摄像头" 按钮，系统将自动开启摄像头并开始实时检测。

Click "启动摄像头" button to start real-time detection with webcam.

### 2. 上传视频文件 | Upload Video File

点击 "上传视频" 按钮，选择视频文件（支持 mp4, avi, mov, mkv 格式）。

Click "上传视频" button and select a video file (supports mp4, avi, mov, mkv).

### 3. 查看检测结果 | View Detection Results

- 红色边框表示检测到口罩 | Red box indicates mask detected
- 绿色边框表示未检测到口罩 | Green box indicates no mask
- 检测计数器显示总检测次数 | Counter shows total detections
- 结果日志记录所有检测事件 | Log records all detection events

## 技术原理 | Technical Principles

### 人脸检测 | Face Detection
- 使用 OpenCV DNN 模块和预训练的 SSD 模型
- Uses OpenCV DNN module with pre-trained SSD model

### 口罩检测 | Mask Detection
采用启发式多特征融合方法：
- 边缘密度分析 | Edge density analysis
- 色彩均匀性检测 | Color uniformity detection
- 纹理特征提取 | Texture feature extraction
- 肤色差异比对 | Skin tone difference comparison

详细技术原理请查看：[项目说明文档.md](项目说明文档.md)

For detailed technical documentation: [项目说明文档.md](项目说明文档.md)

## 项目结构 | Project Structure

```
mask-wearing-detection/
│
├── mask_detection.py              # 核心检测模块 | Core detection module
├── mask_wearing_detection_gui.py  # GUI应用程序 | GUI application
├── requirements.txt                # 依赖列表 | Dependencies
├── 项目说明文档.md                # 详细文档 | Detailed documentation
├── Windows安装指南.md             # Windows指南 | Windows guide
├── 启动程序.bat                   # Windows启动脚本 | Windows launcher
├── README.md                       # 本文件 | This file
│
└── models/                         # 模型文件夹（自动创建）| Model folder (auto-created)
    └── face_detector/              # 人脸检测模型（自动下载）| Face detector (auto-downloaded)
```

## 性能优化 | Performance

- 自动帧率控制 | Automatic frame rate control
- 智能图像缩放 | Intelligent image scaling
- 多线程处理 | Multi-threaded processing
- 跳帧策略 | Frame skipping strategy

## 常见问题 | FAQ

### 摄像头无法打开？| Camera won't open?
- 检查摄像头是否被其他程序占用 | Check if camera is in use
- 检查系统权限设置 | Check system permissions
- 详见 Windows安装指南.md | See Windows安装指南.md

### 检测不准确？| Inaccurate detection?
- 确保光照充足 | Ensure sufficient lighting
- 保持人脸正对摄像头 | Keep face facing camera
- 可调整检测阈值参数 | Can adjust detection thresholds

### 安装依赖失败？| Installation failed?
使用国内镜像源 | Use domestic mirror:
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

## 文档 | Documentation

- [项目说明文档.md](项目说明文档.md) - 完整的技术文档和原理说明 | Complete technical documentation
- [Windows安装指南.md](Windows安装指南.md) - Windows 系统详细安装步骤 | Windows installation guide

## 注意事项 | Notes

⚠️ 首次运行需要联网下载模型文件（约10MB）| First run requires internet to download models (~10MB)

⚠️ 建议在光照良好的环境下使用以获得最佳检测效果 | Best results in well-lit environments

⚠️ Windows 用户请以管理员权限安装依赖包 | Windows users should install dependencies with admin rights

## 许可证 | License

本项目仅供学习和研究使用。

This project is for educational and research purposes only.

---

**享受使用！| Enjoy!** 🎭
