import {render,screen,cleanup} from '@testing-library/react';
import {afterEach,expect,it} from 'vitest';
import {Status} from './app';
import {report} from './api';
afterEach(cleanup);
it('renders loading and errors',()=>{const view=render(<Status loading error={null}/>);expect(screen.getByRole('status').textContent).toBe('Loading…');view.rerender(<Status loading={false} error={new Error('Unavailable')}/>);expect(screen.getByRole('alert').textContent).toBe('Unavailable')});
it('rejects invalid report',()=>expect(report.safeParse({run_id:'bad'}).success).toBe(false));

it('accepts findings without a MITRE technique', () => {
  const id = '198a7541-8536-4a2f-bf81-e530ae272ac2';

  const result = report.safeParse({
    run_id: id,
    scope: {
      start: '2025-01-01T02:00:00Z',
      end: '2025-01-01T02:01:00Z',
      limit: 100,
    },
    assessment: {
      classification: 'suspicious',
      findings: [
        {
          incident_id: id,
          rule: 'network_burst',
          technique: null,
          evidence_ids: [id],
        },
      ],
    },
    evidence_ids: [id],
    trace: [
      'triage:plan',
      'tool:search',
      'critic:validate',
      'triage:plan',
    ],
    status: 'complete',
    recommendation: 'Human review only; no automated response.',
  });

  expect(result.success).toBe(true);
});