# Hermes — Sistema Gerenciador de Tarefas Kanban

## Visão Geral do Projeto
O **Hermes** é um sistema web gerenciador de tarefas baseado na metodologia **Kanban**, projetado para **projetos colaborativos com múltiplos usuários**.
O objetivo principal é oferecer uma visualização clara e imediata do que está **pendente**, **em progresso** e **concluído**, organizando o fluxo em três colunas principais:
- **To Do** (A fazer)
- **Doing** (Em progresso)
- **Done** (Concluído)

---

## Stack Tecnológica
- **Backend:** Python 3.x com **Flask** (API RESTful)
- **Frontend:** **HTML5**, **CSS3** e **Bootstrap** (com JavaScript para interatividade, animações e consumo da API)
- **Banco de Dados:** **MySQL**
- **Containerização:** **Docker** e **Docker Compose**

---

## Estrutura do Projeto
```text
Hermes/
├── backend/
│   ├── app/
│   │   ├── __init__.py      # Application factory e injeção de dependências
│   │   ├── config.py        # Configurações via variáveis de ambiente
│   │   ├── domain/          # Entidades, exceções e interfaces de repositório
│   │   ├── services/        # Casos de uso (AuthService, ProjectService, TaskService)
│   │   ├── infrastructure/  # SQLAlchemy, modelos ORM e repositórios MySQL
│   │   └── routes/          # Blueprints REST, serializadores e handlers HTTP
│   ├── tests/               # Testes unitários e de integração (pytest)
│   ├── pytest.ini
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── static/
│   │   ├── css/             # Customizações de tema, cores por estado e animações sobre o Bootstrap
│   │   └── js/              # Integração com a API (fetch, movimentação de cards e transições)
│   └── templates/           # Páginas HTML (Bootstrap 5)
├── db/
│   └── init.sql             # Script inicial do schema MySQL
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── README.md
├── agentes.md
├── casosdeuso.md
└── gemini.md
```

---

## Modelo de Domínio Principal
1. **Usuários (`users`)**
   - `id`, `name`, `email`, `password_hash`, `created_at`
2. **Projetos (`projects`)**
   - `id`, `name`, `description`, `created_by`, `created_at`
3. **Membros do Projeto (`project_members`)**
   - Relacionamento N:N entre usuários e projetos (`project_id`, `user_id`, `role`, `joined_at`)
4. **Tarefas (`tasks`)**
   - `id`, `project_id`, `title`, `description`
   - `status`: enum (`todo`, `doing`, `done`)
   - `assignee_id` (usuário responsável, opcional)
   - `created_by`, `created_at`, `updated_at`

---

## Diretrizes de Desenvolvimento
- **API Flask:**
  - Seguir padrões RESTful com respostas JSON consistentes e códigos HTTP apropriados (`200`, `201`, `400`, `401`, `403`, `404`).
  - Validar payloads de entrada e usar consultas parametrizadas ou ORM (ex.: SQLAlchemy) para evitar SQL Injection.
  - Manter configurações sensíveis (credenciais do MySQL, `SECRET_KEY`) em variáveis de ambiente (`.env`).
- **Frontend (Bootstrap e Interatividade):**
  - Utilizar o sistema de grid e componentes do **Bootstrap** para garantir uma interface limpa e responsiva em diferentes tamanhos de tela, destacando claramente as colunas **To Do**, **Doing** e **Done**.
  - Tornar o quadro interativo (ex.: movimentação fluida de cards entre colunas e atualizações assíncronas via API sem recarregar a página).
  - Aplicar **mudanças de cores e animações** para sinalizar visualmente alterações de estado das tarefas e do projeto (feedback visual na transição entre *To Do*, *Doing* e *Done* e no progresso geral do projeto).
  - Exibir em cada card informações essenciais: título, responsável e badges/indicadores visuais de status.
- **Docker & MySQL:**
  - O `docker-compose.yml` deve orquestrar os serviços da aplicação Flask e do banco MySQL com volume persistente e `healthcheck` para garantir que a API aguarde o banco ficar pronto.
  - Manter o ambiente 100% reproduzível via `docker compose up --build`.
- **Qualidade de Código (Código Limpo e Arquitetura Limpa):**
  - **Arquitetura Limpa (Clean Architecture):**
    - Separar claramente as responsabilidades em camadas: **Domínio** (entidades e regras de negócio puras, independentes de framework), **Casos de Uso / Serviços** (orquestração das regras da aplicação), **Adaptadores / Rotas** (controllers Flask e serialização JSON) e **Infraestrutura** (persistência MySQL/ORM, configurações e Docker).
    - Aplicar a **Regra da Dependência**: camadas externas dependem das internas; o domínio e os casos de uso não devem depender diretamente do Flask ou do driver de banco de dados (usar interfaces/repositórios quando aplicável).
  - **Código Limpo (Clean Code):**
    - Seguir PEP 8 no código Python, com nomes significativos e autoexplicativos para variáveis, funções e classes.
    - Manter funções pequenas, coesas e com responsabilidade única (SRP), evitando aninhamento excessivo (preferir *early returns*).
    - Evitar duplicação de código (DRY) e manter baixo acoplamento entre módulos.
    - Tratar erros de forma explícita e consistente, sem silenciar exceções.
    - Preservar comentários que expliquem o *porquê* de decisões não óbvias e manter testes unitários e de integração para casos de uso e endpoints principais.
