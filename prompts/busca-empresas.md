# Prompt: busca de empresas e e-mails de contato

Modelo de prompt para pedir a uma IA com acesso à web (Gemini, ChatGPT, Perplexity...)
uma lista de empresas com e-mail de contato, já no formato do `empresas.csv`.

## Como usar

1. Copie o prompt abaixo e troque os campos entre `[colchetes]`.
2. Cole numa IA que pesquise na web (no Gemini e no ChatGPT, a busca na web precisa estar ativa).
3. Copie o CSV da resposta (bloco 1) para o `empresas.csv`.
   - Se o `empresas.csv` já existir, cole só as linhas, sem repetir o cabeçalho.
   - Apague ou confira à mão as linhas com `confianca` = `baixa`.
   - Abra algumas URLs da coluna `fonte` para conferir. A IA pode errar mesmo seguindo as regras.
4. Rode `python3 sender.py` normalmente. As colunas extras (`cidade`, `unidade`...)
   podem ser usadas nos templates, como `{cidade}`.

## Prompt

```text
Você é um pesquisador de contatos comerciais. Faça uma busca na web por empresas
que atendam aos critérios abaixo e encontre o e-mail de contato de cada uma.

## Critérios
- Área / setor: [ex.: tecnologia — desenvolvimento de software, TI, SaaS, suporte]
- País: [ex.: Brasil]
- Estado: [ex.: Rio Grande do Sul]
- Cidades / região: [ex.: Porto Alegre, Eldorado do Sul, Canoas e arredores]
- Porte (opcional): [ex.: pequenas e médias / qualquer]
- Tipo de contato preferido: [ex.: RH ou recrutamento; se não houver, contato geral]
- Quantidade: [ex.: 30 empresas]
- Excluir (opcional): [nomes de empresas que já tenho]

## Regras de verificação (obrigatórias)
1. Só inclua empresas que tenham escritório, sede ou filial de fato na região
   informada. Empresa que só atende a região, sem endereço lá, não entra.
2. Matriz x filial: se a empresa tem várias unidades, procure o e-mail da unidade
   da região pedida (site da filial, página "unidades"/"contato", Google Maps,
   LinkedIn da unidade). Só use o e-mail da matriz se não existir um específico
   da unidade e, nesse caso, marque unidade = "matriz".
3. Copie o e-mail exatamente como aparece numa fonte pública. Nunca invente nem
   deduza endereços (não monte contato@dominio sem tê-lo visto).
4. Prefira e-mails institucionais (rh@, vagas@, contato@, comercial@). Não inclua
   e-mails pessoais de funcionários.
5. Confira se a empresa está ativa: site no ar e atividade recente (vagas, posts
   ou notícias do último ano).
6. Para cada e-mail, informe a URL exata onde ele foi encontrado.
7. Se não achar um e-mail confiável, não coloque a empresa no CSV; liste-a no
   bloco de descartadas.

## Formato da resposta
Bloco 1, um CSV pronto para colar, com cabeçalho exatamente assim e uma empresa
por linha (use aspas em campos que tenham vírgula):

nome,email,cidade,unidade,site,fonte,confianca

- unidade: "filial", "sede local" ou "matriz"
- fonte: URL onde o e-mail aparece
- confianca: "alta" (e-mail visto no site oficial da unidade certa),
  "media" (visto em fonte pública, mas não no site oficial) ou
  "baixa" (só e-mail da matriz ou fonte antiga)

Bloco 2, "Descartadas": empresas encontradas mas não incluídas, com o motivo em
uma linha (sem e-mail, só matriz em outro estado, site fora do ar...).

Não escreva nada além desses dois blocos.
```

## Exemplo de critérios preenchidos

```text
- Área / setor: tecnologia — desenvolvimento de software, TI, suporte, SaaS
- País: Brasil
- Estado: Rio Grande do Sul
- Cidades / região: Porto Alegre, Eldorado do Sul, Canoas e região metropolitana
- Porte (opcional): qualquer
- Tipo de contato preferido: RH ou recrutamento; se não houver, contato geral
- Quantidade: 30 empresas
- Excluir (opcional): —
```

## Dicas

- Para conseguir mais empresas, rode de novo listando no campo "Excluir" as que você já tem.
- Peça no máximo 30 a 50 empresas por vez: listas maiores costumam vir com mais erros.
- Use e-mails institucionais e respeite quem pedir para não receber mais (LGPD).
