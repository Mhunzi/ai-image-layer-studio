<h1 align="center">🤖 AI Image Layer Studio</h1>
<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

一款集成 **GPT Image 2 图像生成**、**多模型图层拆分** 和 **图像精细编辑** 的可视化工具

[功能特性](#功能特性) • [快速开始](#快速开始) • [使用指南](#使用指南) • [API配置](#api配置) • [常见问题](#常见问题)

</div>

---

## 📋 目录

- [功能特性](#功能特性)
- [系统要求](#系统要求)
- [快速开始](#快速开始)
- [使用指南](#使用指南)
- [API配置](#api配置)
- [项目架构](#项目架构)
- [常见问题](#常见问题)
- [贡献指南](#贡献指南)
- [许可证](#许可证)

---

## ✨ 功能特性

### 🎨 图像生成
- **GPT Image 2 (DALL-E 3)** 原生对接
- 文本生成图像，支持多种尺寸和风格
- 上传图片 + 文本修改功能
- 批量生成多张图像

### 🔀 图层拆分
- 支持多模型图层拆分：
  - **GPT-4o** - 高精度拆分
  - **Claude 3 Opus** - 长上下文处理
  - **Gemini Pro Vision** - 快速批量拆分
- 智能识别主体、背景、装饰、光影等图层
- 自定义拆分要求，支持重新拆分
- 实时预览拆分效果

### ✏️ 图像编辑
- 图层管理（显示/隐藏/锁定/移动）
- 图层透明度调节
- 图层合成预览
- 批量导出图层

### 📦 批量处理
- 批量生成图像
- 批量拆分图层
- 并行/串行处理模式
- 实时进度显示

### ⚙️ 配置管理
- API Key 本地加密存储
- 多模型配置管理
- 配置导入/导出
- 缓存管理

---

## 💻 系统要求

### 硬件要求
- **CPU**: Intel i5 10400 / AMD Ryzen 5 5600 或更高
- **内存**: 8GB（推荐 16GB）
- **硬盘**: 10GB 可用空间
- **显卡**: 可选，NVIDIA GTX 1650 或更高（加速图像处理）
- **屏幕**: 1920×1080 或更高分辨率

### 软件要求
- **操作系统**: Windows 10/11, macOS 12+, Ubuntu 20.04+
- **Python**: 3.9 - 3.11（推荐 3.10）
- **浏览器**: Chrome, Edge, Firefox（最新版本）

---

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/ai-image-layer-studio.git
cd ai-image-layer-studio
```

### 2. 创建虚拟环境

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量（可选）

复制 `.env.example` 为 `.env` 并填入你的 API Keys：

```bash
cp .env.example .env
```

编辑 `.env` 文件：
```env
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
```

### 5. 启动应用

```bash
python main.py
```

应用将在浏览器中自动打开，默认地址：`http://localhost:7860`

---

## 📖 使用指南

### 工作流 1: 文本生成图像

1. 进入 **「图像生成」** 标签页
2. 输入图像描述（提示词）
3. 选择图像尺寸、质量、风格
4. 点击 **「生成图像」**
5. 预览生成结果
6. 满意则导出，不满意则进入图层拆分

### 工作流 2: 上传图片修改

1. 进入 **「图像编辑」** 标签页
2. 上传图片
3. 输入修改要求
4. 点击 **「修改图像」**
5. 预览修改结果，支持原图对比
6. 导出或进入图层拆分

### 工作流 3: 图层拆分

1. 进入 **「图层拆分」** 标签页
2. 上传图片
3. 选择拆分模型（GPT-4o / Claude / Gemini）
4. 设置拆分精度和图层数量
5. 点击 **「拆分图层」**
6. 预览拆分效果
7. 不满意可输入自定义要求重新拆分
8. 导出图层或合成图

### 工作流 4: 批量处理

1. 进入 **「批量处理」** 标签页
2. 选择批量生成或批量拆分
3. 上传多张图片或输入多个提示词
4. 选择处理模式（并行/串行）
5. 点击开始处理
6. 查看进度和结果
7. 批量导出

---

## 🔑 API 配置

### 获取 API Keys

#### OpenAI (GPT Image 2 / GPT-4o)
1. 访问 [OpenAI Platform](https://platform.openai.com/)
2. 注册/登录账号
3. 进入 API Keys 页面
4. 创建新的 API Key
5. 复制 Key（格式：`sk-...`）

#### Anthropic (Claude 3 Opus)
1. 访问 [Anthropic Console](https://console.anthropic.com/)
2. 注册/登录账号
3. 进入 API Keys 页面
4. 创建新的 API Key
5. 复制 Key（格式：`sk-ant-...`）

#### Google (Gemini Pro Vision)
1. 访问 [Google AI Studio](https://makersuite.google.com/)
2. 登录 Google 账号
3. 创建 API Key
4. 复制 Key

### 在应用中配置

1. 启动应用后，进入 **「配置管理」** 标签页
2. 在对应的 API 配置区域输入 API Key
3. 点击 **「保存配置」**
4. 点击 **「测试连接」** 验证配置是否正确

### 配置文件位置

- 配置文件：`config/config.json`
- 默认配置：`config/default_config.json`
- 环境变量：`.env`

---

## 🏗️ 项目架构

```
ai_image_layer_studio/
├── src/
│   ├── core/              # 核心业务层
│   │   ├── layer_manager.py      # 图层管理
│   │   ├── image_processor.py    # 图像处理
│   │   └── batch_processor.py    # 批量处理
│   ├── models/            # 模型调用层
│   │   ├── gpt_image_client.py   # GPT Image 2
│   │   ├── gpt4o_client.py       # GPT-4o
│   │   ├── claude_client.py      # Claude 3 Opus
│   │   └── gemini_client.py      # Gemini Pro Vision
│   ├── ui/                # 前端交互层
│   │   └── gradio_app.py         # Gradio UI
│   └── utils/             # 工具层
│       ├── config_manager.py     # 配置管理
│       └── cache_manager.py      # 缓存管理
├── tests/                 # 测试
├── config/                # 配置文件
├── cache/                 # 缓存目录
├── logs/                  # 日志目录
├── main.py               # 主入口
└── requirements.txt      # 依赖列表
```

### 架构设计

采用四层架构设计：

1. **前端交互层（UI）**: Gradio 可视化界面
2. **核心业务层**: 工作流调度、图像处理、图层管理
3. **模型调用层**: 多模型 API 封装
4. **数据配置层**: 配置管理、缓存管理

---

## ❓ 常见问题

### Q1: API 调用失败怎么办？

**A**: 检查以下几点：
1. API Key 是否正确配置
2. 网络连接是否正常
3. API 额度是否充足
4. 在配置页面点击「测试连接」验证

### Q2: 图层拆分效果不理想？

**A**: 尝试以下方法：
1. 切换不同的拆分模型
2. 调整拆分精度和图层数量
3. 输入自定义拆分要求
4. 使用更高质量的输入图片

### Q3: 批量处理速度慢？

**A**: 优化建议：
1. 使用并行处理模式
2. 减少并发数量避免 API 限流
3. 选择速度更快的模型（如 Gemini）
4. 检查网络连接

### Q4: 缓存占用空间大？

**A**: 管理方法：
1. 在配置页面查看缓存大小
2. 定期清空缓存
3. 设置自动清理策略
4. 调整缓存保留天数

### Q5: 如何备份配置？

**A**: 
1. 进入「配置管理」→「导入/导出」
2. 点击「导出配置」
3. 保存配置文件到安全位置
4. 需要恢复时点击「导入配置」

---

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

### 报告问题

在 [GitHub Issues](https://github.com/yourusername/ai-image-layer-studio/issues) 提交问题时，请包含：
- 问题描述
- 复现步骤
- 系统环境
- 错误日志

### 提交代码

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 提交 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

---

## 🙏 致谢

- [OpenAI](https://openai.com/) - GPT Image 2 / GPT-4o
- [Anthropic](https://www.anthropic.com/) - Claude 3 Opus
- [Google](https://ai.google.dev/) - Gemini Pro Vision
- [Gradio](https://gradio.app/) - UI 框架

---

## 📧 联系方式

- 项目主页: [GitHub](https://github.com/yourusername/ai-image-layer-studio)
- 问题反馈: [Issues](https://github.com/yourusername/ai-image-layer-studio/issues)

---

<div align="center">

**⭐ 如果这个项目对你有帮助，请给个 Star！**

Made with ❤️ by AI Image Layer Studio Team

</div>
