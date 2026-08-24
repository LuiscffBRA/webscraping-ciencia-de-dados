import streamlit as st
import time
import re
import nltk
from nltk.corpus import stopwords
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from bs4 import BeautifulSoup

import crochet
from scrapy import Spider
from scrapy.crawler import CrawlerRunner

crochet.setup()
nltk.download('stopwords', quiet=True)

textos_coletados = []

st.title("Analisar textos da Wikipédia (Scrapy)")

termos_input = st.text_input("Digite 5 termos e os separe com vírgula:")
palavra_alvo = st.text_input("Digite a palavra que deseja contar no texto final:")

if st.button("Gerar Análise"):
    if termos_input and palavra_alvo:
        st.info("Iniciando a raspagem assíncrona com Scrapy... Aguarde.")
        tempo_inicio = time.time()
        
        textos_coletados.clear()
        
        termos = [t.strip() for t in termos_input.split(',')]
        urls_alvo = [f"https://pt.wikipedia.org/wiki/{termo.replace(' ', '_')}" for termo in termos]
        
        class WikiSpider(Spider):
            name = "wiki_spider"
            start_urls = urls_alvo
            
            custom_settings = {
                'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'LOG_LEVEL': 'ERROR',
                'TWISTED_REACTOR': 'twisted.internet.selectreactor.SelectReactor'
            }

            def parse(self, response):
                soup = BeautifulSoup(response.body, 'html.parser')
                texto_pagina = ""
                for p in soup.find_all('p'):
                    texto_pagina += p.text + " "
                
                textos_coletados.append(texto_pagina)
        
        @crochet.wait_for(timeout=60.0)
        def rodar_spider():
            runner = CrawlerRunner()
            return runner.crawl(WikiSpider)
        
        try:
            rodar_spider()
        except Exception as e:
            st.error(f"Erro na raspagem: {e}")
            
        texto_completo = " ".join(textos_coletados)
        texto_limpo = texto_completo.lower()
        texto_limpo = re.sub(r'[^\w\s]', '', texto_limpo)
        
        stop_words = set(stopwords.words('portuguese'))
        palavras = texto_limpo.split()
        palavras_filtradas = [p for p in palavras if p not in stop_words]
        
        texto_final = " ".join(palavras_filtradas)
        contagem = palavras_filtradas.count(palavra_alvo.strip().lower())
        
        if len(texto_final.strip()) == 0:
            st.error("Nenhum texto útil foi encontrado. Verifique os títulos dos artigos.")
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
