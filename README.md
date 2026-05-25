# PDF 英文 → 中文 翻译覆盖工具

将英文 PDF 自动翻译成中文，中文文字**直接覆盖**原版面，图片页完整保留。

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://huggingface.co/spaces)

---

## 效果

| 原版（英文） | 翻译后（中文） |
|------------|--------------|
| 文字页：英文内容 | 白色背景遮盖英文，叠加中文译文 |
| 图片/插图页 | 完全保留原样，不做任何处理 |

- 字号自动适应（36 → 30 → 24 pt）
- 行距 1.6，易于阅读
- 输入多少页 PDF，输出就是多少页

---

## 快速开始（本地运行）

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

> Windows 用户自带中文字体（微软雅黑），无需额外安装。  
> Linux 用户：`sudo apt install fonts-wqy-microhei`

### 2. 启动

```bash
streamlit run app.py
```

浏览器打开 `http://localhost:8501`，上传 PDF 即可。

---

## 命令行使用

```bash
python cli.py input.pdf output.pdf
# 使用 Ollama 本地翻译
python cli.py input.pdf output.pdf --engine ollama --model qwen2.5:3b
```

---

## 翻译引擎

| 引擎 | 说明 | 需要联网 |
|------|------|---------|
| **Bing**（默认） | 免费，无需 API key，通过 `translators` 库调用 | ✅ |
| **Ollama** | 本地离线，需先安装 [Ollama](https://ollama.ai) 并下载模型 | ❌ |

### Ollama 配置

```bash
# 安装 Ollama 后下载模型
ollama pull qwen2.5:3b
```

然后在 Streamlit 侧边栏选择"Ollama"并填写地址（默认 `http://localhost:11434`）。

---

## 部署到 Hugging Face Spaces

1. 在 [HuggingFace](https://huggingface.co/new-space) 创建新 Space，SDK 选 **Streamlit**
2. 将本仓库所有文件推送到该 Space 的 Git 仓库
3. Space 会自动安装 `requirements.txt` 和 `packages.txt` 中的依赖并启动

> HF Spaces 免费版 CPU 较慢，翻译大文件需耐心等待。

---

## 图片页判断逻辑

页面文字块面积占比 < 阈值（默认 18%）→ 视为图片页，跳过翻译。  
可在侧边栏调整此阈值：
- 调高 → 更多含插图页被跳过
- 调低 → 更多页被翻译

---

## 项目结构

```
pdf-translate-overlay/
├── app.py                  # Streamlit 主界面
├── cli.py                  # 命令行入口
├── requirements.txt
├── packages.txt            # HF Spaces Linux 字体
├── .streamlit/
│   └── config.toml         # 上传大小限制 500MB
└── core/
    ├── __init__.py
    ├── overlay.py          # PDF 处理核心
    ├── translator.py       # Bing / Ollama 翻译后端
    └── fonts.py            # 跨平台中文字体检测
```

---

## 依赖

- [PyMuPDF](https://pymupdf.readthedocs.io/) — PDF 读写
- [Pillow](https://pillow.readthedocs.io/) — 像素级白色遮盖
- [translators](https://github.com/UlionTse/translators) — Bing 免费翻译
- [Streamlit](https://streamlit.io/) — Web UI

---

## License

MIT
