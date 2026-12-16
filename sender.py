#!/usr/bin/env python3
"""Envia e-mails personalizados para as empresas do empresas.csv."""
import csv
import os
import smtplib
import time
from email.message import EmailMessage
from pathlib import Path

BASE = Path(__file__).parent

def carregar_env():
    """Lê o arquivo .env (CHAVE=valor) e joga nas variáveis de ambiente."""
    env_file = BASE / ".env"
    if not env_file.exists():
        raise SystemExit("Crie o arquivo .env antes de rodar (use .env.example como base).")
    for linha in env_file.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha and not linha.startswith("#") and "=" in linha:
            chave, valor = linha.split("=", 1)
            os.environ.setdefault(chave.strip(), valor.strip())

def main():
    carregar_env()
    meu_email = os.environ["SMTP_USER"]
    senha_app = os.environ["SMTP_PASSWORD"]
    meu_nome = os.environ["MEU_NOME"]
    meu_contato = os.environ["MEU_CONTATO"]

    # 1. Escolhe o padrão de MSG no terminal
    opcao = input("Qual template usar? (Escolha entre numeros 1, 2, 3...)")
    modelo = (BASE / "templates" / f"template-texto{opcao}.txt").read_text(encoding="utf-8")
    
    # 2. Lê as empresas do CSV
    with (BASE / "empresas.csv").open(encoding="utf-8") as f:
        empresas = list(csv.DictReader(f))

    # 3. Decide se é só simulação ou envio real
    enviar = input(f"Enviar de verdade para {len(empresas)} empresa(s)? (s/N): ").strip().lower() == "s"
    if enviar and not senha_app:
        raise SystemExit("Preencha SMTP_PASSWORD no arquivo .env.")

    # 4. Monta e (se confirmado) envia cada e-mail
    smtp = smtplib.SMTP_SSL("smtp.gmail.com", 465) if enviar else None
    if smtp:
        smtp.login(meu_email, senha_app)

    try:
        for i, emp in enumerate(empresas):
            texto = modelo.format(nome=emp["nome"], meu_nome=meu_nome, meu_contato=meu_contato)
            assunto, corpo = texto.split("\n", 1)

            msg = EmailMessage()
            msg["From"] = f"{meu_nome} <{meu_email}>"
            msg["To"] = emp["email"]
            msg["Subject"] = assunto.removeprefix("Assunto:").strip()
            msg.set_content(corpo.strip() + "\n")

            if enviar:
                smtp.send_message(msg)
                print(f"[ENVIADO] {emp['nome']} <{emp['email']}>")
                if i < len(empresas) - 1:
                    time.sleep(30)  # pausa simples para evitar bloqueio
            else:
                print(f"\n[SIMULAÇÃO] Para: {msg['To']} | Assunto: {msg['Subject']}")
                print(msg.get_body().get_content())
    finally:
        if smtp:
            smtp.quit()


if __name__ == "__main__":
    main()


