# Casos de Uso e Modelagem do Sistema — Hermes

Este documento reúne todos os **casos de uso**, **diagramas de fluxo**, **diagramas de sequência** e a **modelagem do banco de dados MySQL** para o sistema gerenciador de tarefas **Hermes**, seguindo as diretrizes definidas em [gemini.md](./gemini.md).

---

## 1. Atores do Sistema

- **Visitante:** Usuário ainda não autenticado que pode realizar cadastro ou login.
- **Membro do Projeto:** Usuário autenticado participante de um ou mais projetos; visualiza o quadro Kanban, cria, edita e move tarefas.
- **Administrador / Criador do Projeto:** Membro com permissão de gestão sobre o projeto (editar/excluir projeto, adicionar ou remover membros e definir papéis).

---

## 2. Catálogo de Casos de Uso

### 2.1 Usuários e Autenticação
| ID | Caso de Uso | Ator Principal | Descrição Resumida |
| :--- | :--- | :--- | :--- |
| **UC01** | Cadastrar Usuário | Visitante | Cria uma nova conta com nome, e-mail único e senha armazenada com hash seguro. |
| **UC02** | Autenticar Usuário (Login) | Visitante | Valida credenciais e inicia sessão autenticada para acesso aos projetos. |
| **UC03** | Gerenciar Sessão e Perfil | Membro do Projeto | Permite visualizar dados do perfil, atualizar nome/senha e encerrar a sessão (logout). |

### 2.2 Projetos Colaborativos
| ID | Caso de Uso | Ator Principal | Descrição Resumida |
| :--- | :--- | :--- | :--- |
| **UC04** | Criar Projeto | Membro do Projeto | Cria um novo projeto com nome e descrição, tornando o criador o administrador inicial. |
| **UC05** | Listar Projetos | Membro do Projeto | Exibe todos os projetos em que o usuário é membro, com resumo visual de progresso. |
| **UC06** | Visualizar Progresso do Projeto | Membro do Projeto | Apresenta indicadores visuais (cores e barras de progresso Bootstrap) baseados na proporção de tarefas em *To Do*, *Doing* e *Done*. |
| **UC07** | Editar ou Excluir Projeto | Administrador do Projeto | Atualiza nome/descrição do projeto ou remove o projeto e suas tarefas associadas. |
| **UC08** | Gerenciar Membros do Projeto | Administrador do Projeto | Adiciona ou remove usuários no projeto (`project_members`) e define seus papéis (`admin`, `member`). |

### 2.3 Quadro Kanban e Tarefas
| ID | Caso de Uso | Ator Principal | Descrição Resumida |
| :--- | :--- | :--- | :--- |
| **UC09** | Visualizar Quadro Kanban | Membro do Projeto | Exibe as colunas **To Do**, **Doing** e **Done** com cards responsivos em Bootstrap contendo título, responsável e badges de status. |
| **UC10** | Criar Tarefa | Membro do Projeto | Adiciona uma nova tarefa ao projeto (status inicial padrão `todo`), com título, descrição e responsável opcional. |
| **UC11** | Editar Tarefa | Membro do Projeto | Atualiza título, descrição ou responsável de uma tarefa existente. |
| **UC12** | Atribuir Responsável | Membro do Projeto | Vincula ou altera o membro responsável (`assignee_id`) pela execução da tarefa. |
| **UC13** | Mover Tarefa entre Colunas | Membro do Projeto | Altera o status da tarefa entre **To Do**, **Doing** e **Done** de forma interativa (sem recarregar a página), disparando animações, mudança de cores no card e atualização do progresso do projeto. |
| **UC14** | Excluir Tarefa | Membro do Projeto | Remove uma tarefa do quadro Kanban após confirmação visual. |
| **UC15** | Filtrar Tarefas no Quadro | Membro do Projeto | Filtra cards em tempo real por responsável, status ou termo de busca no título. |

---

## 3. Diagrama UML de Casos de Uso

