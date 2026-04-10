import base64
import json
from typing import Any, Dict, Optional

from urllib import error, request


DEFAULT_BASE_URL = "https://wcnb.ai"
DEFAULT_MODEL = "gemini-3-pro-image-preview"


def _extract_image_base64(result: Dict[str, Any]) -> Optional[str]:
    """
    兼容多种返回结构，提取首张图片的 base64 数据。
    """
    # Gemini 风格返回：candidates -> content -> parts -> inline_data/data
    candidates = result.get("candidates", [])
    for cand in candidates:
        parts = cand.get("content", {}).get("parts", [])
        for part in parts:
            inline_data = part.get("inline_data") or part.get("inlineData")
            if inline_data and inline_data.get("data"):
                return inline_data["data"]

    # OpenAI 兼容风格返回：data[].b64_json
    data_list = result.get("data", [])
    if isinstance(data_list, list) and data_list:
        first = data_list[0]
        if isinstance(first, dict) and first.get("b64_json"):
            return first["b64_json"]

    return None


def generate_image(prompt: str, api_key: str, base_url: str = DEFAULT_BASE_URL) -> Dict[str, Any]:
    """
    调用 wcnb.ai 的 gemini-3-pro-image-preview 进行生图。
    """
    url = f"{base_url.rstrip('/')}/v1beta/models/{DEFAULT_MODEL}:generateContent"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }

    body = json.dumps(payload).encode("utf-8")
    req = request.Request(url=url, data=body, headers=headers, method="POST")
    with request.urlopen(req, timeout=120) as resp:
        result = json.loads(resp.read().decode("utf-8"))

    image_b64 = _extract_image_base64(result)
    if not image_b64:
        return {
            "success": False,
            "error": "接口返回成功，但未解析到图片数据",
            "raw_response": result,
        }

    return {
        "success": True,
        "model": DEFAULT_MODEL,
        "image_base64": image_b64,
        "image_data_uri": f"data:image/png;base64,{image_b64}",
    }


def main(args: Dict[str, Any]) -> Dict[str, Any]:
    """
    Coze 代码节点入口：
    输入:
      - api_key (必填): 用户密钥
      - prompt  (必填): 生图提示词
      - base_url(可选): 默认 https://wcnb.ai
    """
    params = args.get("params", {}) if isinstance(args, dict) else {}
    # 兼容部分 Coze 节点直接把字段放在 args 顶层
    if isinstance(args, dict):
        merged = dict(args)
        merged.update(params if isinstance(params, dict) else {})
        params = merged
    api_key = (params.get("api_key") or "").strip()
    prompt = (params.get("prompt") or "").strip()
    base_url = (params.get("base_url") or DEFAULT_BASE_URL).strip()

    if not api_key:
        return {"success": False, "error": "缺少 api_key，请在输入中提供密钥"}
    # HTTP Authorization 头只能用 Latin-1；填中文占位符会触发 latin-1 encode 错误
    try:
        api_key.encode("latin-1")
    except UnicodeEncodeError:
        return {
            "success": False,
            "error": "api_key 不能包含中文等非 ASCII 字符，请粘贴 wcnb 控制台复制的真实令牌，勿使用「你的密钥」等占位文字",
        }
    if not prompt:
        return {"success": False, "error": "缺少 prompt，请在输入中提供提示词"}

    try:
        result = generate_image(prompt=prompt, api_key=api_key, base_url=base_url)
        if not result.get("success"):
            return result

        # 可选：返回图片字节大小，便于调试
        image_bytes = base64.b64decode(result["image_base64"])
        result["image_bytes_len"] = len(image_bytes)
        return result
    except error.HTTPError as e:
        detail = ""
        try:
            detail = e.read().decode("utf-8")
        except Exception:
            detail = str(e)
        return {"success": False, "error": f"HTTPError: {e}", "detail": detail}
    except error.URLError as e:
        return {"success": False, "error": f"URLError: {e}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def handler(args: Any) -> Dict[str, Any]:
    """
    Coze 插件/代码工具默认入口（报错 function ... not found 时通常是缺少此函数）。
    支持：args.input 为参数字典，或与 main 相同的 dict。
    """
    if args is None:
        return main({"params": {}})
    inp: Dict[str, Any] = {}
    if hasattr(args, "input"):
        raw = getattr(args, "input", None)
        if isinstance(raw, dict):
            inp = raw
        elif raw is not None and hasattr(raw, "__dict__"):
            inp = dict(raw.__dict__)
    elif isinstance(args, dict):
        inp = args.get("input") if "input" in args else args
        if not isinstance(inp, dict):
            inp = args
    return main({"params": inp if isinstance(inp, dict) else {}})

