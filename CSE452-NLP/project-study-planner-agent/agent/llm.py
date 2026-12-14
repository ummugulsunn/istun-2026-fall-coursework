"""Language model backends. Both take chat messages plus tool schemas and return the raw model text."""
import json
import os
import re
import urllib.request

LOCAL_MODEL = "mlx-community/Qwen3-4B-4bit"


class LocalLLM:
    """Qwen3-4B running on this computer with Apple MLX. No API key and no internet needed after the download."""

    def __init__(self, name: str = LOCAL_MODEL):
        from mlx_lm import load
        self.name = name
        self.model, self.tokenizer = load(name)
        self.caches = {}   # one prompt cache for tool decisions and one for the other prompts

    def chat(self, messages: list[dict], tools: list[dict] | None = None, max_tokens: int = 700) -> str:
        from mlx_lm import generate
        from mlx_lm.models.cache import make_prompt_cache, trim_prompt_cache
        prompt = self.tokenizer.apply_chat_template(
            messages, tools=tools, add_generation_prompt=True, enable_thinking=False)
        # Reuse the part of the prompt that was already processed in the last call. This makes the loop much faster.
        key = bool(tools)
        cache, seen = self.caches.get(key) or (make_prompt_cache(self.model), [])
        same = 0
        while same < min(len(seen), len(prompt) - 1) and seen[same] == prompt[same]:
            same += 1
        if cache[0].offset > same:
            trim_prompt_cache(cache, cache[0].offset - same)
        self.caches[key] = (cache, list(prompt))
        # The default sampler is greedy (temperature 0), so the same request gives the same decisions.
        return generate(self.model, self.tokenizer, prompt=prompt[same:], max_tokens=max_tokens,
                        prompt_cache=cache).strip()


class ServerLLM:
    """Any OpenAI-compatible server, for example Ollama or mlx_lm.server. For computers without Apple silicon."""

    def __init__(self, url: str, name: str):
        self.url, self.name = url.rstrip("/") + "/chat/completions", name

    def chat(self, messages: list[dict], tools: list[dict] | None = None, max_tokens: int = 700) -> str:
        body = {"model": self.name, "messages": messages, "temperature": 0, "max_tokens": max_tokens,
                "chat_template_kwargs": {"enable_thinking": False}}
        if tools:
            body["tools"] = tools
        request = urllib.request.Request(self.url, json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=180) as response:
            message = json.load(response)["choices"][0]["message"]
        text = message.get("content") or ""
        for call in message.get("tool_calls") or []:  # back to the same text format as the local model
            args = call["function"]["arguments"]
            args = json.loads(args) if isinstance(args, str) else args
            text += f"\n<tool_call>{json.dumps({'name': call['function']['name'], 'arguments': args})}</tool_call>"
        return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()


def load_llm():
    """LLM_URL and LLM_MODEL select a server; otherwise the local model is used."""
    if os.environ.get("LLM_URL"):
        return ServerLLM(os.environ["LLM_URL"], os.environ.get("LLM_MODEL", "qwen3:4b"))
    return LocalLLM()
