"""
Streamlit web UI for PDF English→Chinese overlay translation.
Run locally:  streamlit run app.py
Deploy:       Push to Hugging Face Spaces (Space SDK = Streamlit)
"""
import os
import sys
import tempfile
from pathlib import Path

import streamlit as st
import fitz  # pymupdf

# ── allow running from project root ─────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))
from core import process_pdf, make_translator, find_cjk_font

# ── page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PDF 英→中翻译",
    page_icon="📄",
    layout="centered",
)

st.title("📄 PDF 英文→中文 翻译覆盖")
st.caption(
    "上传英文PDF，自动翻译并将中文覆盖到原版面上，图片页保留原样。"
)

# ── sidebar settings ─────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ 设置")

    method = st.radio(
        "翻译引擎",
        ["🌐 Bing（免费，需联网）", "🖥️ Ollama（本地离线）"],
        index=0,
    )

    ollama_url   = "http://localhost:11434"
    ollama_model = "qwen2.5:3b"
    if "Ollama" in method:
        ollama_url   = st.text_input("Ollama 地址", value=ollama_url)
        ollama_model = st.text_input("模型名称",     value=ollama_model)

    st.divider()

    min_cov = st.slider(
        "文字覆盖率阈值",
        min_value=0.05, max_value=0.50,
        value=0.18, step=0.01,
        format="%.0f%%",
        help=(
            "页面上文字块面积占比低于此值时，视为图页，不翻译。\n"
            "调高 → 更多含插图页被跳过；调低 → 更多页被翻译。"
        ),
    )

    st.divider()
    st.markdown(
        "**说明**\n"
        "- 文字页：英文被白色遮盖，叠加中文\n"
        "- 图页 / 插图页：完全保留原样\n"
        "- 字号自动从 36pt 向下适应"
    )

# ── main area ────────────────────────────────────────────────────────────────
uploaded = st.file_uploader(
    "选择 PDF 文件",
    type=["pdf"],
    help="支持大文件（本地运行无大小限制）",
)

if uploaded:
    size_mb = uploaded.size / 1024 / 1024
    with fitz.open(stream=uploaded.getvalue(), filetype="pdf") as doc:
        page_count = len(doc)

    st.info(f"📎 {uploaded.name}　|　{size_mb:.1f} MB　|　{page_count} 页")

    if st.button("🚀 开始翻译", type="primary", use_container_width=True):
        progress_bar = st.progress(0.0)
        status_box   = st.empty()

        with tempfile.TemporaryDirectory() as tmpdir:
            src_path = os.path.join(tmpdir, "input.pdf")
            out_path = os.path.join(tmpdir, "output.pdf")

            with open(src_path, "wb") as f:
                f.write(uploaded.getvalue())

            # detect font
            status_box.text("检测系统中文字体…")
            try:
                font_path = find_cjk_font()
                status_box.text(f"字体：{Path(font_path).name}")
            except RuntimeError as e:
                st.error(str(e))
                st.stop()

            # build translator
            if "Ollama" in method:
                translate_fn = make_translator(
                    "ollama", ollama_url=ollama_url, model=ollama_model
                )
            else:
                translate_fn = make_translator("bing")

            # progress callback
            def on_progress(page_num, total, msg):
                progress_bar.progress(page_num / total)
                status_box.text(msg)

            try:
                process_pdf(
                    src_path, out_path, font_path,
                    translate_fn,
                    min_coverage=min_cov,
                    progress_cb=on_progress,
                )
                progress_bar.progress(1.0)
                status_box.success("✅ 翻译完成！")

                out_name = Path(uploaded.name).stem + "_中文.pdf"
                with open(out_path, "rb") as f:
                    st.download_button(
                        label="⬇️ 下载中文 PDF",
                        data=f.read(),
                        file_name=out_name,
                        mime="application/pdf",
                        type="primary",
                        use_container_width=True,
                    )

            except Exception as exc:
                st.error(f"处理出错：{exc}")
                import traceback
                with st.expander("错误详情"):
                    st.code(traceback.format_exc())
