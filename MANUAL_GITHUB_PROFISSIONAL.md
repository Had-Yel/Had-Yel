# Manual do GitHub Profissional

O perfil público [Had-Yel](https://github.com/Had-Yel) mostra o README da branch `main` de [Had-Yel/Had-Yel](https://github.com/Had-Yel/Had-Yel). O conteúdo fica em Markdown e JSON. Os recursos gráficos são SVGs versionados e o currículo para download é o PDF que o titular aprovou para o perfil.

## Estrutura

| Caminho | O que editar |
| --- | --- |
| [config/perfil.json](config/perfil.json) | Trajetória, cursos, projetos, casos, tecnologias, contatos e disponibilidade |
| [config/tema.json](config/tema.json) | Paleta, superfícies, contraste e escala de cores do calendário |
| [config/icones.json](config/icones.json) e [config/icones-devicon.json](config/icones-devicon.json) | Vetores Simple Icons e Devicon, empacotados localmente |
| [scripts/gerar_perfil.py](scripts/gerar_perfil.py) | Navegação, conteúdo, links e geração do README e da página do DÔBLA |
| [scripts/componentes.py](scripts/componentes.py) | Banner, seções, botões, cartões, ícones e rodapé |
| [scripts/visual.py](scripts/visual.py) | Funções compartilhadas para SVG e arquivos |
| [scripts/github_dados.py](scripts/github_dados.py) | Coleta de atividade, repositórios e linguagens |
| [scripts/atualizar_metricas.py](scripts/atualizar_metricas.py) | Gráficos de atividade em SVG |
| [assets/perfil/](assets/perfil/) e [assets/github/](assets/github/) | Recursos gráficos gerados |
| [docs/](docs/) | Página pública de visão geral do DÔBLA e currículo em PDF |
| [.github/workflows/atualizar-perfil.yml](.github/workflows/atualizar-perfil.yml) | Validação e atualização automática das métricas |

O gerador editorial e o de métricas usam Python 3.12+ e a biblioteca padrão. Os vetores multicoloridos vêm de Devicon v2.18.0 ([licença MIT](docs/LICENCA_DEVICON.txt)) e os vetores de uma cor vêm de [Simple Icons 16.41.0](https://github.com/simple-icons/simple-icons/tree/16.41.0) (CC0 1.0). Os pictogramas de conceitos são originais e recebem rótulos textuais. Todos os arquivos são versionados localmente. As marcas identificam as respectivas tecnologias.

## Composição e compatibilidade

A referência de Pedro Dutra combina um banner animado com elementos de terminal, botões de serviço externo, títulos numerados, cartões em pares e calendários dinâmicos. A reformulação usa essa lógica de leitura com uma identidade própria, usando um diagrama do processo de trabalho, componentes vetoriais locais e botões e cartões ligados por links HTML do GitHub. [Perfil de referência](https://github.com/dutrapedro06/dutrapedro06/tree/8dd9dad2b2e4f6333f7096e559fef42262d624b9)

- Os SVGs abaixo de 600 px são servidos por `<picture>` para o banner, resumo profissional, cartão principal do DÔBLA e cartão de atividade. Os cartões menores usam largura fixa com limite de 100% imposto pelo GitHub e passam para uma coluna quando a dupla não cabe.
- Os efeitos de entrada e crescimento dos gráficos usam CSS interno. O SVG usa SMIL para alternar textos, deslocar traços e variar as cores do título e dos indicadores. O banner revela cada frase por uma máscara SVG animada. Com movimento reduzido, a máscara e os deslocamentos são desativados, e as frases continuam alternando por opacidade.
- A interação ocorre nos links e nas seções expansíveis nativas do GitHub. Recursos que precisariam de JavaScript dentro de imagens, como menus, cliques nas células do calendário ou tooltips personalizados embutidos no README, ficam representados por imagens e links para a atividade nativa. [SVG usado como imagem](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/SVG_as_an_image) · [Seções expansíveis no GitHub](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-collapsed-sections)

## Atualizar conteúdo

Em `config/perfil.json`, use `experiencia`, `formacao` e `idiomas` para atualizar a trajetória. Em `casos`, copie um item e preencha `titulo`, `problema`, `solucao` e `participacao`. Inclua `evidencia` quando houver registro autorizado para divulgação.

Para acrescentar um projeto, adicione um objeto à lista `projetos`. O primeiro recebe o cartão de destaque. Os seguintes são dispostos em pares quando há espaço. Use identificadores únicos e os temas `rede`, `camadas` ou `infra`. Um `link` opcional abre a página pública do projeto. Na sua ausência, o cartão abre a descrição pública em `docs/ecossistema-dobla.md`.

```json
{
  "id": "novo-projeto",
  "nome": "Novo projeto",
  "chamada": "Função em uma linha",
  "acento": "ciano",
  "tema": "rede",
  "etapa": "Privado · Protótipo",
  "resumo": "Descreva a função do projeto e sua maturidade.",
  "tecnologias": ["Python", "FastAPI"]
}
```

Para alterar uma categoria em `tecnologias`, edite as entradas `[identificador, rótulo, cor, contexto]` em `icones`. Use o contexto comprovado para cada competência. Os seis cartões distinguem atuação profissional, prática, experimentação, estudo, formação acadêmica, laboratório e uso em projetos autorais. O identificador aponta para um vetor local ou um pictograma de `scripts/componentes.py`. A paleta vem de `config/tema.json`. A lista `calor` contém cinco cores, da célula sem atividade ao nível mais alto.

Para atualizar o currículo, substitua `docs/curriculo-hadyel-oliveira.pdf` pelo arquivo aprovado e sincronize os fatos relevantes no JSON. O gerador usa o caminho estável do PDF. Revise também o conteúdo embutido e os contatos do novo arquivo. O repositório é público.

Antes de publicar, confira a autorização do conteúdo. Os estudos de caso do README usam descrições anonimizadas e evidências de implementação, validação ou entrega. Exclua informações de clientes, credenciais, nomes de repositórios privados, detalhes internos e resultados sem comprovação.

## Gerar e publicar

Após sincronizar a cópia local com `git pull --ff-only`, rode estes comandos na pasta **GitHub Profissional**. No Windows, `py -3.12` também pode ser usado em lugar de `python`.

```powershell
python scripts/gerar_perfil.py
python scripts/gerar_perfil.py --check
python -m unittest discover -s tests
python scripts/atualizar_metricas.py
```

Revise o README, o PDF e as mudanças do Git. Ao remover um projeto, remova também os SVGs correspondentes. Use um commit com os arquivos alterados e envie para a `main`.

```powershell
git status --short
git diff
git add config README.md docs assets scripts
git diff --cached --check
git commit -m "Atualiza o portfólio profissional"
git push origin main
```

A versão anterior à reformulação está preservada na tag `portfolio-v1` e no histórico do repositório. Para recuperar uma versão em uma branch de trabalho, use `git switch -c revisao-portfolio-v1 portfolio-v1`. [Versão anterior](https://github.com/Had-Yel/Had-Yel/tree/portfolio-v1)

## Métricas e automação

O total histórico agrega os calendários desde a criação da conta. A janela recente contém 365 dias em UTC, sem duplicar os dias no cálculo histórico. O calendário 3D usa os dados do calendário 2D com altura logarítmica. O painel mensal inclui os meses parciais nas extremidades.

A API REST limita a contagem aos repositórios públicos próprios, excluindo cópias em fork. As linguagens estão em bytes de código dos repositórios públicos, incluindo os scripts deste perfil. A consulta de linguagens é anônima. A distribuição pode mostrar uma única linguagem quando só ela estiver registrada pelo GitHub. [API de repositórios](https://docs.github.com/en/rest/repos/repos)

Para os agregados do perfil, a coleta usa o calendário público, inclusive as contagens privadas anonimizadas quando habilitadas em **Contribution settings → Private contributions**. Com o token padrão do workflow, a saída GraphQL só substitui o calendário público se os números diários coincidirem. O secret opcional `PROFILE_METRICS_TOKEN` permite usar o GraphQL diretamente com autorização da conta e escopo `read:user`. A coleta solicita datas e contagens, valida a conta e interrompe a publicação quando os dados estão incompletos. [Visibilidade de contribuições](https://docs.github.com/en/account-and-profile/how-tos/contribution-settings/manage-visibility-settings-for-private-contributions-and-achievements) · [Campos GraphQL](https://docs.github.com/en/graphql/reference/users#contributionscollection)

O workflow roda em pushes na `main`, diariamente às 09h23 UTC (06h23 em Brasília) e sob demanda. O bot faz commit apenas quando os SVGs de métricas mudam. O GitHub pode atrasar a execução programada e suspender o agendamento depois de inatividade em repositórios públicos. [Gatilhos do GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

### Diagnosticar falhas

1. Abra [Atualizar portfólio](https://github.com/Had-Yel/Had-Yel/actions/workflows/atualizar-perfil.yml) e selecione a execução com falha.
2. Se a verificação editorial falhar, execute `python scripts/gerar_perfil.py` e versione as alterações.
3. Em falhas de coleta, confira disponibilidade do GitHub, limites da API e validade do secret opcional. Alterações na página pública do calendário podem exigir revisão do parser.
4. Se outro commit avançar a branch durante a publicação das métricas, confira a execução do push mais recente ou use **Run workflow → main**.