```mermaid
flowchart LR
    Visitante(["Visitante"])
    Membro(["Membro do Projeto"])
    Admin(["Administrador do Projeto"])

    Admin -->|herda permissões| Membro

    subgraph Sistema["Sistema Hermes - Kanban Colaborativo"]
        direction TB
        subgraph Auth["Autenticação e Perfil"]
            UC01["UC01: Cadastrar Usuário"]
            UC02["UC02: Autenticar Usuário"]
            UC03["UC03: Gerenciar Sessão e Perfil"]
        end

        subgraph Projetos["Gestão de Projetos"]
            UC04["UC04: Criar Projeto"]
            UC05["UC05: Listar Projetos"]
            UC06["UC06: Visualizar Progresso do Projeto"]
            UC07["UC07: Editar ou Excluir Projeto"]
            UC08["UC08: Gerenciar Membros do Projeto"]
        end

        subgraph Kanban["Quadro Kanban e Tarefas"]
            UC09["UC09: Visualizar Quadro Kanban"]
            UC10["UC10: Criar Tarefa"]
            UC11["UC11: Editar Tarefa"]
            UC12["UC12: Atribuir Responsável"]
            UC13["UC13: Mover Tarefa entre Colunas"]
            UC14["UC14: Excluir Tarefa"]
            UC15["UC15: Filtrar Tarefas"]
        end
    end

    Visitante --> UC01
    Visitante --> UC02

    Membro --> UC03
    Membro --> UC04
    Membro --> UC05
    Membro --> UC06
    Membro --> UC09
    Membro --> UC10
    Membro --> UC11
    Membro --> UC12
    Membro --> UC13
    Membro --> UC14
    Membro --> UC15

    Admin --> UC07
    Admin --> UC08
```

---

## 4. Diagrama de Fluxo do Sistema

```mermaid
flowchart TD
    Inicio(["Acesso ao Sistema Hermes"]) --> Autenticado{"Usuário autenticado?"}
    Autenticado -- Não --> LoginCadastro["Tela de Login / Cadastro em Bootstrap"]
    LoginCadastro --> ValidaCred["API Flask valida credenciais no MySQL"]
    ValidaCred -- Inválido --> ErroLogin["Exibe alerta Bootstrap de erro"]
    ErroLogin --> LoginCadastro
    ValidaCred -- Válido --> ListaProjetos

    Autenticado -- Sim --> ListaProjetos["Dashboard de Projetos do Usuário"]
    ListaProjetos --> AcaoProj{"Criar ou abrir projeto?"}
    AcaoProj -- Criar --> FormProj["Preenche nome e descrição"]
    FormProj --> SalvaProj["API cria projeto e vincula admin"]
    SalvaProj --> QuadroKanban

    AcaoProj -- Abrir --> QuadroKanban["Carrega Quadro Kanban: To Do, Doing, Done"]
    QuadroKanban --> AcaoKanban{"Ação no Quadro"}

    AcaoKanban -- Nova Tarefa --> ModalTarefa["Modal Bootstrap: título, descrição, responsável"]
    ModalTarefa --> PostTarefa["POST /api/projects/id/tasks"]
    PostTarefa --> AtualizaDOM["Renderiza card em To Do com animação"]

    AcaoKanban -- Mover Card --> DragDrop["Arrastar ou clicar para mudar status"]
    DragDrop --> PatchStatus["PATCH /api/tasks/id/status"]
    PatchStatus --> PersisteMySQL["Flask UseCase atualiza status no MySQL"]
    PersisteMySQL --> FeedbackVisual["Muda cor do card, anima transição e recalcula barra de progresso"]

    AcaoKanban -- Gerenciar Membros --> ModalMembros["Adicionar ou remover membros do projeto"]
    ModalMembros --> ApiMembros["POST/DELETE /api/projects/id/members"]
    ApiMembros --> QuadroKanban

    AtualizaDOM --> QuadroKanban
    FeedbackVisual --> QuadroKanban
```

---

## 5. Diagrama de Estados da Tarefa

Representa as transições permitidas entre os estados do Kanban e o feedback visual correspondente na interface Bootstrap:

```mermaid
stateDiagram-v2
    [*] --> todo : Tarefa criada
    todo --> doing : Iniciar execução (cor azul/âmbar + animação)
    doing --> done : Concluir tarefa (cor verde + animação)
    doing --> todo : Retornar para pendente
    done --> doing : Reabrir tarefa em progresso
    done --> todo : Reabrir como pendente
```

