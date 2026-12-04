import json
from urllib.error import URLError
from urllib.request import Request, urlopen


def generate(messages):
    roles = {"system": "system", "human": "user"}
    payload = {
        "model": "qwen2.5:7b",
        "messages": [
            {"role": roles[message.type], "content": message.content}
            for message in messages
        ],
        "stream": False,
        "options": {"temperature": 0, "num_ctx": 8192},
    }
    request = Request(
        "http://127.0.0.1:11434/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=300) as response:
            result = json.load(response)
    except URLError as error:
        raise RuntimeError(f"Не удалось подключиться к Ollama: {error.reason}") from error

    return result["message"]["content"]
