import streamlit as st
import time
import re
import nltk
from nltk.corpus import stopwords
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from bs4 import BeautifulSoup

# Importações exclusivas da Solução 2
import crochet
from scrapy import Spider
from scrapy.crawler import CrawlerRunner

# Inicializa o Crochet no nível global
crochet.setup()
nltk.download('stopwords', quiet=True)

# Variável global clássica (funciona entre diferentes threads)
textos_coletados = []

st.title("Analisar textos da Wikipédia (Scrapy)")

termos_input = st.text_input("Digite 5 termos e os separe com vírgula:")
palavra_alvo = st.text_input("Digite a palavra que deseja contar no texto final:")

if st.button("Gerar Análise"):
    if termos_input and palavra_alvo:
        st.info("Iniciando a raspagem assíncrona com Scrapy... Aguarde.")
        tempo_inicio = time.time()
        
        # Limpa a lista global antes de cada execução
        textos_coletados.clear()
        
        termos = [t.strip() for t in termos_input.split(',')]
        urls_alvo = [f"https://pt.wikipedia.org/wiki/{termo.replace(' ', '_')}" for termo in termos]
        
        # 1. A Estrutura do Scrapy (Spider)
        class WikiSpider(Spider):
            name = "wiki_spider"
            start_urls = urls_alvo
            
            custom_settings = {
                'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'LOG_LEVEL': 'ERROR',
                'TWISTED_REACTOR': 'twisted.internet.selectreactor.SelectReactor'
            }

            def parse(self, response):
                # Trazemos o BeautifulSoup de volta para garantir que a extração seja idêntica à Solução 1
                soup = BeautifulSoup(response.body, 'html.parser')
                texto_pagina = ""
                for p in soup.find_all('p'):
                    texto_pagina += p.text + " "
                
                # Salva na lista global
                textos_coletados.append(texto_pagina)
        
        # 2. O Isolamento com Crochet
        @crochet.wait_for(timeout=60.0)
        def rodar_spider():
            runner = CrawlerRunner()
            return runner.crawl(WikiSpider)
        
        # 3. Dispara a execução 
        try:
            rodar_spider()
        except Exception as e:
            st.error(f"Erro na raspagem: {e}")
            
        # 4. Transformação e Limpeza
        texto_completo = " ".join(textos_coletados)
        texto_limpo = texto_completo.lower()
        texto_limpo = re.sub(r'[^\w\s]', '', texto_limpo)
        
        stop_words = set(stopwords.words('portuguese'))
        palavras = texto_limpo.split()
        palavras_filtradas = [p for p in palavras if p not in stop_words]
        
        texto_final = " ".join(palavras_filtradas)
        contagem = palavras_filtradas.count(palavra_alvo.strip().lower())
        
        # 5. Validação e Plotagem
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