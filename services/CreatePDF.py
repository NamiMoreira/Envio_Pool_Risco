from fpdf import FPDF
import locale
from datetime import datetime
import os
from services.ClearHtml import ClearHtml
from bs4 import BeautifulSoup

import sys


class CreatePDF:

    def get_resource_path(self, relative_path):
        if hasattr(sys, '_MEIPASS'):
            return os.path.join(sys._MEIPASS, relative_path)
        return os.path.abspath(relative_path)

    
    def gerar_pdf(self, dados_familia, caminho_saida):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)

        # Fonte inicial
        pdf.set_font("Helvetica", 'B', 14)

        # Logo
        logo_path = self.get_resource_path("logo.png")       
        if os.path.exists(logo_path):
            pdf.image(logo_path, x=160, y=10, w=33)

        # Data
        try:
            locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
        except:
            locale.setlocale(locale.LC_TIME, '')

        data_atual = datetime.now().strftime("%d de %B de %Y")

        pdf.ln(10)
        pdf.set_font("Helvetica", 'I', 10)
        pdf.cell(0, 30, txt=f"Pindamonhangaba, {data_atual}.", new_x="LMARGIN", new_y="NEXT", align='R')

        # HTML original
        html_content = dados_familia['dscarta']

        # Limpeza HTML
        clearHtml = ClearHtml()
        html_limpo = clearHtml.limpar_html(html_content)

        # Parse HTML
        soup = BeautifulSoup(html_limpo, "html.parser")

        # 🔥 Extrair tabela
        tabela = soup.find("table")
        if tabela:
            tabela.extract()

        html_sem_tabela = str(soup)

        # 🔥 FRASE MARCADORA
        marcador = "tabela atualizada."

        partes = html_sem_tabela.split(marcador)

        if len(partes) > 1:
            parte_antes = partes[0] + marcador
            parte_depois = partes[1]
        else:
            parte_antes = html_sem_tabela
            parte_depois = ""

        # 🔥 TEXTO ANTES
        pdf.set_font("Helvetica", size=10)
        pdf.write_html(parte_antes)

        pdf.ln(5)

        # 🔥 TABELA NO LUGAR CERTO
        if tabela:
            pdf.set_font("Helvetica", size=9)

            linhas = tabela.find_all("tr")
            if linhas:
                col_count = max(len(tr.find_all(["td", "th"])) for tr in linhas)
                largura_total = pdf.w - pdf.l_margin - pdf.r_margin
                col_width = largura_total / col_count

                for i, tr in enumerate(linhas):
                    colunas = tr.find_all(["td", "th"])

                    for td in colunas:
                        texto = td.get_text(strip=True)

                        # 🎨 HEADER
                        if i == 0:
                            pdf.set_fill_color(0, 128, 0)
                            pdf.set_text_color(255, 255, 255)
                            pdf.set_font("Helvetica", 'B', 9)
                            fill = True
                        else:
                            # 🎨 Zebra
                            if i % 2 == 0:
                                pdf.set_fill_color(240, 240, 240)
                                fill = True
                            else:
                                pdf.set_fill_color(255, 255, 255)
                                fill = False

                            pdf.set_text_color(0, 0, 0)
                            pdf.set_font("Helvetica", size=9)

                        pdf.cell(col_width, 8, texto, border=1, align='C', fill=fill)

                    pdf.ln()

            pdf.ln(5)

        # 🔥 TEXTO DEPOIS
        pdf.set_font("Helvetica", size=10)
        pdf.write_html(parte_depois)

        pdf.ln(10)

        # Salvar
        pdf.output(caminho_saida)
        return caminho_saida