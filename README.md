# LLM Proofreader

一个基于LLM的高并发文本校对工具，适用于游戏剧本、小说等长文本。  
使用多线程按行批量扫描文本，输出校对报告，自动忽略无错误行，高效且节省token额度。  
除了人工核对所有修改建议外，也可一键应用所有更改建议。  
An LLM-based, high-concurrency text proofreading tool designed for game scripts, novels, and long-form content.  
It utilizes multi-threaded batch scanning to generate correction reports, automatically ignoring error-free lines to maximize efficiency and save tokens.  
Supports both manual review and one-click application of all changes.


## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本

### 初始化步骤

#### 1. 克隆仓库

#### 2. 创建虚拟环境

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

#### 3. 安装依赖

```bash
pip install -r requirements.txt
```

#### 4. 准备数据
将需要校对的文本放入项目根目录，重命名为 `script.txt` (一行一句)。

#### 5. 配置 APIKEY
```python
API_KEY = "apikey"
BASE_URL = "https://api.deepseek.com"  # 或其他大模型地址
```

#### 6. 运行并应用更改建议
运行 `llm_proofreader.py`，程序会在当前目录生成 `correction_report.jsonl`。  
运行 `apply_patch.py`，程序会应用所有更改建议并保存为新文件。

## ⚙️ 参数调整

在脚本头部可以调整并发数和批次大小：

* `LINES_PER_BATCH = 10` 单次处理行数
* `MAX_WORKERS = 15` 并发数量
* `MAX_RETRIES = 5` 单个批次失败最大重试次数

## 📜 开源协议

本项目采用 Apache License 2.0 协议开源  
详见 [LICENSE](LICENSE) 文件
