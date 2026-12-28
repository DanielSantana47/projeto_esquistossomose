# Modelagem Compartimental da Transmissão da Esquistossomose Mansoni e Avaliação de Estratégias de Controle

Projeto acadêmico de modelagem matemática e epidemiologia computacional que investiga a dinâmica de transmissão da esquistossomose mansoni por meio de um modelo compartimental determinístico **SEIS–SEI**.

**Universidade Federal Rural de Pernambuco (UFRPE)** · Departamento de Estatística e Informática (DEINFO)  
Bacharelado em Sistemas de Informação · Disciplina 06280 — Mathematical-Computational Modeling Applied to Epidemiology · 2026.2

[Artigo científico](artigo/Artigo_Esquistossomose.pdf) · [Referências](fontes/referencias.md) · [Resultados](resultados/metricas.csv) · [Documentação de IA](fontes/prompts_IA.md)

## Sobre o projeto

A esquistossomose mansoni é uma doença tropical negligenciada cuja transmissão está associada à interação entre seres humanos, caramujos de água doce e condições de saneamento. Diferentemente de doenças de transmissão direta, seu ciclo biológico exige um hospedeiro intermediário.

Este projeto representa computacionalmente essas duas populações e avalia, em condições controladas, o impacto de diferentes estratégias de intervenção sobre a prevalência da infecção e o número de reprodução.

A implementação permite:

- simular a evolução temporal da infecção em humanos e caramujos;
- comparar cenários de tratamento, água segura e saneamento, e intervenção combinada;
- calcular o número de reprodução por meio da matriz de próxima geração;
- analisar a sensibilidade do modelo às variações nas taxas de transmissão;
- exportar séries temporais, indicadores e gráficos reproduzíveis;
- verificar as propriedades matemáticas e numéricas por meio de testes automatizados.

> [!IMPORTANT]
> Os resultados são provenientes de simulações com parâmetros ilustrativos e não representam previsões epidemiológicas reais. O modelo não foi calibrado com dados observacionais de Pernambuco ou de outra região.

## Modelo matemático

O modelo utiliza equações diferenciais ordinárias (EDOs) para representar o ciclo de transmissão entre humanos e caramujos.

| População | Compartimentos | Descrição |
| :--- | :--- | :--- |
| Humanos | Sₕ, Eₕ, Iₕ | Suscetíveis, expostos e infecciosos. Após a remoção da classe infecciosa, indivíduos retornam à suscetibilidade. |
| Caramujos | Sₘ, Eₘ, Iₘ | Suscetíveis, expostos e infecciosos. A população é renovada pela reposição de suscetíveis. |

```mermaid
flowchart TB
    subgraph H["População humana — SEIS"]
        direction LR
        SH["Suscetíveis"] --> EH["Expostos"]
        EH --> IH["Infecciosos"]
        IH -->|Remoção| SH
    end
    subgraph M["População de caramujos — SEI"]
        direction LR
        SM["Suscetíveis"] --> EM["Expostos"]
        EM --> IM["Infecciosos"]
    end
    IH -.->|Contaminação da água| SM
    IM -.->|Exposição à água| SH
```

As setas tracejadas representam a influência de uma população sobre a força de infecção da outra, e não a transferência de indivíduos entre populações. As fases larvárias livres são incorporadas às taxas efetivas de transmissão.

### Número de reprodução

O número de reprodução sob controle é obtido pelo raio espectral da matriz de próxima geração:

$$
R_c = \sqrt{\frac{b_h b_m \sigma_m}{g\,\mu_m(\sigma_m+\mu_m)}}
$$

em que $b_h$ e $b_m$ são as taxas efetivas de transmissão entre hospedeiros, $g$ é a taxa de remoção de humanos infecciosos, $\sigma_m$ é a taxa de progressão da infecção nos caramujos e $\mu_m$ é a taxa de renovação dos caramujos.

No modelo, $R_c<1$ indica estabilidade local do equilíbrio livre de infecção; $R_c>1$ indica possibilidade de invasão e persistência da transmissão. O cenário sem intervenções adicionais define $R_0$.

A solução numérica é calculada com o método adaptativo RK45, disponível em `scipy.integrate.solve_ivp`.

A formulação completa, os parâmetros e as condições iniciais estão descritos no [artigo científico](artigo/Artigo_Esquistossomose.pdf) e implementados em [modelo.py](modelo.py).

## Resultados

A simulação padrão considera um período de **1.825 dias (cinco anos)**, com prevalência inicial de 12% na população humana e 5% na população de caramujos.

| Cenário | R₍c₎ | Prevalência humana final | Episódios acumulados por mil habitantes | Redução de episódios |
| :--- | ---: | ---: | ---: | ---: |
| Referência | 1,872 | 42,30% | 715,4 | — |
| Tratamento | 1,152 | 12,35% | 460,7 | 35,6% |
| Água e saneamento | 1,119 | 12,21% | 192,9 | 73,0% |
| Combinado | 0,689 | 1,55% | 96,6 | 86,5% |

*Fonte: [resultados/metricas.csv](resultados/metricas.csv). As reduções são relativas ao cenário de referência. Os episódios incluem reinfecções, portanto não correspondem a pessoas únicas.*

![Evolução da prevalência simulada de esquistossomose em humanos e caramujos](resultados/prevalencia.png)

Nas condições centrais da simulação, a intervenção combinada foi a única que apresentou número de reprodução inferior a 1. Também demonstrou a menor prevalência ao final do horizonte e uma redução de 86,5% nos episódios acumulados em comparação ao cenário de referência.

