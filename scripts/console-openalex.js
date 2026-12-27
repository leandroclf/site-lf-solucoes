import { ApiSandbox } from './api-sandbox.js';
new ApiSandbox(document.getElementById('oa-sandbox'), {
  baseUrl: 'https://lf-openalex-enrichment-mvp.onrender.com',
  // A API não responde ao preflight; text/plain mantém a requisição simples.
  contentType: 'text/plain',
  endpoints: [
    {
      id: 'health', method: 'GET', label: 'Health Check', path: '/health',
    },
    {
      id: 'sample', method: 'GET', label: 'Sample Payload', path: '/sample',
    },
    {
      id: 'enrich', method: 'POST', label: 'Enrich Leads', path: '/enrich',
      body: {
        leads: [
          { company: 'Acme Corp', domain: 'acme.com', industry: 'Tecnologia', employees: 150 },
          { company: 'Beta Ltd', domain: 'betaltd.com', industry: 'Saúde' }
        ]
      }
    },
    {
      id: 'value-score', method: 'POST', label: 'Value Score', path: '/v1/value-score',
      body: { accountId: 'acme-001', score: 80 }
    },
    {
      id: 'prioritize', method: 'POST', label: 'Prioritize Leads', path: '/v1/leads/prioritize',
      body: {
        leads: [
          { id: 'l1', company: 'Acme Corp', coverage: 0.4 },
          { id: 'l2', company: 'Beta Ltd', coverage: 0.85 },
          { id: 'l3', company: 'Gamma SA', coverage: 0.2 }
        ]
      }
    }
  ]
});
