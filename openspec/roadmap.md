# Roadmap de evolução

Base do planejamento: `a985c0a` (`origin/main` em 2026-12-24). Especificações vigentes em `openspec/specs/`; mudanças em `openspec/changes/`.

## Ciclo atual

Critério de conclusão: todas as tarefas abaixo com evidência em `tasks.md` e o site verificado em Docker local no SHA entregue.

| Ordem | Mudança | Resultado |
|---|---|---|
| 1 | [`fix-published-module-assets`](changes/fix-published-module-assets/proposal.md) | Publicar os módulos usados pelas páginas |
| 2 | [`add-response-headers`](changes/add-response-headers/proposal.md) | Declarar cabeçalhos de segurança no artefato |
| 3 | [`restore-decision-tools`](changes/restore-decision-tools/proposal.md) | Oferecer diagnóstico e calculadora em página própria |
| 4 | [`fix-public-copy-accents`](changes/fix-public-copy-accents/proposal.md) | Corrigir a acentuação do conteúdo público |
| 5 | [`add-local-container-runtime`](changes/add-local-container-runtime/proposal.md) | Executar o site em Docker local |
| 6 | [`consolidate-quality-gates`](changes/consolidate-quality-gates/proposal.md) | Unificar gates e corrigir documentação defasada |

## Especificado e bloqueado

| Mudança | Condição para iniciar |
|---|---|
| [`harden-content-security-policy`](changes/harden-content-security-policy/proposal.md) | Confirmar quais serviços externos seguem em uso e validar o Plausible em produção. É mudança em fronteira de confiança e pede revisão própria. |
| [`automate-portfolio-sync`](changes/automate-portfolio-sync/proposal.md) | Criar e autorizar um GitHub App com acesso aos dois repositórios (issue product-platform#60). |
| [`publish-report-endpoint`](changes/publish-report-endpoint/proposal.md) | Escolher provedor de IA, orçamento e política de retenção, e definir onde o limite distribuído será mantido. |
| [`capture-qualified-leads`](changes/capture-qualified-leads/proposal.md) | Definir responsável pelo atendimento, base legal, prazo de retenção e destino dos dados (LGPD). |

## Ações externas pendentes

| Ação | Responsável | Motivo |
|---|---|---|
| Integrar a branch deste ciclo e publicar no Cloudflare | Mantenedor | Merge e publicação exigem pedido explícito |
| Decidir os PRs #24 (Escape no menu) e #25 (LF Academy) | Mantenedor | Já têm branch própria; este ciclo não altera `script.js` para não conflitar com o #24 |
| Confirmar que as APIs em `onrender.com` respondem aos consoles | Mantenedor | Serviços externos, fora do runtime local |
| Entrevistas de ICP e JTBD (`docs/issue-008-funil-cliente-jtbd.md`) | Mantenedor | Depende de clientes reais |

## Fora do plano

- Migração para Astro: o spike exige ganho comprovado, e não há problema atual que a justifique.
- Busca no catálogo: nove produtos em três grupos não precisam de filtro.
