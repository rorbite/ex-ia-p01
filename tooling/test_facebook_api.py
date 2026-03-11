#!/usr/bin/env python3
"""
Testa o acesso à Facebook Graph API usando credenciais do .env.
Requer: FACEBOOK_ACCESS_TOKEN (e opcionalmente FACEBOOK_APP_ID, FACEBOOK_APP_SECRET).
Uso: make test-facebook  ou  python3 tooling/test_facebook_api.py (a partir da raiz do projeto)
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
    token = env.get("FACEBOOK_ACCESS_TOKEN", "").strip()
    if not token:
        print("Erro: FACEBOOK_ACCESS_TOKEN não está definido no .env")
        print("Execute: make facebook-token")
        return 1
    url = (
        "https://graph.facebook.com/v21.0/debug_token?"
        + urllib.parse.urlencode({
            "input_token": token,
            "access_token": token,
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
            print(body[:500])
        return 1
    except OSError as e:
        print(f"Erro de rede: {e}")
        return 1
    inner = data.get("data", {})
    if not inner.get("is_valid"):
        print("Token inválido ou expirado. Resposta:", json.dumps(data, indent=2))
        return 1
    app_id = inner.get("application", "N/A")
    print("OK — Facebook Graph API acessível.")
    print(f"  App ID: {app_id}")
    print(f"  Token válido: {inner.get('is_valid')}")
    if inner.get("expires_at"):
        print(f"  Expira em: {inner.get('expires_at')} (0 = não expira)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
