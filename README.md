# 🕵️ Extrator de Contatos Inteligente (Projeto de Estudo)

Este projeto é uma evolução de um script básico de Web Scraping. O objetivo é extrair **Telefones** e **E-mails** de uma lista de sites fornecida via Excel.

Ele utiliza uma estratégia híbrida para eficiência e redução de custos:
1.  **Playwright:** Para acessar sites modernos e dinâmicos (que usam JavaScript).
2.  **Regex (Expressões Regulares):** Tenta encontrar contatos usando padrões de texto (Custo Zero).
3.  **OpenAI (GPT-3.5):** Só é acionada se o Regex falhar, interpretando o texto do site para achar contatos (Custo Variável).
4.  **Streamlit:** Interface gráfica para facilitar o uso.

---

## 🛠️ Tecnologias Usadas

* **Python 3.10+**
* **Playwright:** Automação de navegador (Headless).
* **Pandas:** Manipulação de planilhas Excel.
* **OpenAI API:** Inteligência Artificial para análise de texto.
* **Streamlit:** Frontend (Interface Web).
* **Logging:** Registro profissional de erros e atividades.

---

## ⚙️ Configuração e Instalação

## 1. Instalar Dependências

No terminal, execute os comandos abaixo sequencialmente:

### 1.1. Instalar bibliotecas Python

```
python -m pip install -r requirements.txt
```

### 1.2. Instalar navegadores do Playwright

```
python -m playwright install
```

## 2. Configurar Chave de API

Crie um arquivo chamado `.env` na raiz do projeto e adicione sua chave da OpenAI:

```
OPENAI_API_KEY="sua-chave-aqui-sk-..." 
````

---

## 🚀 Como Executar

Crie um arquivo Excel (sites.xlsx) com uma coluna chamada Site e coloque algumas URLs.

Abra o terminal na pasta do projeto.

Execute o comando:

```
python -m streamlit run app.py
```

O navegador abrirá automaticamente. Carregue seu Excel e clique em "Iniciar Extração".