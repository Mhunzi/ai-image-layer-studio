# 安装指南

本文档提供详细的安装步骤，适用于 Windows、macOS 和 Linux 系统。

## 目录

- [系统要求](#系统要求)
- [Windows 安装](#windows-安装)
- [macOS 安装](#macos-安装)
- [Linux 安装](#linux-安装)
- [验证安装](#验证安装)
- [常见问题](#常见问题)

---

## 系统要求

### 硬件要求
- CPU: Intel i5 10400 / AMD Ryzen 5 5600 或更高
- 内存: 8GB（推荐 16GB）
- 硬盘: 10GB 可用空间
- 屏幕: 1920×1080 或更高分辨率

### 软件要求
- Python 3.9 - 3.11（推荐 3.10）
- Git（用于克隆项目）
- 现代浏览器（Chrome、Edge、Firefox）

---

## Windows 安装

### 1. 安装 Python

1. 访问 [Python 官网](https://www.python.org/downloads/)
2. 下载 Python 3.10 安装包
3. 运行安装程序
4. **重要**: 勾选 "Add Python to PATH"
5. 点击 "Install Now"

验证安装：
```bash
python --version
pip --version
```

### 2. 安装 Git

1. 访问 [Git 官网](https://git-scm.com/download/win)
2. 下载并安装 Git for Windows
3. 使用默认设置即可

验证安装：
```bash
git --version
```

### 3. 克隆项目

打开命令提示符（CMD）或 PowerShell：

```bash
git clone https://github.com/yourusername/ai-image-layer-studio.git
cd ai-image-layer-studio
```

### 4. 创建虚拟环境

```bash
python -m venv venv
venv\Scripts\activate
```

激活后，命令提示符前会显示 `(venv)`。

### 5. 安装依赖

```bash
pip install -r requirements.txt
```

如果遇到网络问题，可以使用国内镜像：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 6. 配置环境变量

复制 `.env.example` 为 `.env`：

```bash
copy .env.example .env
```

使用记事本编辑 `.env` 文件，填入你的 API Keys。

### 7. 启动应用

```bash
python main.py
```

浏览器会自动打开 `http://localhost:7860`。

---

## macOS 安装

### 1. 安装 Homebrew（如果未安装）

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 2. 安装 Python

```bash
brew install python@3.10
```

验证安装：
```bash
python3 --version
pip3 --version
```

### 3. 安装 Git

```bash
brew install git
```

### 4. 克隆项目

```bash
git clone https://github.com/yourusername/ai-image-layer-studio.git
cd ai-image-layer-studio
```

### 5. 创建虚拟环境

```bash
python3 -m venv venv
source venv/bin/activate
```

### 6. 安装依赖

```bash
pip install -r requirements.txt
```

### 7. 配置环境变量

```bash
cp .env.example .env
nano .env  # 或使用其他编辑器
```

### 8. 启动应用

```bash
python main.py
```

---

## Linux 安装

以 Ubuntu 20.04+ 为例：

### 1. 更新系统

```bash
sudo apt update
sudo apt upgrade -y
```

### 2. 安装 Python 和依赖

```bash
sudo apt install python3.10 python3.10-venv python3-pip git -y
```

验证安装：
```bash
python3 --version
pip3 --version
```

### 3. 克隆项目

```bash
git clone https://github.com/yourusername/ai-image-layer-studio.git
cd ai-image-layer-studio
```

### 4. 创建虚拟环境

```bash
python3 -m venv venv
source venv/bin/activate
```

### 5. 安装依赖

```bash
pip install -r requirements.txt
```

### 6. 配置环境变量

```bash
cp .env.example .env
nano .env
```

### 7. 启动应用

```bash
python main.py
```

---

## 验证安装

### 1. 检查应用启动

启动后应该看到类似输出：

```
INFO: Started server process
INFO: Waiting for application startup.
INFO: Application startup complete.
INFO: Uvicorn running on http://0.0.0.0:7860
```

### 2. 访问 Web 界面

在浏览器中打开 `http://localhost:7860`，应该看到应用界面。

### 3. 测试 API 配置

1. 进入「配置管理」标签页
2. 输入 OpenAI API Key
3. 点击「测试连接」
4. 应该显示「✅ 验证成功」

### 4. 运行测试

```bash
pytest tests/ -v
```

所有测试应该通过。

---

## 常见问题

### Q: Python 版本不对怎么办？

**A**: 
- Windows: 卸载旧版本，重新安装 Python 3.10
- macOS: `brew install python@3.10`
- Linux: `sudo apt install python3.10`

### Q: pip 安装依赖失败？

**A**: 尝试以下方法：
1. 升级 pip: `pip install --upgrade pip`
2. 使用国内镜像: `pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`
3. 单独安装失败的包: `pip install package_name`

### Q: 虚拟环境激活失败？

**A**: 
- Windows: 确保使用 `venv\Scripts\activate`
- macOS/Linux: 确保使用 `source venv/bin/activate`
- 如果仍然失败，尝试重新创建虚拟环境

### Q: 端口 7860 被占用？

**A**: 修改 `main.py` 中的端口号：
```python
ui.launch(
    server_port=8080,  # 改为其他端口
    ...
)
```

### Q: 无法访问外网 API？

**A**: 
1. 检查网络连接
2. 配置代理（如需要）
3. 检查防火墙设置

### Q: 在服务器上运行如何访问？

**A**: 
1. 确保服务器防火墙开放 7860 端口
2. 使用服务器 IP 访问: `http://your_server_ip:7860`
3. 或在 `main.py` 中设置 `share=True` 获取公网链接

---

## 下一步

安装完成后，请阅读：
- [使用指南](docs/USER_GUIDE.md) - 详细的使用教程
- [API 配置](docs/API_CONFIG.md) - API Keys 获取和配置
- [常见问题](docs/FAQ.md) - 更多问题解答

---

## 获取帮助

如果遇到问题：
1. 查看 [常见问题](docs/FAQ.md)
2. 查看日志文件: `logs/app_*.log`
3. 在 [GitHub Issues](https://github.com/yourusername/ai-image-layer-studio/issues) 提问
