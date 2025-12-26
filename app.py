import streamlit as st
import pandas as pd
from main import processar_sites
import io

st.set_page_config(page_title="Extrator de Contatos Pro", layout="centered")

st.title("🕵️ Extrator de Contatos com IA + Regex")
st.write("Faça upload de uma planilha com uma coluna chamada **'Site'**.")

uploaded_file = st.file_uploader("Escolha seu arquivo Excel (.xlsx)", type="xlsx")

if uploaded_file is not None:
    st.info("Arquivo carregado com sucesso. Clique abaixo para iniciar.")
    
    if st.button("Iniciar Automação"):
        with st.spinner('O robô está trabalhando... Acompanhe o terminal para logs.'):
            # Chama a função do nosso outro script
            df_resultado = processar_sites(uploaded_file)
            
        if df_resultado is not None:
            st.success("Processamento concluído!")
            
            # Mostra uma prévia
            st.dataframe(df_resultado.head())
            
            # Prepara o download
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                df_resultado.to_excel(writer, index=False)
                
            st.download_button(
                label="📥 Baixar Planilha Preenchida",
                data=buffer.getvalue(),
                file_name="sites_processados.xlsx",
                mime="application/vnd.ms-excel"
            )
        else:
            st.error("Ocorreu um erro ao processar a planilha. Verifique o arquivo de log.")