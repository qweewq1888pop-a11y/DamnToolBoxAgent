# Damn ToolBox Agent

Qwen3-4B-Instruct-2507 modeli ile çalışan, AI Agent uygulaması.

## Özellikler

- 🌐 **Web Arama** - DuckDuckGo ile internette arama
- 📄 **Dosya Okuma/Yazma** - Yerel dosya işlemleri
- ⚡ **Komut Çalıştırma** - Windows (PowerShell) ve Linux (bash) desteği
- 📁 **Dizin Listeleme** - Klasör içeriği görüntüleme
- 💬 **Modern UI** - Koyu tema, responsive tasarım

## Kurulum

### 1. Gereksinimleri Yükle

```
pip install -r requirements.txt
```
## Teşekkürler (Acknowledgments)

Bu proje aşağıdaki harika açık kaynak projeleri ve ekipleri sayesinde mümkün olmuştur:

- **Model:** [Qwen Team (Alibaba Cloud)](https://github.com/QwenLM/Qwen) - Qwen3-4B-Instruct mimarisi için.
- **Model Optimizasyonu:** [Unsloth AI](https://github.com/unslothai/unsloth) - Modeli GGUF formatına dönüştüren ve %2-3 kat daha hızlı çıkarım (inference) sağlayan optimizasyonları için.
- **Inference:** [llama.cpp](https://github.com/ggerganov/llama.cpp) ve [llama-cpp-python](https://github.com/abetlen/llama-cpp-python).
- **Backend:** [FastAPI](https://fastapi.tiangolo.com/) ve [Pydantic](https://docs.pydantic.dev/). ve  [Uvicorn](https://uvicorn.dev/).
- **Arama:** [duckduckgo-search](https://github.com/deedy5/duckduckgo_search).
- **Tipografi:** [Inter Font Family](https://rsms.me/inter/).
- 
### 3. Model İndir

GGUF model dosyasını şu konumlardan birine koy:
- Proje dizini: `./model.gguf`
- Models klasörü: `./models/model.gguf`
- Ortam değişkeni: `MODEL_PATH=/path/to/model.gguf`

```
# HuggingFace'den indir
pip install huggingface-hub
huggingface-cli download unsloth/Qwen3-4B-Instruct-2507-GGUF \
    Qwen3-4B-Instruct-2507-UD-Q6_K_XL.gguf --local-dir .
```

### 4. Çalıştır

```
python server.py
```

Tarayıcıda aç: **http://localhost:8000**

## Lisans

GPL v3 - Detaylar için [LICENSE](LICENSE) dosyasına bakın.
