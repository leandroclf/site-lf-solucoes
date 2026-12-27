# Roadmap de evolução

Objetivo: um comprador entende o que a LF Soluções entrega, confere as afirmações e inicia uma conversa com contexto.

Especificações vigentes em `openspec/specs/`; mudanças em `openspec/changes/`. Cada merge em `main` publica no Cloudflare.

## Etapas

| Fase | Resultado | Entrada | Saída | Estado |
|---|---|---|---|---|
| 1. Base | Site publicado sem falhas e executável em Docker | Nenhuma | PR integrado e produção conferida | Concluída (PR #37, `0a97efd`) |
| 2. Oferta verificável | Textos fiéis, contratação explicada, contato com contexto | Fase 1 | Critério abaixo | Concluída (PRs #39, `a4b0499`, e #40, `49d4806`) |
| 3. Confiança | Identidade formal, faixas de valor e casos | Insumos do mantenedor | Três mudanças publicadas | Aguarda insumos |
| 4. Captação | Contatos registrados, analytics confiável e CSP restrita | Fase 3 (política de privacidade) | Contato registrado de ponta a ponta | CSP implementada, aguarda integração; o restante aguarda decisões |
| 5. Produtos | APIs que cumprem o que anunciavam; catálogo sincronizado | Decisão de investimento | Aceite de cada produto | Aguarda decisões |

As fases 3 e 5 são independentes entre si. Na fase 4, a CSP e o analytics não dependem da política de privacidade; o registro de contatos depende.

## Fase 2: oferta verificável

Critério de conclusão: todas as tarefas com evidência em `tasks.md`, `npm run check` e `browser_check.mjs` sem falhas, revisão independente aprovada no SHA final, PR integrado e produção conferida.

| Ordem | Mudança | Resultado | Como conferir |
|---|---|---|---|
| 1 | [`align-public-claims`](changes/align-public-claims/proposal.md) | O site afirma só o que existe | `scripts/test_public_claims.py` |
| 2 | [`repair-api-demos`](changes/repair-api-demos/proposal.md) | Demonstração que responde no navegador ou no terminal; nenhum link privado | `test_api_sandbox.mjs` e `browser_check.mjs` |
| 3 | [`define-engagement-model`](changes/define-engagement-model/proposal.md) | `/como-contratar/` | `scripts/test_commercial_offer.py` |
| 4 | [`guide-first-contact`](changes/guide-first-contact/proposal.md) | `/contato/` com briefing | `test_contact_brief.mjs` e `browser_check.mjs` |
| 5 | [`prepare-sales-kit`](changes/prepare-sales-kit/proposal.md) | Qualificação, proposta e demonstração, fora do repositório público | Leitura do material em `.privado/` |
| 6 | [`harden-restore-path`](changes/harden-restore-path/proposal.md) | Pendências da revisão anterior | `test_local_runtime.py` e `test_decision_tools.mjs` |
| 7 | [`trim-page-allowances`](changes/trim-page-allowances/proposal.md) | Permissões mínimas e CNPJ em todas as páginas | `test_public_claims.py` e `browser_check.mjs` |

As sete mudanças vão em um PR, com commits por área: cada merge publica em produção, e as páginas novas dependem dos textos corrigidos.

A ordem 1 vem antes porque as páginas novas levam o visitante às páginas corrigidas.

## Fases 3 a 5: o que falta para começar

| Fase | Mudança | Insumo necessário |
|---|---|---|
| 3 | [`publish-company-identity`](changes/publish-company-identity/proposal.md) | Razão social, e-mail no domínio e política de privacidade aprovada |
| 3 | [`publish-pricing`](changes/publish-pricing/proposal.md) | Faixa de valor por etapa e validade |
| 3 | [`publish-client-cases`](changes/publish-client-cases/proposal.md) | Um projeto entregue, autorização e número medido |
| 4 | [`capture-qualified-leads`](changes/capture-qualified-leads/proposal.md) | Responsável pelo atendimento, base legal, retenção e destino dos dados (LGPD) |
| 4 | [`harden-content-security-policy`](changes/harden-content-security-policy/proposal.md) | Nenhum; implementada, aguarda pedido de integração |
| 4 | [`restore-analytics`](changes/restore-analytics/proposal.md) | Novo ID do site no Plausible ou decisão de retirá-lo |
| 4 | [`publish-report-endpoint`](changes/publish-report-endpoint/proposal.md) | Provedor de IA, orçamento, retenção e limite distribuído |
| 5 | [`complete-data-products`](changes/complete-data-products/proposal.md) | Decisão de investir e custo de hospedagem ativa |
| 5 | [`automate-portfolio-sync`](changes/automate-portfolio-sync/proposal.md) | GitHub App com acesso aos dois repositórios (issue product-platform#60) |

## Ações externas pendentes

| Ação | Responsável | Motivo |
|---|---|---|
| Decidir os PRs #24 (Escape no menu) e #25 (LF Academy) | Mantenedor | Têm branch própria; `script.js` segue sem alteração para não conflitar com o #24 |
| Entrevistas de ICP e JTBD (`docs/issue-008-funil-cliente-jtbd.md`) | Mantenedor | Depende de clientes reais e orienta as fases 3 e 4 |
| Definir entregáveis além dos já publicados | Mantenedor | `/como-contratar/` só reúne o que o site já anunciava |
| Habilitar CORS nas APIs do World Bank e do OpenAlex | Mantenedor | Sem isso, a página do World Bank só traz exemplos de terminal |
| Guardar cópia de `.privado/comercial/` | Mantenedor | O material interno existe só na máquina local |
| Revisar os caminhos locais em `dashboards/data/autonomy-state.json` | Mantenedor | O repositório é público; o arquivo não vai para o site |
| Decidir sobre o Plausible: novo ID ou retirada | Mantenedor | O script atual responde 404; nenhuma visita é registrada |
| Contar conversas qualificadas por semana e definir a meta | Mantenedor | `/contato/`, `/ferramentas/` e o catálogo não carregam analytics; até a fase 4, a contagem é manual |

## Histórico: fase 1

| Ordem | Mudança | Resultado |
|---|---|---|
| 1 | [`fix-published-module-assets`](changes/fix-published-module-assets/proposal.md) | Publicar os módulos usados pelas páginas |
| 2 | [`add-response-headers`](changes/add-response-headers/proposal.md) | Declarar cabeçalhos de segurança no artefato |
| 3 | [`restore-decision-tools`](changes/restore-decision-tools/proposal.md) | Oferecer diagnóstico e calculadora em página própria |
| 4 | [`fix-public-copy-accents`](changes/fix-public-copy-accents/proposal.md) | Corrigir a acentuação do conteúdo público |
| 5 | [`add-local-container-runtime`](changes/add-local-container-runtime/proposal.md) | Executar o site em Docker local |
| 6 | [`consolidate-quality-gates`](changes/consolidate-quality-gates/proposal.md) | Unificar gates e corrigir documentação defasada |

## Fora do plano

- Migração para Astro: o spike exige ganho comprovado, e não há problema atual que a justifique.
- Busca no catálogo: nove produtos em três grupos não precisam de filtro.
