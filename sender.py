#!/usr/bin/env python3
"""Envia e-mails personalizados para as empresas do empresas.csv."""
import argparse
import csv
import os
import smtplib
import time
from datetime import date, datetime
from email.message import EmailMessage
from pathlib import Path

BASE = Path(__file__).parent
EMPRESAS = BASE / "empresas.csv"  # lista de destinatários (colunas: nome,email)
ENVIADOS = BASE / "enviados.csv"  # histórico: quem já recebeu e quando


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


def carregar_empresas():
    if not EMPRESAS.exists():
        raise SystemExit("Crie o arquivo empresas.csv (colunas: nome,email) antes de rodar.")
    with EMPRESAS.open(encoding="utf-8") as f:
        # "if k" descarta colunas sem cabeçalho (linhas com mais colunas que o cabeçalho)
        return [{k: v for k, v in e.items() if k} for e in csv.DictReader(f) if e.get("email")]


def achar_curriculo():
    """PDF a anexar: CURRICULO do .env ou o único .pdf da pasta curriculos/."""
    caminho = os.environ.get("CURRICULO")
    if caminho:
        pdf = BASE / caminho
        if not pdf.is_file():
            raise SystemExit(f"Currículo não encontrado: {pdf}")
        return pdf
    pdfs = list((BASE / "curriculos").glob("*.pdf"))
    if len(pdfs) != 1:
        raise SystemExit(f"Deixe exatamente um PDF em curriculos/ (há {len(pdfs)}) "
                         "ou defina CURRICULO no .env.")
    return pdfs[0]


def carregar_enviados():
    """Retorna (e-mails que já receberam, quantos envios foram feitos hoje)."""
    if not ENVIADOS.exists():
        return set(), 0
    with ENVIADOS.open(encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    hoje = date.today().isoformat()
    enviados = {l["email"].lower() for l in linhas}
    return enviados, sum(1 for l in linhas if l["data"].startswith(hoje))


def registrar_envio(emp):
    novo = not ENVIADOS.exists()
    with ENVIADOS.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if novo:
            w.writerow(["email", "nome", "data"])
        w.writerow([emp["email"], emp["nome"], datetime.now().isoformat(timespec="seconds")])


def main():
    parser = argparse.ArgumentParser(description="Envia e-mails para as empresas do empresas.csv.")
    parser.add_argument("--limite", type=int, help="Máximo de e-mails nesta execução")
    parser.add_argument("--reenviar", action="store_true",
                        help="Inclui empresas que já receberam e-mail antes (padrão: pula)")
    args = parser.parse_args()
    if args.limite is not None and args.limite < 1:
        parser.error("--limite precisa ser 1 ou mais.")

    carregar_env()
    meu_email = os.environ["SMTP_USER"]
    senha_app = os.environ["SMTP_PASSWORD"]
    meu_nome = os.environ["MEU_NOME"]
    meu_contato = os.environ["MEU_CONTATO"]
    limite_diario = int(os.environ.get("LIMITE_DIARIO", "450"))  # Gmail comum: ~500/dia
    pausa = int(os.environ.get("PAUSA_SEGUNDOS", "30"))

    # 1. Escolhe o padrão de MSG no terminal
    opcao = input("Qual template usar? (Escolha entre numeros 1, 2, 3...)")
    modelo = (BASE / "templates" / f"template-texto{opcao}.txt").read_text(encoding="utf-8")
    
    # 2. Lê as empresas do CSV
    empresas = carregar_empresas()
    if not empresas:
        raise SystemExit("O empresas.csv não tem nenhuma empresa.")

    # 2b. Aplica os limites: pula quem já recebeu, respeita --limite e o limite diário
    ja_enviados, enviados_hoje = carregar_enviados()
    if not args.reenviar:
        antes = len(empresas)
        empresas = [e for e in empresas if e["email"].lower() not in ja_enviados]
        if antes != len(empresas):
            print(f"Pulando {antes - len(empresas)} empresa(s) que já receberam e-mail (use --reenviar para incluir).")
    restante_hoje = max(limite_diario - enviados_hoje, 0)
    print(f"Enviados hoje: {enviados_hoje}/{limite_diario} (restam {restante_hoje}).")
    maximo = min(restante_hoje, args.limite or restante_hoje)
    if len(empresas) > maximo:
        print(f"Limitando a {maximo} de {len(empresas)} empresa(s); rode de novo depois para as demais.")
        empresas = empresas[:maximo]
    if not empresas:
        raise SystemExit("Nada para enviar agora (todas já receberam ou o limite diário acabou).")

    curriculo = achar_curriculo()
    pdf = curriculo.read_bytes()
    print(f"Anexo: {curriculo.name}")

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
            texto = modelo.format(**emp, meu_nome=meu_nome, meu_contato=meu_contato)
            assunto, corpo = texto.split("\n", 1)

            msg = EmailMessage()
            msg["From"] = f"{meu_nome} <{meu_email}>"
            msg["To"] = emp["email"]
            msg["Subject"] = assunto.removeprefix("Assunto:").strip()
            msg.set_content(corpo.strip() + "\n")
            msg.add_attachment(pdf, maintype="application", subtype="pdf",
                               filename=f"Currículo - {meu_nome}.pdf")

            if enviar:
                try:
                    smtp.send_message(msg)
                except smtplib.SMTPException as erro:
                    # Ex.: Gmail recusou por cota diária. Para aqui; o que já foi enviado está registrado.
                    print(f"[ERRO] {emp['nome']} <{emp['email']}>: {erro}\nInterrompendo o envio.")
                    break
                registrar_envio(emp)
                print(f"[ENVIADO {i + 1}/{len(empresas)}] {emp['nome']} <{emp['email']}>")
                if i < len(empresas) - 1:
                    time.sleep(pausa)  # pausa para evitar bloqueio
            else:
                print(f"\n[SIMULAÇÃO] Para: {msg['To']} | Assunto: {msg['Subject']}")
                print(msg.get_body().get_content())
    finally:
        if smtp:
            smtp.quit()


if __name__ == "__main__":
    main()


