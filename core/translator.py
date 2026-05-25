"""Translation backends: Bing (no key) and Ollama (local)."""
import time
from typing import Literal


def translate_bing(text: str, chunk_size: int = 900) -> str:
    """Translate via Bing web API using the `translators` library (no API key)."""
    try:
        import translators as ts
    except ImportError:
        raise ImportError("Run: pip install translators")

    text = text.strip()
    if len(text) < 5:
        return text

    if len(text) <= chunk_size:
        return ts.translate_text(
            text, translator="bing", from_language="en", to_language="zh"
        )

    # Split long text at sentence boundaries
    chunks, buf = [], ""
    for sentence in text.replace("\n", " ").split(". "):
        sentence = sentence.strip()
        if not sentence:
            continue
        if len(buf) + len(sentence) > chunk_size and buf:
            chunks.append(buf.strip())
            buf = sentence + ". "
        else:
            buf += sentence + ". "
    if buf.strip():
        chunks.append(buf.strip())

    results = []
    for chunk in chunks:
        try:
            results.append(
                ts.translate_text(
                    chunk, translator="bing", from_language="en", to_language="zh"
                )
            )
            time.sleep(0.3)
        except Exception:
            results.append(chunk)   # keep original on failure

    return "\n".join(results)


def translate_ollama(
    text: str,
    ollama_url: str = "http://localhost:11434",
    model: str = "qwen2.5:3b",
) -> str:
    """Translate via a local Ollama instance."""
    import requests

    prompt = f"Translate the following English text to Chinese. Output ONLY the Chinese translation:\n\n{text}"
    resp = requests.post(
        f"{ollama_url.rstrip('/')}/api/generate",
        json={"model": model, "prompt": prompt, "stream": False},
        timeout=300,
    )
    resp.raise_for_status()
    result = resp.json().get("response", "").strip()
    return result or text


def make_translator(method: str = "bing", **kwargs):
    """Return a translate(text) -> str callable."""
    if method == "bing":
        return translate_bing
    elif method == "ollama":
        url   = kwargs.get("ollama_url", "http://localhost:11434")
        model = kwargs.get("model", "qwen2.5:3b")
        return lambda text: translate_ollama(text, ollama_url=url, model=model)
    else:
        raise ValueError(f"Unknown method: {method!r}. Use 'bing' or 'ollama'.")
