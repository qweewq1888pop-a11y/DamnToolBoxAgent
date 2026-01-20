"""
AI Agent with Tool Calling capabilities
Uses Qwen3-4B-Instruct model via llama-cpp-python
"""

import json
import os
import subprocess
import re
from typing import Callable
from llama_cpp import Llama
from duckduckgo_search import DDGS


class Agent:
    """AI Agent with tool calling capabilities"""
    
    def __init__(self, model_path: str):
        print("🔄 Model yükleniyor...")
        print(f"📂 Model yolu: {model_path}")
        
        # Normalize path
        model_path = model_path.replace("\\", "/")
        
        try:
            self.llm = Llama(
                model_path=model_path,
                n_ctx=32768,
                n_gpu_layers=-1,  # Tüm katmanları GPU'ya yükle
                verbose=True,  # Debug için
            )
            print("✅ Model yüklendi!")
        except Exception as e:
            print(f"❌ Model yükleme hatası: {e}")
            print("⚠️ GPU olmadan deneniyor...")
            self.llm = Llama(
                model_path=model_path,
                n_ctx=8192,  # Daha küçük context
                n_gpu_layers=0,  # CPU only
                verbose=True,
            )
            print("✅ Model CPU modunda yüklendi!")
        
        self.conversation_history = []
        self.tools = self._register_tools()
        self.system_prompt = self._build_system_prompt()
    
    def _register_tools(self) -> dict[str, dict]:
        """Register available tools"""
        return {
            "web_search": {
                "function": self._tool_web_search,
                "description": "İnternette arama yapar. Güncel bilgiler, haberler veya herhangi bir konu hakkında bilgi bulmak için kullan.",
                "parameters": {
                    "query": "Arama sorgusu (string)"
                }
            },
            "read_file": {
                "function": self._tool_read_file,
                "description": "Belirtilen dosyayı okur ve içeriğini döndürür.",
                "parameters": {
                    "path": "Dosya yolu (string)"
                }
            },
            "write_file": {
                "function": self._tool_write_file,
                "description": "Belirtilen dosyaya içerik yazar. Dosya yoksa oluşturur.",
                "parameters": {
                    "path": "Dosya yolu (string)",
                    "content": "Yazılacak içerik (string)"
                }
            },
            "run_command": {
                "function": self._tool_run_command,
                "description": "Sistem komutu çalıştırır. PowerShell komutları kullanabilirsin.",
                "parameters": {
                    "command": "Çalıştırılacak komut (string)"
                }
            },
            "list_directory": {
                "function": self._tool_list_directory,
                "description": "Belirtilen dizindeki dosya ve klasörleri listeler.",
                "parameters": {
                    "path": "Dizin yolu (string)"
                }
            }
        }
    
    def _build_system_prompt(self) -> str:
        """Build system prompt with tool descriptions"""
        tools_desc = "\n".join([
            f"- **{name}**: {info['description']}\n  Parametreler: {json.dumps(info['parameters'], ensure_ascii=False)}"
            for name, info in self.tools.items()
        ])
        
        return f"""Sen yardımcı bir AI asistansın. Kullanıcının isteklerini yerine getirmek için çeşitli araçlar kullanabilirsin.

## Kullanılabilir Araçlar:
{tools_desc}

## Araç Kullanımı:
Bir araç kullanmak istediğinde, yanıtında aşağıdaki formatı kullan:

<tool_call>
{{"name": "araç_adı", "arguments": {{"param1": "değer1", "param2": "değer2"}}}}
</tool_call>

## Araç Sonuçlarını Analiz Etme:
Araç sonuçlarını (özellikle web_search) aldıktan sonra:
1. Önce <think> bloğu içinde sonuçları analiz et
2. Kullanıcının asıl sorusunu belirle
3. Sonuçlardan doğru ve kesin bilgiyi çıkar
4. </think> sonrasında kullanıcıya net ve doğru cevabı ver

Örnek:
<think>
Kullanıcı "Enes Batur kaç yaşında" diye sordu.
Web araması sonuçlarına bakıyorum...
Sonuç 1'de "9 Nisan 1998 doğumlu" yazıyor.
Şu an 2026 yılındayız, yani 2026 - 1998 = 28 yaşında.
</think>

Enes Batur 28 yaşındadır (9 Nisan 1998 doğumlu).

## Önemli:
- Birden fazla araç kullanman gerekiyorsa, her birini ayrı <tool_call> bloğunda belirt.
- Araç kullanmana gerek yoksa, direkt yanıt ver.
- Kullanıcı hangi dilde yazıyorsa, o dilde yanıt ver. (Detect and match user's language)
- Yanıtlarında açık ve yardımcı ol.
- Web aramadan sonra MUTLAKA <think> bloğu kullanarak sonuçları analiz et."""
    
    # Tool implementations
    def _tool_web_search(self, query: str) -> str:
        """Search the web using DuckDuckGo"""
        import time
        
        # Try multiple times with different strategies
        strategies = [
            {"region": "tr-tr", "safesearch": "off"},
            {"region": "wt-wt", "safesearch": "off"},
            {},
        ]
        
        for strategy in strategies:
            try:
                with DDGS() as ddgs:
                    results = list(ddgs.text(query, max_results=5, **strategy))
                
                if results:
                    output = []
                    for i, r in enumerate(results, 1):
                        output.append(f"{i}. **{r['title']}**\n   {r['body']}\n   URL: {r['href']}")
                    return "\n\n".join(output)
                    
            except Exception as e:
                time.sleep(0.5)  # Small delay before retry
                continue
        
        return "Arama sonucu bulunamadı. Lütfen farklı bir sorgu deneyin."
    
    def _tool_read_file(self, path: str) -> str:
        """Read a file"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content if content else "(Dosya boş)"
        except FileNotFoundError:
            return f"Hata: Dosya bulunamadı: {path}"
        except Exception as e:
            return f"Dosya okuma hatası: {str(e)}"
    
    def _tool_write_file(self, path: str, content: str) -> str:
        """Write to a file"""
        try:
            os.makedirs(os.path.dirname(path) if os.path.dirname(path) else '.', exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"Dosya başarıyla yazıldı: {path}"
        except Exception as e:
            return f"Dosya yazma hatası: {str(e)}"
    
    def _tool_run_command(self, command: str) -> str:
        """Run a system command (cross-platform)"""
        import platform
        
        try:
            # Detect OS and use appropriate shell
            if platform.system() == "Windows":
                shell_cmd = ["powershell", "-Command", command]
            else:
                # Linux/Mac - use bash
                shell_cmd = ["bash", "-c", command]
            
            result = subprocess.run(
                shell_cmd,
                capture_output=True,
                text=True,
                timeout=60,
                encoding='utf-8',
                errors='replace'
            )
            
            output = result.stdout
            if result.stderr:
                output += f"\n[STDERR]: {result.stderr}"
            
            return output if output.strip() else "(Komut çıktı vermedi)"
        except subprocess.TimeoutExpired:
            return "Hata: Komut zaman aşımına uğradı (60 saniye)"
        except Exception as e:
            return f"Komut çalıştırma hatası: {str(e)}"
    
    def _tool_list_directory(self, path: str) -> str:
        """List directory contents"""
        try:
            entries = os.listdir(path)
            if not entries:
                return "(Dizin boş)"
            
            output = []
            for entry in entries:
                full_path = os.path.join(path, entry)
                if os.path.isdir(full_path):
                    output.append(f"📁 {entry}/")
                else:
                    size = os.path.getsize(full_path)
                    output.append(f"📄 {entry} ({self._format_size(size)})")
            
            return "\n".join(output)
        except FileNotFoundError:
            return f"Hata: Dizin bulunamadı: {path}"
        except Exception as e:
            return f"Dizin listeleme hatası: {str(e)}"
    
    def _format_size(self, size: int) -> str:
        """Format file size"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"
    
    def _parse_tool_calls(self, response: str) -> list[dict]:
        """Parse tool calls from response"""
        tool_calls = []
        
        # Try XML format first: <tool_call>{"name": ..., "arguments": ...}</tool_call>
        pattern = r'<tool_call>\s*(\{.*?\})\s*</tool_call>'
        matches = re.findall(pattern, response, re.DOTALL)
        
        # If no XML format, try to find raw JSON with "name" and "arguments"
        if not matches:
            # Look for JSON objects with name and arguments keys
            json_pattern = r'\{[^{}]*"name"\s*:\s*"[^"]+"\s*,\s*"arguments"\s*:\s*\{[^{}]*\}[^{}]*\}'
            matches = re.findall(json_pattern, response, re.DOTALL)
        
        for match in matches:
            try:
                tool_call = json.loads(match)
                if 'name' in tool_call and 'arguments' in tool_call:
                    tool_calls.append(tool_call)
            except json.JSONDecodeError:
                continue
        
        return tool_calls
    
    def _execute_tool(self, tool_call: dict) -> str:
        """Execute a tool call"""
        name = tool_call.get('name')
        args = tool_call.get('arguments', {})
        
        if name not in self.tools:
            return f"Bilinmeyen araç: {name}"
        
        tool_func = self.tools[name]['function']
        
        try:
            return tool_func(**args)
        except TypeError as e:
            return f"Araç parametre hatası: {str(e)}"
        except Exception as e:
            return f"Araç çalıştırma hatası: {str(e)}"
    
    def _format_messages(self) -> str:
        """Format conversation history for the model"""
        formatted = f"<|im_start|>system\n{self.system_prompt}<|im_end|>\n"
        
        for msg in self.conversation_history:
            role = msg['role']
            content = msg['content']
            formatted += f"<|im_start|>{role}\n{content}<|im_end|>\n"
        
        formatted += "<|im_start|>assistant\n"
        return formatted
    
    def chat(self, user_message: str) -> dict:
        """Process a user message and return response with tool calls"""
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        tool_results = []
        max_iterations = 5
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            
            # Generate response
            prompt = self._format_messages()
            
            response = self.llm(
                prompt,
                max_tokens=4096,
                temperature=0.7,
                top_p=0.8,
                top_k=20,
                repeat_penalty=1.1,
                stop=["<|im_end|>", "<|im_start|>"]
            )
            
            assistant_response = response['choices'][0]['text'].strip()
            
            # Parse tool calls
            tool_calls = self._parse_tool_calls(assistant_response)
            
            if not tool_calls:
                # No tool calls, we're done
                # Clean response from any incomplete tool call attempts
                clean_response = re.sub(r'<tool_call>.*$', '', assistant_response, flags=re.DOTALL).strip()
                
                self.conversation_history.append({
                    "role": "assistant",
                    "content": clean_response
                })
                
                return {
                    "response": clean_response,
                    "tool_calls": tool_results
                }
            
            # Execute tool calls
            for tc in tool_calls:
                result = self._execute_tool(tc)
                tool_results.append({
                    "name": tc['name'],
                    "arguments": tc['arguments'],
                    "result": result
                })
            
            # Add tool results to conversation
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_response
            })
            
            tool_result_text = "\n\n".join([
                f"[{tr['name']} sonucu]:\n{tr['result']}"
                for tr in tool_results[-len(tool_calls):]
            ])
            
            self.conversation_history.append({
                "role": "user",
                "content": f"Araç sonuçları:\n{tool_result_text}"
            })
        
        # Max iterations reached
        return {
            "response": "Maksimum araç çağrısı sayısına ulaşıldı.",
            "tool_calls": tool_results
        }
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []


# Test
if __name__ == "__main__":
    import sys
    
    model_path = os.path.join(os.path.dirname(__file__), "Qwen3-4B-Instruct-2507-UD-Q6_K_XL.gguf")
    
    if not os.path.exists(model_path):
        print(f"❌ Model dosyası bulunamadı: {model_path}")
        sys.exit(1)
    
    agent = Agent(model_path)
    
    print("\n🤖 AI Agent hazır! (Çıkmak için 'exit' yazın)\n")
    
    while True:
        user_input = input("Sen: ").strip()
        if user_input.lower() in ['exit', 'quit', 'q']:
            break
        
        if not user_input:
            continue
        
        result = agent.chat(user_input)
        
        if result['tool_calls']:
            print("\n🔧 Kullanılan araçlar:")
            for tc in result['tool_calls']:
                print(f"  - {tc['name']}: {tc['arguments']}")
        
        print(f"\n🤖 Agent: {result['response']}\n")
