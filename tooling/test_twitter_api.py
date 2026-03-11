#!/usr/bin/env python3
"""
Testa o acesso à Twitter/X API v2 usando credenciais do .env.
Requer: TWITTER_BEARER_TOKEN.
Uso: make test-twitter  ou  python3 tooling/test_twitter_api.py (a partir da raiz do projeto)
"""
import os
import sys
import urllib.request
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
    bearer = env.get("TWITTER_BEARER_TOKEN", "").strip()
    if not bearer:
        print("Erro: TWITTER_BEARER_TOKEN não está definido no .env")
        return 1
    # Endpoint público: obter usuário por username (não consome writes)
    url = "https://api.twitter.com/2/users/by/username/twitter"
    try:
        req = urllib.request.Request(
            url,
            headers={"Authorization": f"Bearer {bearer}"},
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode() if e.fp else ""
        print(f"Erro HTTP {e.code}: {e.reason}")
        if body:
            try:
                err = json.loads(body)
                print(err.get("detail", body)[:500])
            except Exception:
                print(body[:500])
        return 1
    except OSError as e:
        print(f"Erro de rede: {e}")
        return 1
    inner = data.get("data", {})
    if not inner:
        print("Resposta inesperada (sem 'data'):", json.dumps(data, indent=2))
        return 1
    print("OK — Twitter/X API v2 acessível.")
    print(f"  Username: {inner.get('username', 'N/A')}")
    print(f"  ID: {inner.get('id', 'N/A')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
