import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';

afterEach(() => vi.unstubAllGlobals());

test('host invocation sends declared defaults and preserves explicit values', async () => {
  const fetch = vi.fn().mockImplementation(async () => Response.json({ task_id: 'task-1', status: 'pending' }));
  vi.stubGlobal('fetch', fetch);
  const generate = plugin.getToolHandler('generate');
  expect(generate).toBeDefined();
  const context = { secrets: { apiKey: 'fixture-key' } } as Parameters<NonNullable<typeof generate>['handler']>[1];

  // FastGPT invokes the handler without applying schema defaults.
  await generate!.handler({ text: 'Hello' } as never, context);
  expect(fetch.mock.calls[0][1].headers.model).toBe('s2-pro');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({ text: 'Hello', format: 'mp3' });
  await generate!.handler({ text: 'Hello again', model: 's1', format: 'wav' }, context);
  expect(fetch.mock.calls[1][1].headers.model).toBe('s1');
  expect(JSON.parse(fetch.mock.calls[1][1].body)).toMatchObject({ text: 'Hello again', format: 'wav' });
});

test('host invocation rejects an invalid model before making a request', async () => {
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  const generate = plugin.getToolHandler('generate');
  const context = { secrets: { apiKey: 'fixture-key' } } as Parameters<NonNullable<typeof generate>['handler']>[1];
  await expect(generate!.handler({ text: 'Hello', model: '' } as never, context)).rejects.toThrow();
  expect(fetch).not.toHaveBeenCalled();
});