---

## 6. Diagramas de Sequência

### 6.1 Autenticação e Carregamento do Quadro Kanban

```mermaid
sequenceDiagram
    actor U as Usuário
    participant FE as Frontend (Bootstrap + JS)
    participant API as Flask Route (Controller)
    participant UC as Caso de Uso (Service)
    participant REPO as Repositório MySQL
    participant DB as Banco MySQL

    U->>FE: Informa e-mail e senha e clica em Entrar
    FE->>API: POST /api/auth/login (JSON)
    API->>UC: autenticar_usuario(email, senha)
    UC->>REPO: buscar_por_email(email)
    REPO->>DB: SELECT id, password_hash FROM users WHERE email = ?
    DB-->>REPO: Registro do usuário
    REPO-->>UC: Entidade User
    UC-->>API: Token / Sessão válida
    API-->>FE: 200 OK (dados do usuário e projetos)

    U->>FE: Seleciona um projeto
    FE->>API: GET /api/projects/{project_id}/board
    API->>UC: obter_quadro_projeto(project_id, user_id)
    UC->>REPO: verificar_membro_e_listar_tarefas(project_id)
    REPO->>DB: SELECT tasks e project_members
    DB-->>REPO: Lista de tarefas e membros
    REPO-->>UC: Entidades Task e ProjectMember
    UC-->>API: Dados estruturados (todo, doing, done)
    API-->>FE: 200 OK (JSON do quadro)
    FE-->>U: Renderiza colunas Bootstrap e barra de progresso
```

### 6.2 Movimentação Interativa de Tarefa (Mudança de Estado, Cor e Animação)

```mermaid
sequenceDiagram
    actor U as Usuário
    participant FE as Frontend (Bootstrap + JS)
    participant API as Flask Route (Controller)
    participant UC as Caso de Uso (Service)
    participant REPO as Repositório MySQL
    participant DB as Banco MySQL

    U->>FE: Move card de "To Do" para "Doing" ou "Done"
    FE->>FE: Aplica classe de transição/animação otimista no card
    FE->>API: PATCH /api/tasks/{task_id}/status {status: "doing"}
    API->>UC: mover_tarefa(task_id, novo_status, user_id)
    UC->>REPO: buscar_tarefa(task_id)
    REPO->>DB: SELECT * FROM tasks WHERE id = ?
    DB-->>REPO: Dados da tarefa
    UC->>UC: Valida permissão do membro e transição de status
    UC->>REPO: atualizar_status(task_id, novo_status)
    REPO->>DB: UPDATE tasks SET status = ?, updated_at = NOW() WHERE id = ?
    DB-->>REPO: Confirmação (1 row affected)
    REPO-->>UC: Tarefa atualizada
    UC-->>API: DTO da tarefa + métricas do projeto
    API-->>FE: 200 OK (JSON com tarefa e progresso atualizado)
    FE->>FE: Atualiza cor do card/badge e anima barra de progresso do projeto
    FE-->>U: Exibe quadro atualizado sem recarregar a página
```

---

## 7. Modelagem do Banco de Dados (MySQL)

```mermaid
erDiagram
    USERS {
        int id PK
        varchar name
        varchar email UK
        varchar password_hash
        datetime created_at
    }

    PROJECTS {
        int id PK
        varchar name
        text description
        int created_by FK
        datetime created_at
    }

    PROJECT_MEMBERS {
        int id PK
        int project_id FK
        int user_id FK
        enum role "admin, member"
        datetime joined_at
    }

    TASKS {
        int id PK
        int project_id FK
        varchar title
        text description
        enum status "todo, doing, done"
        int assignee_id FK
        int created_by FK
        datetime created_at
        datetime updated_at
    }

    USERS ||--o{ PROJECTS : "cria (created_by)"
    USERS ||--o{ PROJECT_MEMBERS : "participa"
    PROJECTS ||--o{ PROJECT_MEMBERS : "possui membros"
    PROJECTS ||--o{ TASKS : "contem"
    USERS ||--o{ TASKS : "executa (assignee_id)"
    USERS ||--o{ TASKS : "cria (created_by)"
```