### Análise de sensibilidade

As duas taxas de transmissão foram variadas simultaneamente entre −20% e +20%, mantendo-se os demais parâmetros fixos. No cenário combinado, $R_c$ permaneceu entre 0,551 e 0,826.

![Limiar de controle da transmissão em função das intervenções](resultados/limiar_controle.png)

A figura acima apresenta um experimento complementar com reduções iguais nas duas vias de transmissão e diferentes taxas adicionais de remoção por tratamento. O gráfico de [episódios acumulados](resultados/incidencia_acumulada.png) e os [dados de sensibilidade](resultados/sensibilidade.csv) também estão disponíveis no repositório.

## Tecnologias

| Tecnologia | Finalidade |
| :--- | :--- |
| Python | Implementação do modelo e organização dos experimentos |
| NumPy | Operações numéricas e algébricas |
| SciPy | Integração numérica das equações diferenciais |
| Matplotlib | Visualização e exportação de gráficos |
| unittest | Testes automatizados |
| ReportLab | Geração do artigo científico em PDF |

## Como executar

### Pré-requisitos

- Python 3.10 ou superior;
- acesso a um terminal;
- arquivos do projeto em uma mesma pasta, preservando a estrutura original.

O ambiente utilizado nos experimentos foi Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8 e ReportLab 4.4.10.

### 1. Instalar as dependências

Na raiz do projeto, crie um ambiente virtual:

```bash
python -m venv .venv
```

Ative-o conforme o sistema operacional.

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux ou macOS:**

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

### 2. Executar a simulação

```bash
python simular.py
```

O programa executa os quatro cenários, apresenta os indicadores no terminal e salva os resultados na pasta `resultados/`.

Para alterar o horizonte de simulação e salvar os novos arquivos separadamente:

```bash
python simular.py --dias 365 --saida resultados_exploratorios
```

Para explorar outros parâmetros, consulte a classe `Parametros`, as condições iniciais e o dicionário `CENARIOS` em `modelo.py`.

### 3. Executar os testes

```bash
python -m unittest discover -s tests -v
```

A suíte contém oito testes relativos à conservação das populações, positividade, equilíbrio livre de infecção, cálculo do número de reprodução, interrupção das vias de transmissão, comparação das intervenções, convergência numérica e validação de entradas.

Todos os oito testes passaram no ambiente de desenvolvimento. O [registro da execução](resultados/testes.txt) está disponível no projeto.

### 4. Gerar o artigo científico

Depois de executar a simulação padrão:

```bash
python artigo/gerar_artigo.py
```

O PDF será gerado em `artigo/Artigo_Esquistossomose.pdf`. Para inserir a URL real do repositório e os links de acesso à documentação de IA no artigo, utilize o argumento opcional `--repo`:

```bash
python artigo/gerar_artigo.py --repo https://github.com/USUARIO/REPOSITORIO
```

Substitua a URL do exemplo pelo endereço real do projeto. O gerador utiliza as métricas e os gráficos da simulação padrão de 1.825 dias; por isso, mantenha resultados de outros horizontes em pastas separadas.

## Estrutura do repositório

```text
.
├── artigo/
│   ├── Artigo_Esquistossomose.pdf
│   └── gerar_artigo.py
├── assets/
│   ├── brasao_ufrpe.png
│   └── fonts/
├── fontes/
│   ├── prompts_IA.md
│   └── referencias.md
├── resultados/
│   ├── grade_limiar.csv
│   ├── incidencia_acumulada.png
│   ├── limiar_controle.png
│   ├── metricas.csv
│   ├── prevalencia.png
│   ├── resumo.json
│   ├── sensibilidade.csv
│   ├── serie_*.csv
│   └── testes.txt
├── tests/
│   └── test_modelo.py
├── .gitignore
├── modelo.py
├── requirements.txt
├── simular.py
└── README.md
```

| Arquivo | Responsabilidade |
| :--- | :--- |
| `modelo.py` | Formulação das EDOs, parâmetros, número de reprodução e integração numérica. |
| `simular.py` | Execução dos cenários, cálculo de métricas, análise de sensibilidade e geração de gráficos. |
| `artigo/gerar_artigo.py` | Produção automatizada do artigo científico em PDF. |
| `tests/test_modelo.py` | Verificação matemática e numérica do modelo. |
| `fontes/` | Referências bibliográficas e documentação do auxílio de inteligência artificial. |
| `resultados/` | Séries temporais em CSV, indicadores, gráficos e registro de testes. |

## Limitações e reprodutibilidade

O sistema é determinístico e considera populações normalizadas, mistura homogênea, parâmetros constantes em cada cenário, ausência de sazonalidade e uma representação simplificada do tratamento e do ambiente aquático.

As taxas utilizadas são hipóteses de simulação; não foram ajustadas a séries epidemiológicas. Assim, os resultados permitem comparar mecanismos de controle dentro do modelo, mas não devem ser interpretados como estimativas para municípios ou utilizados para orientar tratamento individual. A verificação computacional não substitui calibração e validação externa.

## Documentação científica

- [Artigo científico em PDF](artigo/Artigo_Esquistossomose.pdf)
- [Referências bibliográficas e fundamentação dos parâmetros](fontes/referencias.md)
- [Registro de utilização de IA e prompts](fontes/prompts_IA.md)

## Autor

**Daniel da Silva Santana Chastel Inacio**  
Bacharelado em Sistemas de Informação — Universidade Federal Rural de Pernambuco (UFRPE)  
Período letivo 2026.2
