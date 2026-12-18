# Manual do GitHub Profissional

O GitHub renderiza o README da branch padrão do repositório público [Had-Yel/Had-Yel](https://github.com/Had-Yel/Had-Yel) no perfil [Had-Yel](https://github.com/Had-Yel). O README usa Markdown para o conteúdo e SVGs versionados para a apresentação visual. As imagens usam referências relativas, de modo que o mesmo arquivo funciona na página do perfil e no repositório. [Documentação do README de perfil](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)

## Onde editar

| Caminho | Conteúdo |
| --- | --- |
| [config/perfil.json](config/perfil.json) | Dados públicos do perfil, projetos, casos, competências e currículo |
| [config/tema.json](config/tema.json) | Paleta, contraste dos textos e escala do calendário |
| [scripts/gerar_perfil.py](scripts/gerar_perfil.py) | Gera o README, o cabeçalho e os cartões dos projetos |
| [scripts/gerar_curriculo.py](scripts/gerar_curriculo.py) | Gera o currículo público em PDF |
| [scripts/github_dados.py](scripts/github_dados.py) | Consulta e valida os dados de atividade, repositórios e linguagens |
| [scripts/atualizar_metricas.py](scripts/atualizar_metricas.py) | Converte os dados em gráficos SVG |
| [assets/perfil/](assets/perfil/) e [assets/github/](assets/github/) | Arquivos visuais gerados |
| [.github/workflows/atualizar-perfil.yml](.github/workflows/atualizar-perfil.yml) | Gatilhos, testes e publicação automática |

O layout combina cartões escuros, realces violeta e ciano e uma vista isométrica do calendário. A identidade visual foi inspirada no portfólio de Pedro Dutra. O desenho vetorial e a implementação foram produzidos para este perfil. [Referência visual](https://github.com/dutrapedro06/dutrapedro06)

A animação do cabeçalho roda algumas vezes e respeita a preferência do sistema por movimento reduzido. As descrições e listas principais continuam legíveis como Markdown no celular.

## Atualizar projetos, casos e tecnologias

Em `config/perfil.json`, acrescente a entrada abaixo à lista `projetos`, separando os objetos com vírgula. Use um identificador único com letras minúsculas e hífens. Os temas disponíveis são `rede`, `camadas` e `infra`. Os acentos disponíveis são `violeta`, `ciano` e `lilas`. Use `link` quando houver uma página pública autorizada.

```json
{
  "id": "novo-projeto",
  "nome": "Nome público do projeto",
  "chamada": "Função em uma linha",
  "acento": "ciano",
  "tema": "rede",
  "etapa": "Protótipo",
  "resumo": "Explique o problema, a solução e o estágio real em duas frases.",
  "tecnologias": ["Python", "FastAPI"]
}
```

- Para atualizar a trajetória, edite as listas `experiencia`, `atuacao` e `formacao`. Registre o período conforme a documentação profissional.
- Para adicionar um estudo de caso, copie um item de `casos` e preencha `titulo`, `problema`, `solucao`, `participacao` e `evidencia`. Prefira evidências de implementação, validação ou entrega quando não houver indicadores com divulgação autorizada.
- Para adicionar uma tecnologia, acrescente seu nome a `itens` no grupo correspondente. Para um novo grupo, use a estrutura `{"grupo": "Nome do grupo", "itens": ["Ferramenta"]}`.
- Para alterar a identidade visual, edite as cores hexadecimais em `config/tema.json`. A lista `calor` usa cinco cores, da célula sem atividade ao nível mais intenso.
- Para atualizar o currículo, ajuste os campos públicos no JSON e execute o gerador do PDF. Confira a página exportada, principalmente após ampliar os textos ou acrescentar experiências.

Revise as informações antes de enviá-las ao repositório. Use uma redação aprovada para divulgação, com descrições de arquitetura em nível geral. Exclua nomes e marcas de clientes, datas que permitam reidentificação, códigos, caminhos internos, credenciais, dados pessoais e métricas comerciais.

## Gerar localmente

Na raiz da pasta **GitHub Profissional**, use Python 3.12 ou superior. No Windows com o lançador do Python, pode usar `py -3.12` em lugar de `python`. Somente o gerador de PDF requer o ReportLab.

```powershell
python scripts/gerar_perfil.py
python scripts/gerar_perfil.py --check
python -m unittest discover -s tests
python scripts/atualizar_metricas.py

python -m pip install "reportlab>=4.4,<5"
python scripts/gerar_curriculo.py
```

Abra o README e o PDF para conferir a nova versão. O modo `--check` compara os arquivos editoriais com o que o JSON gera. Ao apagar ou renomear um projeto, remova manualmente o SVG antigo da pasta `assets/perfil/`.

## Como as métricas são calculadas

- O total histórico soma as contagens diárias desde a criação da conta, sem sobrepor os períodos. O calendário e o histórico mensal cobrem a janela móvel de 365 dias em UTC. Os meses das extremidades podem estar incompletos.
- O calendário em 3D usa os mesmos números do 2D. A altura segue uma escala logarítmica para manter picos grandes legíveis. As barras mensais exibem contagens.
- A página pública do GitHub fornece a contagem anônima por dia. Quando o token do workflow também consegue consultar a API GraphQL, o script usa sua resposta se os números diários coincidirem com os do calendário público. Uma falha na fonte obrigatória interrompe a execução antes de publicar SVGs parciais. [Referência de contribuições do GitHub](https://docs.github.com/en/account-and-profile/reference/profile-contributions-reference)
- As contagens de repositórios, estrelas e forks recebidos vêm da API REST e abrangem repositórios públicos da conta, excluindo forks de outros autores. As linguagens usam bytes informados pelo GitHub para esses projetos, com exclusão do próprio repositório de perfil na distribuição. A consulta de linguagens é feita sem credencial e os gráficos contêm apenas agregados. [API de repositórios do GitHub](https://docs.github.com/en/rest/repos/repos)

### Contagens privadas agregadas

Em [seu perfil GitHub](https://github.com/Had-Yel), acesse **Contribution settings → Private contributions** para que o próprio calendário público inclua as contagens anônimas de atividade privada. O workflow passa a ler os números assim que o GitHub os disponibilizar. A opção permite a divulgação de contagens diárias agregadas e preserva a visibilidade de cada repositório. [Configuração de contribuições privadas](https://docs.github.com/en/account-and-profile/how-tos/contribution-settings/manage-visibility-settings-for-private-contributions-and-achievements)

Existe também a opção de GraphQL autenticado com o secret de repositório `PROFILE_METRICS_TOKEN`. Use-a se quiser autorizar a leitura de agregados pela conta e houver necessidade de consultar a API em vez do calendário público. Em **Settings → Secrets and variables → Actions**, configure um token clássico de curta duração com `read:user` para a conta Had-Yel. Verifique o que o GitHub disponibiliza ao token e evite conceder `repo` só para os cartões. O script valida a conta do token e solicita via GraphQL apenas datas e contagens. O GitHub define a cobertura segundo permissões, configurações de visibilidade e regras de atribuição. [Campos GraphQL de contribuições](https://docs.github.com/en/graphql/reference/users#contributionscollection)

## Publicar alterações

Antes de editar, sincronize a cópia com `git pull --ff-only`. Depois de ajustar os arquivos e rodar os geradores, revise o diff. Exemplo para uma atualização editorial com novo PDF.

```powershell
git status --short
git diff
git add config/perfil.json README.md assets/perfil docs/curriculo-hadyel-oliveira.pdf
git diff --cached --check
git commit -m "Atualiza o portfólio profissional"
git push origin main
```

O workflow atualiza as métricas em pushes na branch `main`, diariamente às 09h23 UTC (06h23 em Brasília) e sob demanda. O bot faz commit apenas quando há alteração em `assets/github/`. A sincronização com `git pull --ff-only` traz as atualizações do bot. [Gatilhos do GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

## Investigar falhas na automação

1. Abra [Actions → Atualizar portfólio](https://github.com/Had-Yel/Had-Yel/actions/workflows/atualizar-perfil.yml) e selecione a execução com falha.
2. Se falhar a verificação editorial, execute localmente `python scripts/gerar_perfil.py` e versione o README e os SVGs atualizados.
3. Se falhar a coleta, confira a disponibilidade do GitHub, limites da API e a validade do secret opcional. Uma mudança na página de contribuições pode exigir atualizar o parser e o teste correspondente. A coleta preserva o snapshot publicado enquanto a fonte estiver incompleta.
4. Se falhar o push por haver outro commit na `main`, confira a execução disparada pelo push mais recente. Para executar novamente, selecione **Run workflow → main**.
5. Se o agendamento ficar desativado após inatividade prolongada do repositório público, reative o workflow na aba **Actions**.
