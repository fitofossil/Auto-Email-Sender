# Auto-Email-Sender

Script simples em Python para enviar e-mails personalizados para uma lista de empresas em CSV, escolhendo o modelo da mensagem no terminal.

## Estrutura do projeto

```text
Auto-Email-Sender/
├── .env                   # Suas credenciais e dados (NÃO vai para o Git)
├── .env.example           # Modelo do .env para quem baixar o projeto
├── .gitignore             # Garante que .env e arquivos sensíveis sejam ignorados
├── empresas.csv           # Lista de empresas (colunas: nome,email) — você cria
├── enviados.csv           # Histórico de envios (criado automaticamente)
├── sender.py              # Script principal: escolhe o template e envia
├── README.md              # Este arquivo
├── prompts/
│   └── busca-empresas.md  # Prompt para buscar empresas e e-mails com IA
└── templates/
    ├── template-texto1.txt
    └── template-texto2.txt
```

## Fluxo

`empresas.csv` (`nome, email`) + `templates/template-texto*.txt` → `sender.py` → escolha no terminal (`1` ou `2`) → simulação ou envio.

## Como usar

1. **Configure o `.env`**
   Preencha o arquivo `.env` com seu e-mail, sua **Senha de app** do Gmail (requer verificação em 2 etapas), seu nome e seu contato.
   > O `.env` já está listado no `.gitignore` para nunca vazar sua senha no Git.

2. **Crie o `empresas.csv`**
   ```csv
   nome,email
   Empresa Exemplo,contato@exemplo.com
   ```
   Colunas extras são permitidas e podem ser usadas nos templates (ex.: uma coluna `cidade` vira `{cidade}`).

3. **Ajuste os templates**
   Edite `templates/template-texto1.txt` e `templates/template-texto2.txt`.
   - A 1ª linha deve começar com `Assunto: ...`
   - Variáveis disponíveis: `{nome}`, `{meu_nome}`, `{meu_contato}` e qualquer outra coluna do CSV

**Currículo em anexo:** coloque o PDF na pasta `curriculos/` (ignorada pelo Git). Se houver mais de um, indique qual usar com `CURRICULO=curriculos/arquivo.pdf` no `.env`. O anexo chega como `Currículo - SEU NOME.pdf`.

4. **Execute o envio**
   ```bash
   python3 sender.py
   ```
   - Escolha `1` ou `2` para o template.
   - Responda `N` (ou Enter) para simular e conferir os textos na tela, ou `s` para enviar de verdade.

5. **Limites de envio**
   - `--limite N`: envia no máximo N e-mails nesta execução (ex.: `python3 sender.py --limite 50`).
   - **Limite diário:** `LIMITE_DIARIO` no `.env` (padrão 450, abaixo dos ~500/dia do Gmail comum). Quando ele acaba, o script para e você continua no dia seguinte.
   - **Sem repetição:** cada envio real fica registrado em `enviados.csv`, e quem já recebeu é pulado nas próximas vezes. Use `--reenviar` para incluir essas empresas de novo.
   - **Pausa entre e-mails:** `PAUSA_SEGUNDOS` no `.env` (padrão 30).
   - Se o Gmail recusar um envio (por exemplo, cota estourada), o script para na hora, e o que já foi enviado continua registrado.

## Extra: buscar empresas com IA

Para montar o `empresas.csv` sem pesquisar empresa por empresa, use o modelo de prompt em
[`prompts/busca-empresas.md`](prompts/busca-empresas.md) numa IA que pesquise na web (Gemini, ChatGPT, Perplexity...).

1. Preencha os critérios do prompt: área, país, estado, cidades/região, tipo de contato e quantidade.
2. A IA devolve um CSV (`nome,email,cidade,unidade,site,fonte,confianca`) pronto para colar no `empresas.csv`.
   O prompt exige a URL de onde cada e-mail saiu e separa o e-mail da filial do e-mail da matriz.
3. Antes de enviar, apague ou confira as linhas com `confianca` = `baixa` e abra algumas URLs da coluna `fonte`.
4. Rode o `sender.py` normalmente. As colunas extras podem ser usadas nos templates (ex.: `{cidade}`).
