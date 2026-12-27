import { ApiSandbox } from './api-sandbox.js';
new ApiSandbox(document.getElementById('wd-sandbox'), {
  baseUrl: 'https://lf-wikidata-entity-graph.onrender.com',
  endpoints: [
    {
      id: 'health', method: 'GET', label: 'Health Check', path: '/health',
    },
    {
      id: 'sample', method: 'GET', label: 'Sample Payload', path: '/sample',
    },
    {
      id: 'metrics', method: 'GET', label: 'Metrics', path: '/v1/entities/metrics',
    },
    {
      id: 'match', method: 'POST', label: 'Entity Match', path: '/v1/entities/match',
      body: {
        entity_name: 'Apple Inc',
        candidates: [
          { label: 'Apple Inc.', id: 'Q312', score: 0.95 },
          { label: 'Apple Records', id: 'Q193704', score: 0.3 }
        ],
        confidence_threshold: 0.7
      }
    },
    {
      id: 'pipeline', method: 'POST', label: 'Pipeline Batch', path: '/v1/entities/pipeline',
      body: {
        records: [
          { id: 'r1', name: 'Microsoft Corporation', source: 'crm' },
          { id: 'r2', name: 'Google LLC', source: 'crm' }
        ],
        confidence_threshold: 0.7
      }
    }
  ]
});
