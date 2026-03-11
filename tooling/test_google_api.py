#!/usr/bin/env python3
"""
Testa o acesso à Google Custom Search API usando credenciais do .env.
Requer: GOOGLE_API_KEY e GOOGLE_CSE_ID (ambos para Custom Search API).
Uso: make test-google  ou  python3 tooling/test_google_api.py (a partir da raiz do projeto)
"""
import os
import sys
import urllib.request
import urllib.parse
import json


def load_env(path=".env"):
    env = {}
    if not os.path.exists(path):
        return env
    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    return env


def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(base)
    env = load_env(os.path.join(base, ".env"))
    api_key = env.get("GOOGLE_API_KEY", "").strip()
    cse_id = env.get("GOOGLE_CSE_ID", "").strip()
    if not api_key:
        print("Erro: GOOGLE_API_KEY não está definido no .env")
        print("Crie uma API key no Google Cloud Console (Custom Search API) e defina GOOGLE_API_KEY.")
        return 1
    if not cse_id:
        print("Erro: GOOGLE_CSE_ID não está definido no .env")
        print("Use o Search Engine ID (cx) do seu Programmable Search Engine.")
        return 1
    url = (
        "https://www.googleapis.com/customsearch/v1?"
        + urllib.parse.urlencode({
            "key": api_key,
            "cx": cse_id,
            "q": "test",
        })
    )
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode() if e.fp else ""
        print(f"Erro HTTP {e.code}: {e.reason}")
        if body:
            try:
                err = json.loads(body)
                msg = err.get("error", {}).get("message", body)
                print(msg[:500])
            except Exception:
                print(body[:500])
        return 1
    except OSError as e:
        print(f"Erro de rede: {e}")
        return 1
    if "error" in data:
        print("Resposta com erro:", data.get("error", {}).get("message", data))
        return 1
    total = data.get("searchInformation", {}).get("totalResults", "0")
    print("OK — Google Custom Search API acessível.")
    print(f"  CSE ID: {cse_id}")
    print(f"  Resultados (q=test): {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
