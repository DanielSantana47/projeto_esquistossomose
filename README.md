# Modelo epidemiológico da esquistossomose mansoni

**Disciplina:** 06280 — Mathematical-Computational Modeling Applied to Epidemiology (2026.2), UFRPE.  
**Autor:** Daniel da Silva Santana Chastel Inacio.

## Objetivo

Simular um modelo compartimental **SEIS–SEI** para representar o ciclo indireto humano–caramujo de *Schistosoma mansoni*. O código compara intervenções de tratamento, acesso à água segura/saneamento e as duas combinadas, usando um cenário sintético. Não é uma previsão clínica ou epidemiológica real.

## Estrutura

- `modelo.py`: parâmetros, EDOs, matriz de próxima geração e integração.
- `simular.py`: quatro cenários, séries diárias, métricas, gráficos, sensibilidade e limiar de controle.
- `tests/test_modelo.py`: oito testes automatizados.
- `resultados/`: CSVs, resumo JSON, gráficos e registro dos testes já executados.
- `artigo/Artigo_Esquistossomose.pdf`: artigo em PDF.
- `artigo/gerar_artigo.py`: código-fonte do PDF, incluindo o texto.
- `fontes/referencias.md`: fontes bibliográficas com links e uso de cada uma.
- `fontes/prompts_IA.md`: documentação de uso de IA e prompts profissionais.
- `assets/`: brasão extraído do modelo e fontes tipográficas com licença.

## Como executar

Requer Python 3.10 ou superior. Abra o terminal na raiz do projeto.

```bash
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate
python -m pip install -r requirements.txt
python simular.py
python -m unittest discover -s tests -v
```

As dependências foram testadas em Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8 e ReportLab 4.4.10. Para reproduzir o PDF, rode:

```bash
python artigo/gerar_artigo.py
```

Para personalizar a simulação de maneira independente do artigo, use `python simular.py --dias 365 --saida resultados_exploratorios`. O artigo usa os resultados padrão de 1.825 dias; não sobrescreva esses resultados com outro horizonte ao reproduzir o PDF.

## Como completar a entrega no GitHub

1. Crie um repositório público no GitHub (por exemplo, `modelo-esquistossomose`). Não publique dados pessoais além do necessário; confira o artigo e seu e-mail institucional.
2. Na raiz, execute o comando abaixo substituindo *USUARIO* e *REPOSITORIO* pelo endereço real (o PDF é regenerado com links clicáveis para código e prompts). Se o repositório for privado, garanta acesso ao professor.
   ```bash
   python artigo/gerar_artigo.py --repo https://github.com/USUARIO/REPOSITORIO
   ```
3. Faça upload desta pasta (se usar Git, utilize o procedimento habitual de git init/add/commit/remote/push). Inclua o PDF atualizado, código, resultados e fontes.
4. Confira que o PDF e o arquivo de prompts abrem e que os links estejam corretos. Cole o link do repositório na planilha da disciplina:
   https://docs.google.com/spreadsheets/d/1-x_Rni046XU9gGRRUXoUfGC0-4zcv_xgJmK8VFywH9g/edit?usp=sharing

## Observações científicas

- Os compartimentos são frações; as populações são normalizadas a 1. O sistema não inclui demografia humana e assume reposição constante dos caramujos.
- A prevalência simulada é E+I; I indica eliminação de estágios infectantes, não necessariamente sintomas.
- O indicador de episódios acumulados por mil habitantes inclui reinfecções e não representa pessoas únicas.
- O limiar Rc é o raio espectral da matriz de próxima geração. Rc² corresponde ao percurso completo humano–caramujo–humano.
- Os parâmetros não foram calibrados com dados de Pernambuco; a validação é apenas matemática/numérica. Não use o modelo para orientar tratamento individual.

O artigo e o código tiveram apoio de inteligência artificial, declarado em `fontes/prompts_IA.md`.
"# projeto_esquistossomose" 
