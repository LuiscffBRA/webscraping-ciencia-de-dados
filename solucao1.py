import streamlit as st
import requests
from bs4 import BeautifulSoup
import time
import re
import nltk
from nltk.corpus import stopwords
from wordcloud import WordCloud
import matplotlib.pyplot as plt

nltk.download('stopwords', quiet=True)

st.title("Analisar textos da Wikipédia")

termos_input = st.text_input("Digite 5 termos e os separe com vírgula:")
palavra_alvo = st.text_input("Digite a palavra que deseja contar no texto final:")

if st.button("Gerar Análise"):
    if termos_input and palavra_alvo:
        st.info("Iniciando a raspagem e análise... Isso pode levar alguns segundos.")
        
        tempo_inicio = time.time()
        
        termos = [t.strip() for t in termos_input.split(',')]
        texto_completo = ""
        
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        
        for termo in termos:
            url = f"https://pt.wikipedia.org/wiki/{termo.replace(' ', '_')}"
            resposta = requests.get(url, headers=headers)
            
            if resposta.status_code == 200:
                soup = BeautifulSoup(resposta.content, 'html.parser')
                for p in soup.find_all('p'):
                    texto_completo += p.text + " "
            else:
                st.warning(f"O termo '{termo}' não foi encontrado ou a página foi bloqueada.")
                
        texto_limpo = texto_completo.lower()
        texto_limpo = re.sub(r'[^\w\s]', '', texto_limpo)
        
        stop_words = set(stopwords.words('portuguese'))
        palavras = texto_limpo.split()
        palavras_filtradas = [p for p in palavras if p not in stop_words]
        
        texto_final = " ".join(palavras_filtradas)
        
        contagem = palavras_filtradas.count(palavra_alvo.strip().lower())
        
        if len(texto_final.strip()) == 0:
            st.error("Nenhum texto útil foi encontrado. Verifique se os termos digitados correspondem exatamente aos títulos dos artigos na Wikipédia (ex: 'Sistemas embarcados' ao invés de palavras soltas).")
        else:
            wordcloud = WordCloud(width=800, height=400, background_color='white').generate(texto_final)
            
            tempo_fim = time.time()
            
            st.success(f"Análise concluída em {tempo_fim - tempo_inicio:.2f} segundos!")
            st.metric(label=f"Ocorrências da palavra '{palavra_alvo}'", value=contagem)
            
            fig, ax = plt.subplots()
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis('off')
            st.pyplot(fig)
    else:
        st.warning("Por favor, preencha os dois campos.")