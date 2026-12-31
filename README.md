# Hermes — Sistema Gerenciador de Tarefas Kanban Colaborativo

O **Hermes** é uma aplicação web full-stack para gestão visual de projetos colaborativos baseada na metodologia **Kanban** (**To Do**, **Doing**, **Done**), desenvolvida com **Python/Flask**, **Bootstrap 5**, **MySQL** e **Docker**, aplicando **Arquitetura Limpa (Clean Architecture)**, **Código Limpo (Clean Code)** e práticas modernas de **Engenharia de IA (AI-Assisted Software Engineering)**.

---

## Engenharia de IA Aplicada ao Desenvolvimento

Este projeto foi concebido para demonstrar maturidade no uso de **Engenharia de IA** no ciclo de vida completo de software (*SDLC*), indo além da geração pontual de código:

- **Engenharia de Contexto (*Context Engineering*):** Especificação estruturada em [`gemini.md`](./gemini.md) com stack, modelo de domínio, diretrizes de API, UI/UX e regras de qualidade arquitetural como fonte única de verdade.
- **Orquestração Baseada em Papéis (*Multi-Agent Workflow*):** Definição de responsabilidades especializadas em [`agentes.md`](./agentes.md) (Arquiteto de Software, Desenvolvedor Backend, Desenvolvedor Frontend, Engenheiro de Dados/Infraestrutura e Revisor/QA).
- **Desenvolvimento Orientado a Especificação (*Spec-Driven Development*):** Mapeamento completo de atores, catálogo de 15 casos de uso (`UC01`–`UC15`), diagramas UML/Mermaid (casos de uso, fluxo do sistema, estados da tarefa, sequência e DER) em [`casosdeuso.md`](./casosdeuso.md) antes da implementação.
- **Verificação Automatizada:** Validação contínua das regras de negócio e dos fluxos da API REST por meio de testes unitários e de integração (`pytest`).

---

## Conhecimentos e Competências Demonstrados

### 1. Arquitetura Limpa & Código Limpo
- **Separação em Camadas e Regra da Dependência:**
  - **Domínio (`backend/app/domain/`):** Entidades puras (`User`, `Project`, `ProjectMember`, `Task`, `ProjectProgress`), enums de estado (`TaskStatus`, `ProjectRole`), exceções de negócio e interfaces abstratas de repositório (`UserRepository`, `ProjectRepository`, `TaskRepository`), sem dependência de Flask ou SQLAlchemy.
  - **Casos de Uso / Serviços (`backend/app/services/`):** `AuthService`, `ProjectService` e `TaskService` encapsulando validações, controle de acesso por membro/administrador e cálculo de progresso do projeto.
  - **Adaptadores / Controllers (`backend/app/routes/`):** Blueprints RESTful (`auth_bp`, `projects_bp`, `tasks_bp`, `web_bp`), serialização JSON e mapeamento centralizado de exceções de domínio para códigos HTTP (`400`, `401`, `403`, `404`, `409`).
  - **Infraestrutura (`backend/app/infrastructure/`):** Modelos ORM SQLAlchemy, implementações concretas dos repositórios e configuração desacoplada por variáveis de ambiente.
- **Boas Práticas:** PEP 8, responsabilidade única (SRP), *early returns*, injeção de dependências via *Application Factory* (`create_app`) e tratamento explícito de erros.

### 2. Backend & Segurança (Python / Flask)
- API RESTful estruturada com sessões seguras (`HttpOnly`, `SameSite=Lax`) e hash de senhas via `Werkzeug`.
- Controle de acesso baseado em papéis por projeto (`admin` e `member`), impedindo remoção do último administrador ou acesso de não-membros.
- Proteção contra SQL Injection utilizando SQLAlchemy ORM e consultas parametrizadas.

### 3. Frontend Interativo & UX (Bootstrap 5 + JavaScript)
- Interface responsiva construída com **Bootstrap 5** e **Bootstrap Icons** em [`frontend/templates/index.html`](./frontend/templates/index.html).
- Quadro Kanban interativo com **Drag and Drop** nativo (HTML5) e ações rápidas para movimentação entre **To Do**, **Doing** e **Done** sem recarregar a página (`fetch` assíncrono).
- **Feedback Visual Orientado a Estado:** Mudanças dinâmicas de cores, animações CSS de transição nos cards e atualização em tempo real da barra de progresso e do estado geral do projeto (`empty`, `pending`, `in_progress`, `completed`).
- Filtros em tempo real por título/descrição e por responsável.

### 4. Banco de Dados Relacional & Containerização (MySQL + Docker)
- Modelagem relacional normalizada em [`db/init.sql`](./db/init.sql) com chaves estrangeiras, integridade referencial (`ON DELETE CASCADE` / `SET NULL`), restrição de unicidade (`uq_project_user`) e índice composto (`idx_tasks_project_status`).
- Orquestração reproduzível em [`docker-compose.yml`](./docker-compose.yml) com volume persistente para o MySQL 8.0 e `healthcheck` para garantir que a aplicação Flask inicie apenas com o banco saudável.

---

## Estrutura do Projeto

```text
Hermes/
├── backend/
│   ├── app/
│   │   ├── domain/          # Entidades, exceções e interfaces de repositório (puro Python)
│   │   ├── services/        # Casos de uso (AuthService, ProjectService, TaskService)
│   │   ├── infrastructure/  # SQLAlchemy, modelos ORM e repositórios concretos
│   │   ├── routes/          # Blueprints Flask, serializadores e handlers HTTP
│   │   ├── __init__.py      # Application factory (create_app)
│   │   └── config.py        # Configuração por variáveis de ambiente
│   ├── tests/               # Testes unitários e de integração (pytest)
│   ├── pytest.ini
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── static/
│   │   ├── css/styles.css   # Cores por estado, transições e animações
│   │   └── js/app.js        # Consumo da API, drag-and-drop e estado reativo
│   └── templates/index.html # Interface Bootstrap 5
├── db/init.sql              # Schema inicial MySQL
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── gemini.md                # Diretrizes e contexto do projeto
├── agentes.md               # Papéis de agentes especializados
└── casosdeuso.md            # Casos de uso e diagramas UML/Mermaid
```

---

## Como Executar

### Com Docker e MySQL (Recomendado para produção/ambiente completo)
1. Copie `.env.example` para `.env` e ajuste as credenciais se necessário.
2. Suba os containers:
   ```bash
   docker compose up --build
   ```
3. Acesse `http://localhost:5000`.

### Localmente com Python
1. Crie/ative o ambiente virtual e instale as dependências:
   ```bash
   cd backend
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Inicie a aplicação (usa SQLite local caso `DATABASE_URL` não esteja definida):
   ```bash
   python run.py
   ```
3. Acesse `http://localhost:5000`.

---

## Testes Automatizados

Execute a suíte de testes unitários e de integração a partir da pasta `backend`:

```bash
pytest tests -v
```

Os testes cobrem as regras puras de domínio/cálculo de progresso e o fluxo completo da API REST (cadastro, login, criação de projeto, gestão de membros, criação de tarefas e transições **To Do → Doing → Done**).
