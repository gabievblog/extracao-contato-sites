import os
import re
import logging
import pandas as pd
from playwright.sync_api import sync_playwright
from openai import OpenAI
from dotenv import load_dotenv

# Carrega variáveis de ambiente e configura logs
load_dotenv()
logging.basicConfig(filename='log_robo.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def limpar_texto(texto):
    """Remove quebras de linha e espaços excessivos para economizar tokens."""
    return " ".join(texto.split())

def buscar_com_regex(texto_site):
    """
    Tenta encontrar padrões sem gastar IA.
    Retorna uma tupla (telefone, email) ou (None, None).
    """
    # Regex para E-mail
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    email_match = re.search(email_pattern, texto_site)
    
    # Regex para Telefone Brasil (Fixo ou Celular com DDD)
    phone_pattern = r'\(?\d{2}\)?\s?\d{4,5}-?\d{4}'
    phone_match = re.search(phone_pattern, texto_site)
    
    email = email_match.group() if email_match else None
    telefone = phone_match.group() if phone_match else None
    
    return email, telefone

def buscar_com_ia(texto_site):
    """Usa a OpenAI se o Regex falhar."""
    try:
        # Cortamos o texto em 2000 caracteres para não estourar o limite/custo
        prompt = f"Analise o texto abaixo retirado de um site e extraia o Telefone e o Email de contato. Retorne no formato: 'Telefone: X / Email: Y'. Se não achar, diga 'Não encontrado'.\n\nTexto: {texto_site[:2000]}"
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0
        )
        return response.choices[0].message.content
    except Exception as e:
        logging.error(f"Erro na OpenAI: {e}")
        return "Erro na IA"

def processar_sites(arquivo_entrada):
    """Função principal que o Streamlit vai chamar."""
    try:
        df = pd.read_excel(arquivo_entrada)
        
        # Cria colunas novas se não existirem
        if 'Resultado' not in df.columns:
            df['Resultado'] = ""
        if 'Metodo' not in df.columns:
            df['Metodo'] = ""

        with sync_playwright() as p:
            # Lança o navegador (headless=True não mostra a janela, False mostra)
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            for index, row in df.iterrows():
                site = row['Site'] # Certifique-se que a coluna no Excel chama 'Site'
                
                if not str(site).startswith('http'):
                    site = f"https://{site}"

                print(f"Processando: {site}...")
                
                try:
                    # Timeout de 15s para não travar
                    page.goto(site, timeout=15000)
                    page.wait_for_load_state("domcontentloaded")
                    
                    # Pega todo o texto visível
                    texto_bruto = page.inner_text("body")
                    texto_limpo = limpar_texto(texto_bruto)
                    
                    # 1. Tenta REGEX (Gratuito e Rápido)
                    email, fone = buscar_com_regex(texto_limpo)
                    
                    if email or fone:
                        resultado = f"Email: {email} | Tel: {fone}"
                        metodo = "Regex (Grátis)"
                        logging.info(f"Sucesso Regex: {site}")
                    else:
                        # 2. Se falhar, usa IA (Custo)
                        resultado = buscar_com_ia(texto_limpo)
                        metodo = "IA (OpenAI)"
                        logging.info(f"Sucesso IA: {site}")

                    df.at[index, 'Resultado'] = resultado
                    df.at[index, 'Metodo'] = metodo
                    
                except Exception as e:
                    logging.error(f"Erro ao acessar {site}: {e}")
                    df.at[index, 'Resultado'] = "Erro ao acessar site"
            
            browser.close()
            
        return df

    except Exception as e:
        logging.critical(f"Erro fatal no processo: {e}")
        return None