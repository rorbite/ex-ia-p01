#!/usr/bin/env python3
"""
Lê FACEBOOK_APP_ID e FACEBOOK_APP_SECRET do .env,
solicita um App Access Token ao Facebook e atualiza FACEBOOK_ACCESS_TOKEN no .env.
Uso: make facebook-token  ou  python3 tooling/get_facebook_token.py (a partir da raiz do projeto)
"""
import os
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


def save_env(path, updates):
    with open(path, "r") as f:
        lines = f.readlines()
    out = []
    done = set(updates.keys())
    for line in lines:
        for key, value in updates.items():
            if line.strip().startswith(key + "="):
                out.append(f"{key}={value}\n")
                done.discard(key)
                break
        else:
            out.append(line)
    for key in done:
        out.append(f"{key}={updates[key]}\n")
    with open(path, "w") as f:
        f.writelines(out)


def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(base)
    env_path = os.path.join(base, ".env")
    env = load_env(env_path)
    app_id = env.get("FACEBOOK_APP_ID", "").strip()
    app_secret = env.get("FACEBOOK_APP_SECRET", "").strip()
    if not app_id or not app_secret:
        print("Erro: FACEBOOK_APP_ID e FACEBOOK_APP_SECRET devem estar definidos no .env")
        return 1
    url = (
        "https://graph.facebook.com/oauth/access_token?"
        + urllib.parse.urlencode({
            "client_id": app_id,
            "client_secret": app_secret,
            "grant_type": "client_credentials",
        })
    )
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())
    token = data.get("access_token")
    if not token:
        print("Resposta inesperada:", data)
        return 1
    save_env(env_path, {"FACEBOOK_ACCESS_TOKEN": token})
    print("App Access Token obtido e salvo em .env (FACEBOOK_ACCESS_TOKEN).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
