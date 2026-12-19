# Manual do GitHub Profissional

A base visual e estrutural é o repositório de Pedro Dutra, no commit `8dd9dad2b2e4f6333f7096e559fef42262d624b9`, adaptado com autorização do autor. A apresentação usa as mesmas dimensões de SVG, tipografia, paleta, ordem das sete seções e animações CSS e SMIL. As informações pessoais, os projetos, as conquistas e os números pertencem a Hadyel Oliveira. [Base do Pedro Dutra](https://github.com/dutrapedro06/dutrapedro06/tree/8dd9dad2b2e4f6333f7096e559fef42262d624b9)

## Arquivos

| Caminho | Função |
| --- | --- |
| [README.md](README.md) | Estrutura da página GitHub, ordem dos cards, links e ícones |
| [profile/gen_assets.py](profile/gen_assets.py) | Dados e gerador dos SVGs de cabeçalho, títulos, apresentação, conquistas, projetos e rodapé |
| [profile/theme.py](profile/theme.py) | Paleta e funções de SVG originais |
| [profile/gen_stats.py](profile/gen_stats.py) | Geração dos quatro cards dinâmicos, incluindo os calendários 2D e 3D com a legenda de origem |
| [profile/github_public.py](profile/github_public.py) | Leitura do calendário público e dos dados públicos de repositórios |
| [docs/experiencia-e-projetos.md](docs/experiencia-e-projetos.md) e [docs/ecossistema-dobla.md](docs/ecossistema-dobla.md) | Trajetória, casos anonimizados e visão geral do DÔBLA |
| [docs/curriculo-hadyel-oliveira.pdf](docs/curriculo-hadyel-oliveira.pdf) | Currículo aprovado, servido no perfil com caminho público estável |
| [.github/workflows/stats.yml](.github/workflows/stats.yml) | GitHub Actions para atualizar os SVGs de métricas |

A implementação usa Python 3.12 e a biblioteca padrão. O README usa [Shields.io](https://shields.io/) nos três botões superiores. A grade escura está em [profile/tech-stack.svg](profile/tech-stack.svg) e preserva 12 ícones por linha. As fontes dos emblemas estão em [CREDITOS.md](CREDITOS.md).

## Atualizar conteúdo

- Para alterar apresentação, formação ou conquistas, edite as listas em `header`, `about` ou `achievements` de `profile/gen_assets.py`. Use os tamanhos atuais e verifique frases longas no SVG renderizado.
- Para substituir ou acrescentar cards, edite `PUBLIC`, `SMALL` ou `BUILDING`, preserve a largura de 49% nos pares do README e atualize também o texto alternativo e o destino. Os cards de casos B2B abrem estudos anonimizados. A etiqueta **CASO** indica um estudo de caso público, sem expor o repositório de trabalho.
- Para trocar emblemas, edite os grupos de `profile/tech-stack.svg` e o texto alternativo no README. Preserve a sequência e a grade de 12 por linha. As categorias textuais são editadas no README e podem conter outras tecnologias.
- Para atualizar o currículo, substitua o PDF no caminho atual pelo arquivo aprovado e confira os dois links do README.
- Para preservar o movimento, mantenha os elementos `animate`, `animateTransform`, as máscaras e suas referências. O banner usa um ciclo de quatro frases de 3,5 segundos. As animações do rodapé e o brilho dos cards se repetem. As entradas dos cards de atividade executam ao carregar a imagem. Se o GitHub servir um SVG antigo depois de editar uma animação, confira o arquivo bruto e a resposta do perfil antes de mudar o nome do arquivo.

## Atualizar métricas e publicar

O calendário público de **Had-Yel** fornece as contagens diárias do GitHub. Os indicadores acumulados usam o intervalo de 01/01/2026 até a data da geração. Os calendários 2D e 3D e o indicador anual usam uma janela de até 365 dias a partir do mesmo marco. A contagem de repositórios é um retrato dos públicos próprios, sem forks. O calendário nativo do perfil conserva o período definido pelo GitHub.

O segundo card usa o total de commits via GraphQL quando o token cobre o mesmo calendário que o GitHub mostra publicamente. Se essa cobertura estiver indisponível, o mesmo card mostra dias ativos no último ano. A geração pública funciona sem secret. O workflow já dispõe de `github.token` para consultas compatíveis. `METRICS_TOKEN` é um secret opcional para autorização adicional do GraphQL. Não registre o valor em código nem em logs.

O GitHub Actions roda em pushes na `main`, sob demanda e diariamente às 06h17 UTC, 03h17 em Brasília. Para regenerar manualmente, rode na raiz do projeto:

```powershell
python profile/gen_assets.py
python profile/gen_stats.py
git diff --check
git status --short
```

Revise os SVGs e o README localmente e faça um commit dos arquivos alterados. Após o push, confira o [workflow de estatísticas](https://github.com/Had-Yel/Had-Yel/actions/workflows/stats.yml) e o [perfil público](https://github.com/Had-Yel). Se a atualização das métricas falhar, consulte o log da coleta. Um calendário incompleto interrompe a geração antes de substituir os gráficos existentes. O backup Git anterior à adoção do modelo é `Backup GitHub Profissional 9e2ea879.bundle`, armazenado ao lado do projeto.

## Contribuições no último ano

Os calendários 2D e 3D usam roxo para as contribuições do GitHub e ciano para os dias de trabalho documentados fora dele. Os dias com as duas origens aparecem em duas cores. A intensidade do roxo e a altura no 3D seguem as contagens do calendário público do GitHub. A legenda do 2D soma os dias visíveis e as horas verificáveis dos meses cujas datas documentadas estão todas na janela.

- Registre uma linha por mês confirmado. Para registrar vários anos, use um objeto com `anos`, contendo uma lista de entradas anuais com `ano` e `meses`. Em `mes`, use 1 a 12. Em `dias`, liste as datas únicas como números do mês, mesmo quando houver mais de uma tarefa na mesma data. Edite [profile/atividade-projetos.json](profile/atividade-projetos.json).
- Em `dias_com_duracao`, informe quantas datas têm uma duração verificável. Em `minutos`, some apenas as durações comprovadas. Use `null` se não houver duração verificável no mês.
- Elimine duplicatas das notas repetidas, use o relatório consolidado quando ele cobre a mesma data e desconte pausas e sobreposições dos intervalos explicitamente registrados. Uma data pode representar atividade mesmo quando os horários estão incompletos.
- Os dados publicados incluem as datas de atividade e os totais mensais de duração. Mantenha os horários, os relatórios originais e os detalhes dos projetos fora do repositório.

Para regenerar os dois calendários antes de um commit, execute `python profile/gen_stats.py`. O mesmo comando roda no GitHub Actions.

## Linguagens e tecnologias mais utilizadas

O relatório local lê os checkouts autorizados e os registros datados. As linguagens usam linhas relevantes presentes nos arquivos analisados, com autoria e data verificadas pelo Git. Linhas vazias, comentários de linha, arquivos gerados, dependências e cópias idênticas ficam fora da contagem. Commits e cópias sem autoria verificável também ficam fora. A auditoria exclui linhas que aparecem apenas no commit inicial, pois a primeira importação pode incluir código preexistente. JavaScript executado em Node.js segue como JavaScript. A porcentagem usa como denominador o total de linhas elegíveis da amostra, incluindo marcação HTML e estilos CSS quando elegíveis.

As tecnologias usam datas únicas em que registros datados associam a tecnologia a uma atividade. Um dia pode aparecer em mais de uma tecnologia. O analisador reconhece exportações n8n pela estrutura de nós e conexões, verifica duplicatas e exige evidência de participação para contar fluxos como verificados. Blocos incorporados só entram nas linguagens com alteração atribuível. O recorte e a disponibilidade variam entre as duas medidas.

Para atualizar o cartão, execute a auditoria no ambiente privado, revise os totais e atualize [profile/estatisticas-projetos.json](profile/estatisticas-projetos.json). Depois rode `python profile/gen_stats.py` e confira os SVGs. O GitHub Actions lê o agregado versionado e coleta apenas as contagens públicas do GitHub. A configuração privada, os arquivos originais e os relatórios de auditoria ficam fora do repositório.
