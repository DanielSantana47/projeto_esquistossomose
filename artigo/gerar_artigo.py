"""Gera o artigo científico em PDF com links opcionais para um GitHub real."""
import argparse
import json
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, black, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.platypus import Paragraph, Table, TableStyle, Image, Spacer
from reportlab.lib.utils import ImageReader

for n, f in (("Serif","Regular"),("Serif-Bold","Bold"),("Serif-Italic","Italic"),("Serif-BoldItalic","BoldItalic")):
    pdfmetrics.registerFont(TTFont(n,str(ROOT/"assets"/"fonts"/f"LiberationSerif-{f}.ttf")))
pdfmetrics.registerFontFamily("Serif",normal="Serif",bold="Serif-Bold",italic="Serif-Italic",boldItalic="Serif-BoldItalic")

W,H=A4
M=70
CW=W-2*M
DARK=HexColor("#172635")
MID=HexColor("#3b4c5e")
BLUE=HexColor("#174F76")
LIGHT=HexColor("#EAF0F4")
GRAY=HexColor("#d5dade")
styles={
 "body":ParagraphStyle("body",fontName="Serif",fontSize=11,leading=14.0,alignment=TA_JUSTIFY,spaceAfter=7),
 "small":ParagraphStyle("small",fontName="Serif",fontSize=9.7,leading=12,alignment=TA_JUSTIFY,spaceAfter=5),
 "heading":ParagraphStyle("heading",fontName="Serif-Bold",fontSize=15.3,leading=18,textColor=black,spaceBefore=8,spaceAfter=7),
 "sub":ParagraphStyle("sub",fontName="Serif-Bold",fontSize=11.8,leading=14,textColor=black,spaceBefore=5,spaceAfter=4),
 "title":ParagraphStyle("title",fontName="Serif-Bold",fontSize=18.5,leading=22,alignment=TA_CENTER,spaceAfter=13),
 "author":ParagraphStyle("author",fontName="Serif",fontSize=11.4,leading=14,alignment=TA_CENTER,spaceAfter=7),
 "aff":ParagraphStyle("aff",fontName="Serif",fontSize=10.1,leading=12.1,alignment=TA_CENTER,spaceAfter=6),
 "caption":ParagraphStyle("caption",fontName="Serif",fontSize=9.5,leading=11.5,spaceAfter=7,textColor=MID),
 "cell":ParagraphStyle("cell",fontName="Serif",fontSize=9.3,leading=11,alignment=TA_LEFT),
 "cellbold":ParagraphStyle("cellbold",fontName="Serif-Bold",fontSize=9.3,leading=11,alignment=TA_LEFT,textColor=white),
 "ref":ParagraphStyle("ref",fontName="Serif",fontSize=9.2,leading=11,spaceAfter=5),
 "eq":ParagraphStyle("eq",fontName="Serif",fontSize=11.0,leading=15.5,spaceAfter=2),
}
P=lambda text,style="body": Paragraph(text,styles[style])
def fmt(n,places=2):
    return f"{n:.{places}f}".replace(".",",")

def link(url,label=None):
    return f'<link href="{escape(url)}" color="#174F76">{escape(label or url)}</link>'

