# Damn ToolBox Agent

Qwen3-4B-Instruct-2507 modeli ile çalışan, GPU destekli AI Agent uygulaması.

## Özellikler

- 🌐 **Web Arama** - DuckDuckGo ile internette arama
- 📄 **Dosya Okuma/Yazma** - Yerel dosya işlemleri
- ⚡ **Komut Çalıştırma** - Windows (PowerShell) ve Linux (bash) desteği
- 📁 **Dizin Listeleme** - Klasör içeriği görüntüleme
- 🎮 **GPU Hızlandırma** - CUDA desteği ile hızlı inference
- 💬 **Modern UI** - Koyu tema, responsive tasarım

## Kurulum

### 1. Gereksinimleri Yükle

```bash
pip install -r requirements.txt
```

### 2. CUDA Destekli llama-cpp-python (GPU için)

**Windows:**
```powershell
$env:CMAKE_ARGS = "-DGGML_CUDA=on"
pip install llama-cpp-python --no-cache-dir
```

**Linux:**
```bash
CMAKE_ARGS="-DGGML_CUDA=on" pip install llama-cpp-python --no-cache-dir
```

### 3. Model İndir

GGUF model dosyasını şu konumlardan birine koy:
- Proje dizini: `./model.gguf`
- Models klasörü: `./models/model.gguf`
- Ortam değişkeni: `MODEL_PATH=/path/to/model.gguf`

```bash
# HuggingFace'den indir
pip install huggingface-hub
huggingface-cli download unsloth/Qwen3-4B-Instruct-2507-GGUF \
    Qwen3-4B-Instruct-2507-UD-Q6_K_XL.gguf --local-dir .
```

### 4. Çalıştır

```bash
python server.py
```

Tarayıcıda aç: **http://localhost:8000**

## Platform Desteği

| Platform | Durum |
|----------|-------|
| Windows | ✅ PowerShell |
| Linux | ✅ Bash |
| macOS | ✅ Bash |

## Lisans

GPL v3 - Detaylar için [LICENSE](LICENSE) dosyasına bakın.
