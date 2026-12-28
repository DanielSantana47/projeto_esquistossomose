# Registro de utilização de inteligência artificial

**Ferramenta:** ChatGPT (OpenAI).  
**Data:** 28/12/2026.  
**Finalidade:** apoio à seleção da doença, busca de referências, formulação matemática, implementação, verificação, apresentação dos resultados e redação acadêmica.


### Prompt 1 — Seleção e justificativa do problema epidemiológico

> Atue como pesquisador em epidemiologia computacional. Selecione uma doença tropical negligenciada que possua um mecanismo de transmissão distinto do contato direto, com relevância para o contexto brasileiro e pernambucano. Justifique a escolha com fontes institucionais e literatura científica verificável; descreva o ciclo biológico e identifique as intervenções que podem ser representadas por um modelo compartimental. Não invente estatísticas, referências nem dados epidemiológicos.

### Prompt 2 — Formulação matemática e hipóteses do modelo

> Proponha um modelo determinístico de equações diferenciais ordinárias para a esquistossomose mansoni, com humanos suscetíveis, expostos e infecciosos, reinfecção após a remoção e caramujos suscetíveis, expostos e infecciosos. Represente as duas vias de transmissão por taxas efetivas, distinguindo reduções de contaminação fecal, exposição à água e remoção por tratamento. Declare as unidades, condições iniciais, pressupostos e limitações; derive o número de reprodução pelo método da matriz de próxima geração e verifique a conservação e não negatividade das populações.

### Prompt 3 — Implementação e experimentos reprodutíveis

> Implemente em Python um pacote simples, modular e documentado para resolver numericamente o modelo com SciPy, gerar séries diárias e exportar CSVs e gráficos de alta resolução. Compare referência, tratamento, água/saneamento e intervenção combinada ao longo de cinco anos, sob as mesmas condições iniciais. Use parâmetros ilustrativos, identifique os que se apoiam na literatura e não apresente as curvas como projeções reais de Pernambuco.

### Prompt 4 — Validação e análise de sensibilidade

> Crie testes automatizados para conservação, positividade, solução livre de infecção, equivalência entre a fórmula analítica de reprodução e o raio espectral da matriz de próxima geração, interrupção das vias de transmissão, efeito dos controles, convergência numérica e entradas inválidas. Explore variações simultâneas de ±20% nas taxas de transmissão e visualize o limiar de controle. Relate somente métricas efetivamente calculadas e reconheça que verificação numérica não é validação empírica.

### Prompt 5 — Artigo e transparência da entrega

> Redija um artigo científico conciso em português, de 2 a 6 páginas, inspirado no formato de Scientific Reports e utilizando o cabeçalho institucional do PDF fornecido. Inclua resumo, problema, métodos, equações, resultados calculados, discussão, limitações, referências verificadas, disponibilidade de código/dados e declaração de uso de IA. Gere o PDF, confira todas as páginas e prepare arquivos de código, resultados, fontes e prompts para publicação. Não fabrique um endereço de GitHub, nem declare publicação sem confirmação.
