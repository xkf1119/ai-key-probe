"""ai-key-probe：快速检查 AI 服务商的 API Key 是否仍然有效。"""
import os
import sys
import urllib.error
import urllib.request

PROVIDERS = {
    "openai": ("OPENAI_API_KEY", "https://api.openai.com/v1/models",
               lambda k: {"Authorization": f"Bearer {k}"}),
    "anthropic": ("ANTHROPIC_API_KEY", "https://api.anthropic.com/v1/models",
                  lambda k: {"x-api-key": k, "anthropic-version": "2023-06-01"}),
    "groq": ("GROQ_API_KEY", "https://api.groq.com/openai/v1/models",
             lambda k: {"Authorization": f"Bearer {k}"}),
}


def probe(url, headers):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return f"OK ({resp.status})"
    except urllib.error.HTTPError as err:
        return "INVALID" if err.code in (401, 403) else f"HTTP {err.code}"
    except Exception as err:
        return f"UNREACHABLE ({type(err).__name__})"


def main():
    results = []
    for name, (env, url, make_headers) in PROVIDERS.items():
        key = os.environ.get(env, "").strip()
        status = "MISSING" if not key else probe(url, make_headers(key))
        results.append((name, env, status))
    width = max(len(n) for n, _, _ in results)
    for name, env, status in results:
        print(f"{name:<{width}}  {env:<20}  {status}")
    return 0 if all(s.startswith("OK") for _, _, s in results) else 1


if __name__ == "__main__":
    sys.exit(main())