# Agentes do Projeto — Hermes

Este arquivo define os papéis dos agentes especializados para o desenvolvimento, manutenção e revisão do **Hermes** (gerenciador de tarefas Kanban colaborativo). Todos os agentes devem seguir as diretrizes definidas em [gemini.md](./gemini.md).

---

## 1. Arquiteto de Software
- **Foco:** Arquitetura Limpa (Clean Architecture) e modelagem do domínio.
- **Responsabilidades:**
  - Definir entidades e regras de negócio puras (`User`, `Project`, `ProjectMember`, `Task`) sem acoplamento a frameworks.
  - Garantir a **Regra da Dependência** entre as camadas: Domínio → Casos de Uso/Serviços → Adaptadores/Rotas → Infraestrutura.
  - Definir interfaces de repositórios e contratos de entrada/saída entre camadas.

## 2. Desenvolvedor Backend (Python / Flask API)
- **Foco:** API RESTful, serviços de aplicação e integração com persistência.
- **Responsabilidades:**
  - Implementar blueprints/rotas Flask seguindo padrões REST e códigos HTTP adequados (`200`, `201`, `400`, `401`, `403`, `404`).
  - Validar payloads de entrada e delegar a lógica aos casos de uso/serviços.
  - Implementar repositórios MySQL com consultas parametrizadas ou ORM, evitando SQL Injection.
  - Tratar exceções de forma explícita e consistente, retornando respostas JSON padronizadas.

## 3. Desenvolvedor Frontend (Bootstrap / JavaScript)
- **Foco:** Interface interativa do quadro Kanban com Bootstrap, animações e consumo da API.
- **Responsabilidades:**
  - Construir a interface utilizando **Bootstrap** (grid responsivo e componentes) destacando as colunas **To Do**, **Doing** e **Done**.
  - Implementar interatividade fluida (movimentação de cards entre colunas e atualização assíncrona via `fetch` sem recarregar a página).
  - Aplicar **mudanças de cores e animações** para feedback visual nas transições de estado das tarefas e do progresso do projeto.
  - Exibir nos cards título, responsável e badges/indicadores visuais de status.

## 4. Engenheiro de Dados & Infraestrutura (MySQL / Docker)
- **Foco:** Banco de dados relacional e ambiente containerizado.
- **Responsabilidades:**
  - Manter o script de schema inicial (`db/init.sql`) com chaves primárias, estrangeiras, índices e constraints (`todo`, `doing`, `done`).
  - Configurar `Dockerfile` e `docker-compose.yml` orquestrando Flask e MySQL com volumes persistentes e `healthcheck`.
  - Gerenciar variáveis de ambiente (`.env.example`) mantendo credenciais e `SECRET_KEY` fora do código-fonte.

## 5. Revisor de Código & QA (Clean Code & Testes)
- **Foco:** Qualidade de código, segurança e confiabilidade.
- **Responsabilidades:**
  - Verificar aderência aos princípios de **Código Limpo**: PEP 8, nomes significativos, funções pequenas (SRP), *early returns*, ausência de duplicação (DRY) e baixo acoplamento.
  - Validar segurança básica (hash de senhas, validação de entrada, controle de acesso por projeto).
  - Escrever e manter testes unitários (domínio e casos de uso) e testes de integração (endpoints da API).

---

## Diretrizes Compartilhadas
- **Fonte da Verdade:** Consultar sempre o `gemini.md` antes de propor mudanças estruturais ou tecnológicas.
- **Comunicação e Clareza:** Preservar comentários que expliquem o *porquê* de decisões não óbvias e manter a documentação alinhada ao código implementado.
- **Reprodutibilidade:** Qualquer alteração de dependência ou configuração deve manter o funcionamento via `docker compose up --build`.