def table(rows,widths,header=True):
    data=[[P(str(val),"cellbold" if header and i==0 else "cell") for val in row] for i,row in enumerate(rows)]
    t=Table(data,colWidths=widths,hAlign="LEFT")
    rules=[("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4)]
    if header:
        rules += [("BACKGROUND",(0,0),(-1,0),DARK),("ROWBACKGROUNDS",(0,1),(-1,-1),[white,LIGHT]),("LINEBELOW",(0,-1),(-1,-1),0.4,GRAY)]
    else:
        rules += [("BACKGROUND",(0,0),(-1,-1),LIGHT),("BOX",(0,0),(-1,-1),0.4,GRAY)]
    t.setStyle(TableStyle(rules))
    return t

def chart(filename, height=None):
    p=ROOT/"resultados"/filename
    im=Image(str(p))
    ratio=im.imageHeight/im.imageWidth
    im.drawWidth=CW
    im.drawHeight=CW*ratio if height is None else height
    return im

class Doc:
    def __init__(self,path):
        self.c=canvas.Canvas(str(path),pagesize=A4)
        self.c.setTitle("Modelagem compartimental da esquistossomose mansoni")
        self.c.setAuthor("Daniel da Silva Santana Chastel Inacio")
        self.c.setSubject("Modelagem epidemiológica SEIS-SEI: humanos e caramujos")
        self.page=0
    def newpage(self):
        if self.page: self.c.showPage()
        self.page+=1
        self.c.setFont("Serif",10)
        self.c.setFillColor(black)
        self.c.drawRightString(W-M,H-53,"BSI / DEINFO – UFRPE")
        self.c.setStrokeColor(black)
        self.c.setLineWidth(0.5)
        self.c.line(M,H-60,W-M,H-60)
        self.c.drawCentredString(W/2,36,str(self.page))
        self.y=H-76
    def add(self,flow):
        _, h=flow.wrap(CW,1000)
        before=getattr(flow,"spaceBefore",0) or getattr(getattr(flow,"style",None),"spaceBefore",0)
        after=getattr(flow,"spaceAfter",0) or getattr(getattr(flow,"style",None),"spaceAfter",0)
        self.y-=before
        if self.y-h<53:
            raise RuntimeError(f"Página {self.page}: conteúdo excede limite ({self.y-h:.1f})")
        flow.drawOn(self.c,M,self.y-h)
        self.y-=h+after
    def p(self,txt,s="body"): self.add(P(txt,s))
    def gap(self,h): self.y-=h
    def line(self):
        self.c.setLineWidth(.5);self.c.setStrokeColor(black);self.c.line(M,self.y,W-M,self.y)
        self.y-=8
    def institution(self):
        logo=ROOT/"assets"/"brasao_ufrpe.png"
        self.c.drawImage(str(logo),M+10,self.y-82,width=63,height=83,mask="auto")
        self.c.setFillColor(black);self.c.setFont("Serif-Bold",10.6)
        x=M+CW*0.60
        for i,t in enumerate(["Universidade Federal Rural de Pernambuco – UFRPE",
                               "Departamento de Estatística e Informática – DEINFO",
                               "Bacharelado em Sistemas de Informação – BSI"]):
            self.c.drawCentredString(x,self.y-29-i*15,t)
        self.y-=101
    def end(self): self.c.save()


def gerar(repo=None):
    raw=json.loads((ROOT/"resultados"/"resumo.json").read_text(encoding="utf-8"))
    if raw["dias"]!=1825: raise ValueError("O artigo requer a execução padrão (1825 dias).")
    m=raw["cenarios"]
    ref=m["Referência"]; tr=m["Tratamento"]; wash=m["Água e saneamento"]; co=m["Combinado"]
    s=raw["sensibilidade"]
    cmin=next(x for x in s if x["cenario"]=="Combinado" and x["fator"]==0.8)
    cmax=next(x for x in s if x["cenario"]=="Combinado" and x["fator"]==1.2)
    d=Doc(ROOT/"artigo"/"Artigo_Esquistossomose.pdf")

    # PÁGINA 1 — Cabeçalho adaptado ao modelo institucional fornecido.
    d.newpage()
    d.institution()
    d.p("Modelagem compartimental da esquistossomose mansoni: simulação da transmissão humano-caramujo e avaliação de intervenções","title")
    d.p("Daniel da Silva Santana Chastel Inacio<super>1</super>","author")
    d.p("<super>1</super> Departamento de Estatística e Informática, Universidade Federal Rural de Pernambuco (UFRPE) – Recife – PE – Brasil","aff")
    d.p("daniel.chastel@ufrpe.br","aff")
    d.p("06280 – Mathematical-Computational Modeling Applied to Epidemiology | 2026.2","aff")
    d.line()
    d.p("Resumo","sub")
    d.p(f"A esquistossomose mansoni é uma doença tropical negligenciada cuja transmissão depende da interação entre seres humanos, caramujos de água doce e condições sanitárias. Este trabalho apresenta um modelo determinístico SEIS–SEI, implementado em Python, para avaliar quatro cenários hipotéticos: referência, tratamento, água segura e saneamento, e intervenção combinada. Em 1.825 dias, a prevalência humana simulada passou de 12% para {fmt(ref['prevalencia_humana_final_pct'])}% no cenário de referência e {fmt(co['prevalencia_humana_final_pct'])}% no combinado; este último reduziu em {fmt(co['episodios_evitados_pct'],1)}% os episódios novos acumulados em relação à referência. O número de reprodução sob controle ficou abaixo de 1 apenas na intervenção combinada, para as premissas centrais. O programa foi verificado com oito testes automatizados e uma análise de sensibilidade. Trata-se de um experimento didático reprodutível, não de uma previsão epidemiológica calibrada.")
    d.p("<b>Palavras-chave:</b> esquistossomose; epidemiologia computacional; modelo compartimental; saneamento; número de reprodução.","small")
    d.p("1   Introdução","heading")
    d.p("A esquistossomose, causada por vermes do gênero <i>Schistosoma</i>, permanece um desafio de saúde pública. A Organização Mundial da Saúde estimou que pelo menos 253,7 milhões de pessoas necessitavam de tratamento preventivo em 2024, considerando todas as formas da doença (1). No Brasil, <i>S. mansoni</i> é o agente associado à esquistossomose intestinal, com transmissão endêmica em Pernambuco e outros estados (2).")
    d.p("Ao contrário de doenças de transmissão direta, ovos eliminados nas fezes humanas alcançam a água doce, onde originam formas que infectam caramujos. Estes liberam cercárias capazes de penetrar a pele humana durante o contato com a água (2,3). Essa dependência ambiental torna o saneamento especialmente relevante e justifica estudar a dinâmica em dois hospedeiros. O objetivo deste trabalho é implementar e verificar um simulador de baixo custo computacional que permita comparar mecanismos de controle, explorar condições de persistência da infecção e apoiar o ensino de epidemiologia computacional (7).")

    # PÁGINA 2 — Métodos, equações e parâmetros.
    d.newpage()
    d.p("2   Métodos","heading")
    d.p("2.1   Estrutura e premissas do modelo","sub")
    d.p("O sistema divide humanos em suscetíveis (S<sub>h</sub>), expostos ainda não infecciosos (E<sub>h</sub>) e infecciosos (I<sub>h</sub>), e caramujos em S<sub>m</sub>, E<sub>m</sub> e I<sub>m</sub>. Os humanos removidos da classe infecciosa retornam à suscetibilidade: não se pressupõe imunidade duradoura. Caramujos são repostos por suscetíveis à taxa μ<sub>m</sub>. As formas larvárias livres são agregadas em coeficientes efetivos, em uma simplificação inspirada na literatura de modelagem humano-caramujo (4,5). As frações de cada população somam 1; t é medido em dias. O fluxo de novas infecções humanas é f<sub>h</sub> = b<sub>h</sub>I<sub>m</sub>S<sub>h</sub>, e de caramujos, f<sub>m</sub> = b<sub>m</sub>I<sub>h</sub>S<sub>m</sub>, onde b<sub>h</sub> = β<sub>h</sub>(1 − a), b<sub>m</sub> = β<sub>m</sub>(1 − w) e g = γ + τ.","small")
    eqrows=[["<b>Humanos (SEIS)</b>","<b>Caramujos (SEI)</b>"],
            ["dS<sub>h</sub>/dt = −f<sub>h</sub> + gI<sub>h</sub>","dS<sub>m</sub>/dt = μ<sub>m</sub>(1 − S<sub>m</sub>) − f<sub>m</sub>"],
            ["dE<sub>h</sub>/dt = f<sub>h</sub> − σ<sub>h</sub>E<sub>h</sub>","dE<sub>m</sub>/dt = f<sub>m</sub> − (σ<sub>m</sub> + μ<sub>m</sub>)E<sub>m</sub>"],
            ["dI<sub>h</sub>/dt = σ<sub>h</sub>E<sub>h</sub> − gI<sub>h</sub>","dI<sub>m</sub>/dt = σ<sub>m</sub>E<sub>m</sub> − μ<sub>m</sub>I<sub>m</sub>"],
            ["dC<sub>h</sub>/dt = f<sub>h</sub>","C<sub>h</sub>(0) = 0"]]
    d.add(table(eqrows,[CW*.47,CW*.53]))
    d.gap(5)
    d.p("O acumulador C<sub>h</sub> contabiliza episódios novos por habitante, inclusive reinfecções. A soma das três equações humanas é zero; a dos caramujos é μ<sub>m</sub>(1 − S<sub>m</sub> − E<sub>m</sub> − I<sub>m</sub>), nula no total unitário. Em qualquer fronteira de estado zero, sua derivada é não negativa. Logo, as populações normalizadas permanecem no domínio não negativo.","small")
    d.p("2.2   Parâmetros e condições iniciais","sub")
    d.p("Os períodos de 45 dias (humanos) e 42 dias (caramujos) representam aproximações das fases pré-patentes descritas nas diretrizes nacionais (3). Os demais valores são <b>hipóteses ilustrativas</b>, não estimativas locais nem prescrições de tratamento.","small")
    d.add(table([["Símbolo","Definição","Valor de referência"],
                 ["β<sub>h</sub>; β<sub>m</sub>","Taxas efetivas máximas de transmissão","0,004; 0,009 dia<super>−1</super>"],
                 ["σ<sub>h</sub>; σ<sub>m</sub>","Progressão para classe infecciosa","1/45; 1/42 dia<super>−1</super>"],
                 ["γ; μ<sub>m</sub>","Remoção basal; renovação de caramujos","1/1095; 1/120 dia<super>−1</super>"],
                 ["τ","Remoção adicional por tratamento","0; 0,0015 nos cenários tratados (dia<super>−1</super>)"],
                 ["w; a","Redução efetiva por saneamento e água segura","0; 0,45 e 0,35 sob controle"]],[68,222,CW-290]))
    d.gap(3)
    d.p("<b>Tabela 1.</b> Parâmetros do modelo. Condições iniciais: humanos (0,88; 0,02; 0,10) e caramujos (0,95; 0,02; 0,03), respectivamente em S, E e I.","caption")
    d.p("2.3   Número de reprodução e integração","sub")
    d.p("No equilíbrio livre de infecção, cada humano infeccioso permanece em I<sub>h</sub> por 1/g dias, enquanto um caramujo exposto progride com probabilidade σ<sub>m</sub>/(σ<sub>m</sub> + μ<sub>m</sub>) e permanece infeccioso por 1/μ<sub>m</sub> dias. Assim, a matriz de próxima geração tem diagonal nula e termos fora da diagonal b<sub>m</sub>/g e b<sub>h</sub>σ<sub>m</sub>/[μ<sub>m</sub>(σ<sub>m</sub> + μ<sub>m</sub>)]. Seu raio espectral (6) é:","small")
    d.add(table([["<b>R<sub>c</sub> = √[ b<sub>h</sub> b<sub>m</sub> σ<sub>m</sub> / (g μ<sub>m</sub> (σ<sub>m</sub> + μ<sub>m</sub>)) ]</b>"]],[CW],False))
    d.gap(5)
    d.p("R<sub>c</sub> &lt; 1 indica estabilidade local do equilíbrio livre; R<sub>c</sub><super>2</super> representa a contribuição do ciclo completo humano-caramujo-humano. A referência tem R<sub>0</sub> = R<sub>c</sub>. Aplicou-se RK45 adaptativo (SciPy, rtol = 10<super>−8</super>, atol = 10<super>−10</super>), por 1.825 dias, amostrando diariamente.","small")

    # PÁGINA 3 — Resultados computacionais.
    d.newpage()
    d.p("3   Resultados","heading")
    d.p("Os quatro cenários iniciam com a mesma prevalência (12% humana e 5% nos caramujos); as intervenções são constantes a partir do dia zero. O tratamento altera apenas τ; água/saneamento modifica w e a; o combinado emprega os três parâmetros simultaneamente. A prevalência é E + I em cada população; não se confunde com prevalência de casos sintomáticos ou positividade diagnóstica.")
    d.add(chart("prevalencia.png"))
    d.p("<b>Figura 1.</b> Evolução simulada da prevalência humana (A) e nos caramujos (B). E + I representa infecção pré-patente e infecciosa. Fonte: resultados do simulador.","caption")
    rows=[["Cenário","R<sub>c</sub>","Humana (%)","Caramujos (%)","Episódios/1.000","Redução (%)"]]
    for n,x in m.items():
        rows.append([n,fmt(x["rc"],3),fmt(x["prevalencia_humana_final_pct"]),fmt(x["prevalencia_caramujos_final_pct"]),fmt(x["episodios_por_1000"],1),fmt(x["episodios_evitados_pct"],1)])
    d.add(table(rows,[105,45,70,72,89,CW-381]))
    d.gap(3)
    d.p("<b>Tabela 2.</b> Indicadores ao final de cinco anos (prevalência final, episódios acumulados por mil habitantes e redução relativa dos episódios em relação à referência).","caption")
    d.add(chart("incidencia_acumulada.png"))
    d.p("<b>Figura 2.</b> Episódios novos acumulados de infecção humana por mil habitantes. Reinfecções podem ser computadas; não são pessoas únicas. Fonte: simulação.","caption")
    d.p(f"Sem controle adicional, a prevalência humana cresceu para {fmt(ref['prevalencia_humana_final_pct'])}%. Tratamento isolado e água/saneamento isolado produziram prevalências finais próximas ({fmt(tr['prevalencia_humana_final_pct'])}% e {fmt(wash['prevalencia_humana_final_pct'])}%), mas números acumulados de episódios distintos ({fmt(tr['episodios_por_1000'],1)} e {fmt(wash['episodios_por_1000'],1)} por mil). A intervenção combinada apresentou a menor prevalência final, {fmt(co['prevalencia_humana_final_pct'])}%, e {fmt(co['episodios_evitados_pct'],1)}% menos episódios novos que a referência. Seu R<sub>c</sub> = {fmt(co['rc'],3)} indica que a transmissão não se sustenta próximo ao equilíbrio livre neste modelo, mas não garante ausência de infecção ao fim do horizonte.","small")

    # PÁGINA 4 — Sensibilidade, discussão e conclusão.
    d.newpage()
    d.p("4   Sensibilidade e discussão","heading")
    d.p("As taxas β<sub>h</sub> e β<sub>m</sub> foram multiplicadas simultaneamente por fatores de 0,80 a 1,20, inclusive, mantendo os demais parâmetros fixos. Esta análise determina a robustez das conclusões em relação a uma incerteza especificada, sem atribuir uma distribuição de probabilidade aos parâmetros.")
    rr=[["Cenário","R<sub>c</sub> (−20%)","R<sub>c</sub> (+20%)"]]
    for n in m:
        low=next(x for x in s if x["cenario"]==n and x["fator"]==.8)
        high=next(x for x in s if x["cenario"]==n and x["fator"]==1.2)
        rr.append([n,fmt(low["rc"],3),fmt(high["rc"],3)])
    d.add(table(rr,[CW*.52,CW*.24,CW*.24]))
    d.gap(3)
    d.p("<b>Tabela 3.</b> Extremos da variação conjunta de ambas as taxas de transmissão. Os valores de R<sub>c</sub> são calculados pela equação do modelo.","caption")
    d.add(chart("limiar_controle.png"))
    d.p("<b>Figura 3.</b> Limiar do número de reprodução em função de uma redução hipotética igual nas duas vias (w = a) e da remoção adicional τ. A linha escura separa R<sub>c</sub> &gt; 1 de R<sub>c</sub> &lt; 1. A grade é um experimento complementar, distinto dos quatro cenários da Figura 1.","caption")
    d.p(f"O cenário combinado manteve R<sub>c</sub> entre {fmt(cmin['rc'],3)} e {fmt(cmax['rc'],3)}, com prevalência humana final entre {fmt(cmin['prevalencia_final_pct'])}% e {fmt(cmax['prevalencia_final_pct'])}%. Os controles isolados cruzaram o limiar quando as taxas foram reduzidas em 20%; portanto, sua suficiência é sensível às hipóteses de transmissão. Na Figura 3, reduzir ambos os fluxos diminui o número de reprodução, e um aumento de τ também reduz esse indicador por encurtar o período infeccioso.")
    d.p("O padrão observado é coerente com a importância de estratégias que atuam simultaneamente sobre o hospedeiro humano e o ambiente (1,4,5). Contudo, o modelo usa população humana fechada, tamanho fixo de caramujos, mistura homogênea, taxa de tratamento contínua e ausência de sazonalidade, migração, carga parasitária, imunidade parcial ou reservatórios animais. Não estima custos, cobertura real, morbidade nem periodicidade de campanhas. Para uso aplicado, são indispensáveis calibração e validação externa com dados locais de infecção humana e de caramujos, além da consideração de heterogeneidade espacial.")
    d.p("5   Conclusão","heading")
    d.p("O simulador oferece uma ferramenta transparente e de fácil reprodução para ensinar por que a interrupção de uma helmintíase de transmissão indireta depende do ciclo como um todo. Nas premissas ilustrativas, o controle integrado foi o único com R<sub>c</sub> &lt; 1 no cenário central. O resultado é experimental e não constitui recomendação operacional para municípios.","small")

    # PÁGINA 5 — Transparência, fontes e prompts.
    d.newpage()
    d.p("6   Reprodutibilidade e disponibilidade","heading")
    d.p("Foram executados oito testes automatizados: conservação analítica, conservação e positividade numérica, equilíbrio livre de infecção, cálculo de R<sub>c</sub> pela matriz de próxima geração, interrupção de vias, efeito dos controles, convergência e validação de entradas. Todos passaram; as simulações também foram repetidas com tolerâncias 100 vezes menores, com diferenças absolutas inferiores a 10<super>−6</super> nas trajetórias. Essa verificação confirma consistência computacional, não validade epidemiológica externa.","small")
    code_text = f'<b>Código e artigo:</b> {link(repo)}. <b>Prompts de IA:</b> {link(repo+"/blob/HEAD/fontes/prompts_IA.md","fontes/prompts_IA.md (GitHub)")}. ' if repo else '<b>Código e artigo:</b> repositório GitHub a publicar (URL ainda não informada). <b>Prompts de IA:</b> arquivo <i>fontes/prompts_IA.md</i> da pasta entregue. '
    d.p(code_text+"A pasta inclui séries sintéticas em CSV, resultados, código-fonte e testes. Para reprodução: <i>python simular.py</i> e <i>python -m unittest discover -s tests -v</i>.","small")
    d.p("7   Declaração de uso de IA e prompts","heading")
    d.p("O ChatGPT (OpenAI) apoiou a pesquisa bibliográfica, formulação, programação e redação. Os prompts profissionais abaixo são reformulações documentais, não transcrições literais de mensagens separadas; as versões completas estão no arquivo de prompts.","small")
    for t in [
        "<b>P1 – Seleção:</b> identifique uma doença tropical negligenciada de transmissão indireta, relevante para Pernambuco; fundamente-a em fontes confiáveis.",
        "<b>P2 – Modelagem:</b> formule um SEIS–SEI humano-caramujo, declare hipóteses, unidades, equações e derive R<sub>c</sub> pelo método de próxima geração.",
        "<b>P3 – Código:</b> implemente em Python experimentos reprodutíveis com quatro cenários e exportação de séries e figuras; distinga hipóteses de dados reais.",
        "<b>P4 – Verificação:</b> teste conservação, positividade, equilíbrio, limiar e convergência; examine sensibilidade de ±20% na transmissão.",
        "<b>P5 – Artigo:</b> redija e revise o texto científico, inclua limitações, evidências, disponibilidade de código e transparência quanto ao auxílio de IA."
    ]: d.p(t,"small")
    d.p("Referências","heading")
    refs=[
      "1. World Health Organization. <i>Schistosomiasis</i>. Fact sheet (2026). "+link("https://www.who.int/news-room/fact-sheets/detail/schistosomiasis","who.int – Esquistossomose")+".",
      "2. Brasil. Ministério da Saúde. <i>Esquistossomose</i>. Saúde de A a Z. "+link("https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/e/esquistossomose/esquistossomose","gov.br – Esquistossomose")+".",
      "3. Brasil. Ministério da Saúde. <i>Vigilância da esquistossomose mansoni: diretrizes técnicas</i>. Brasília (2024), p. 26–27. "+link("https://bvsms.saude.gov.br/bvs/publicacoes/vigilancia_esquistossome_mansoni_diretrizes_tecnicas.pdf#page=27","Documento técnico")+".",
      "4. Kanyi, E., Afolabi, A. S. &amp; Onyango, N. O. Mathematical Modeling and Analysis of Transmission Dynamics and Control of Schistosomiasis. <i>J. Appl. Math.</i> 2021, 6653796 (2021). "+link("https://doi.org/10.1155/2021/6653796","doi:10.1155/2021/6653796")+".",
      "5. Gurarie, D. et al. The human-snail transmission environment shapes long term schistosomiasis control outcomes. <i>PLoS Negl. Trop. Dis.</i> 12, e0006514 (2018). "+link("https://doi.org/10.1371/journal.pntd.0006514","doi:10.1371/journal.pntd.0006514")+".",
      "6. Diekmann, O., Heesterbeek, J. A. P. &amp; Roberts, M. G. The construction of next-generation matrices for compartmental epidemic models. <i>J. R. Soc. Interface</i> 7, 873–885 (2010). "+link("https://doi.org/10.1098/rsif.2009.0386","doi:10.1098/rsif.2009.0386")+".",
      "7. Albuquerque, J. <i>Fundamentals of Computational Epidemiology</i>. Página da disciplina 06280/06278 (2016). "+link("https://jonesalbuquerque.blogspot.com/2016/03/ComputationalEpidemiology.html","Website da disciplina")+".",
    ]
    for r in refs: d.p(r,"ref")
    d.p("Fontes eletrônicas consultadas em 28 de dezembro de 2026. Não houve utilização de dados individuais ou coleta de dados em seres humanos.","ref")
    d.end()
    print("PDF gerado:", ROOT/"artigo"/"Artigo_Esquistossomose.pdf")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",help="URL real do repositório: https://github.com/usuario/repositorio")
    args=parser.parse_args()
    if args.repo:
        args.repo=args.repo.rstrip("/")
        if not re.fullmatch(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",args.repo):
            parser.error("informe a URL raiz do repositório no GitHub")
    gerar(args.repo)
