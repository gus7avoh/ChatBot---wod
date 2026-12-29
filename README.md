# Caçador: RPG de Texto com IA

RPG de texto para o terminal, ambientado no universo **World of Darkness** e narrado pelo **Google Gemini**. Você escreve o que quer fazer e a IA descreve as consequências.

> Contém temas de terror e violência.

## Como funciona

O jogo tem duas fases:

1. **Missão principal:** você encontra o Homem Pálido em um beco e decide se luta, foge, se esconde ou conversa.
2. **Exploração livre:** depois de derrotar a criatura, você explora a cidade sem um objetivo fixo.

A cada turno, o Gemini responde em um formato estruturado, validado com Pydantic. O código usa essa resposta para atualizar a vida, o inventário e o estado de alerta do inimigo, e o jogo termina se a sua vida chegar a zero.

## Tecnologias

- Python
- Google Gemini 2.5 Flash, com a biblioteca `google-genai`
- Pydantic
- python-dotenv

## Como executar

Você precisa do Python 3 e de uma chave da API do Gemini.

```bash
git clone https://github.com/gus7avoh/ChatBot---wod.git
cd ChatBot---wod
pip install google-genai pydantic python-dotenv
```

Crie um arquivo `.env` na pasta do projeto e não o envie ao GitHub:

```dotenv
GEMINI_API_KEY=sua-chave
```

Inicie o jogo:

```bash
python jogo.py
```

Escreva suas ações em texto livre, como `me escondo atrás da caçamba e observo`. Para encerrar, digite `sair`.

## Aviso

Projeto de fã, sem fins comerciais e sem vínculo com os detentores da marca World of Darkness.

## Autor

**Gustavo Henrique Alves Maciel** · [GitHub](https://github.com/gus7avoh) · [LinkedIn](https://www.linkedin.com/in/gustavoham/)
