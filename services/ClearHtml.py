from bs4 import BeautifulSoup

class ClearHtml:
    def limpar_html(self, html):
        if not isinstance(html, str):
            return ""

        html = html.replace("–", "-")
        html = html.replace('_x000D_', '<br>')
        html = html.replace('\r', '').replace('\n', '')

        soup = BeautifulSoup(html, "html.parser")

        # Ajuste <p>
        for p in soup.find_all("p"):
            style = p.get("style", "").lower()
            if "text-align:justify" in style:
                p.attrs.pop("style", None)
                p["align"] = "justify"

        # 🔥 Ajuste tabela
        for table in soup.find_all("table"):
            table.attrs.pop("style", None)
            table["border"] = "1"
            table["align"] = "center"
            table["width"] = "100%"

        # 🔥 Ajuste células
        for td in soup.find_all("td"):
            style = td.get("style", "").lower()

            if "text-align:center" in style:
                td["align"] = "center"

            td.attrs.pop("style", None)

        # 🔥 Ajuste linhas (header)
        for tr in soup.find_all("tr"):
            style = tr.get("style", "").lower()

            if "background-color:green" in style:
                for td in tr.find_all("td"):
                    td["bgcolor"] = "#008000"
                    td["align"] = "center"

            tr.attrs.pop("style", None)

        return str(soup)