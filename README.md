# Aprenda+ (nosql-lab)

Esse e um catalogo de cursos online com o Mongodb usando PyMongo, esse sitema tem uma busca de cursos, matriculas de alunos, controle de duplicidade avaliacoes progresso e treis relatorios 
## Como executar

1. Instale a dependência:

   ```bash
   pip install -r requirements.txt
   ```

2. Defina as variáveis de ambiente no terminal(essa e bom que que a senha nunca fique no ambiente e sim no terminal):

   ```bash
   export MONGO_URI="mongodb+srv://USUARIO:SENHA@SEU-CLUSTER.mongodb.net/"
   export MONGO_DB="aprendamais"
   ```
Crie a coleção `cursos` com validação e os índices únicos:
   ```bash
   python3 -c "from mongo_cursos.validacao import criar_colecao_cursos, criar_indices; criar_colecao_cursos(); criar_indices()"
   ```

4. no quarto passo vamos popular o banco 
   ```bash
   python3 -c "from mongo_cursos.seed import popular_banco; popular_banco()"
   ```
 e por fim o maisn esperado temos a aba de menu 

   ```bash
   python3 -m mongo_cursos.main
   ```

O menu tem: buscar cursos, matricular aluno, atualizar progresso, avaliar curso
e exibir os três relatórios.

## Modelagem

O banco tem três coleções: `cursos`, `alunos` e `matriculas`.

### Módulos (embutidos no curso)
Um módulo não existe fora do seu curso e é sempre lido junto com ele. A lista é
pequena (de 3 a 6 módulos), então fica muito longe do limite de 16 MB por
documento. Embutir evita uma segunda consulta.

### Instrutor (embutido no curso)
O curso guarda o nome e o e-mail do instrutor. A página de um curso mostra os
dois juntos, e são poucos dados. A desvantagem é a repetição: se o mesmo
instrutor der vários cursos, o dado é copiado em cada um, e trocar o e-mail
exigiria atualizar vários documentos.

### Matrículas (coleção própria)
Cada matrícula é um documento com `aluno_id`, `curso_id`, `data_matricula`,
`progresso`, `concluida` e `nota`. Ficam separadas porque a lista só cresce, o
progresso é atualizado toda hora, e é preciso achar tanto os alunos de um curso
quanto os cursos de um aluno.

### Regras garantidas pelo banco
- Validação com `$jsonSchema` na coleção `cursos` (por exemplo, preço negativo é rejeitado).
- Índice único no e-mail do aluno.
- Índice único em (`aluno_id`, `curso_id`) nas matrículas, para impedir matrícula repetida.
- A vaga é descontada com `update_one` e filtro `vagas > 0`, que é atômico e
  não deixa o número de vagas ficar negativo.

## Relatórios
1. Cursos mais bem avaliados (média das notas).
2. Matrículas por categoria.
3. Taxa de conclusão por curso.

Todos usam aggregation pipeline (`$match`, `$group`, `$lookup`, `$sort`).

## Pergunta: em que situação embutir matrículas no curso seria um erro de modelagem?

Seria um erro quando um curso pode ter muitos alunos, porque a lista de
matrículas dentro do documento cresce sem limite. Um curso popular poderia
passar do limite de 16 MB por documento. Além disso, cada atualização de
progresso reescreveria um documento enorme, e achar os cursos de um aluno
exigiria varrer todos os cursos. Por isso as matrículas ficam em uma coleção
própria.