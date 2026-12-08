import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';

afterEach(() => vi.unstubAllGlobals());

const context = { secrets: { apiKey: 'fixture-key' } } as never;

function mockAcceptedTask() {
  const fetch = vi.fn().mockResolvedValue(Response.json({ task_id: 'fixture-task', status: 'pending' }));
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

test('host generation applies the declared defaults once', async () => {
  const fetch = mockAcceptedTask();
  const result = await plugin.getToolHandler('generate')!.handler({ prompt: '  A slow orbit  ' } as never, context);
  expect(result).toMatchObject({ taskId: 'fixture-task', status: 'pending' });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/minimax/videos');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    content: [{ type: 'text', text: 'A slow orbit' }], model: 'MiniMax-H3', resolution: '768P',
    duration: 4, ratio: '16:9', async: true
  });
});

test('host generation preserves explicit options', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generate')!.handler({
    prompt: 'A vertical scene', model: 'MiniMax-H3', resolution: '2K', duration: 10, ratio: '9:16'
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({
    model: 'MiniMax-H3', resolution: '2K', duration: 10, ratio: '9:16'
  });
});

test.each([
  ['generate', { prompt: ' ' }],
  ['generate', { prompt: 'x'.repeat(7001) }],
  ['generate', { prompt: 'Video', duration: 3 }],
  ['generate', { prompt: 'Video', duration: 16 }],
  ['retrieveTask', { taskId: ' ' }],
  ['retrieveTasks', { taskIds: Array.from({ length: 21 }, (_, i) => `task-${i}`) }]
])('host rejects invalid %s input before sending', async (toolId, input) => {
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  await expect(plugin.getToolHandler(toolId as string)!.handler(input as never, context)).rejects.toThrow();
  expect(fetch).not.toHaveBeenCalled();
});

test('host trims an existing task ID before retrieval', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('retrieveTask')!.handler({ taskId: '  task-1  ' } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({ action: 'retrieve', id: 'task-1' });
});
