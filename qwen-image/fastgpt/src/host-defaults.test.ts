import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';

afterEach(() => vi.unstubAllGlobals());

const context = { secrets: { apiKey: 'fixture-key' } } as never;

function mockAcceptedTask() {
  const fetch = vi.fn().mockImplementation(async () => Response.json({ task_id: 'fixture-task', status: 'pending' }));
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

test('host applies declared generation defaults', async () => {
  const fetch = mockAcceptedTask();
  const result = await plugin.getToolHandler('generate')!.handler({ prompt: '  A blue sphere  ' } as never, context);
  expect(result).toMatchObject({ taskId: 'fixture-task', status: 'pending' });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/qwen-image/images');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'A blue sphere', model: 'qwen-image-3.0', size: '1024*1024', n: 1, watermark: false, async: true
  });
});

test('host sends explicit image editing and optional controls once', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generate')!.handler({
    prompt: ' Edit ', model: 'qwen-image-3.0-pro', size: '1536*1024', n: 2, watermark: true,
    imageUrls: [' https://example.com/1.png ', 'https://example.com/2.png'], promptExtend: false,
    promptExtendMode: 'direct', enableThinking: false, negativePrompt: ' blur ', seed: 0
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'Edit', model: 'qwen-image-3.0-pro', size: '1536*1024', n: 2, watermark: true,
    image_urls: ['https://example.com/1.png', 'https://example.com/2.png'], prompt_extend: false,
    prompt_extend_mode: 'direct', enable_thinking: false, negative_prompt: 'blur', seed: 0, async: true
  });
});

test('host preserves agent enhancement for text-to-image', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generate')!.handler({ prompt: 'Draw', promptExtendMode: 'agent' } as never, context);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'Draw', model: 'qwen-image-3.0', size: '1024*1024', n: 1, watermark: false,
    prompt_extend_mode: 'agent', async: true
  });
});

test.each([
  { prompt: ' ' },
  { prompt: 'Draw', n: 0 },
  { prompt: 'Draw', n: 7 },
  { prompt: 'Edit', imageUrls: [] },
  { prompt: 'Edit', imageUrls: Array.from({ length: 4 }, (_, i) => `https://example.com/${i}.png`) },
  { prompt: 'Edit', imageUrls: ['http://example.com/1.png'] },
  { prompt: 'Edit', imageUrls: ['https://example.com/1.png'], promptExtendMode: 'agent' },
  { prompt: 'Draw', seed: -1 },
  { prompt: 'Draw', seed: 2147483648 }
])('host rejects invalid generation input before sending: %o', async (input) => {
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  await expect(plugin.getToolHandler('generate')!.handler(input as never, context)).rejects.toThrow();
  expect(fetch).not.toHaveBeenCalled();
});

test('host trims existing task IDs and only queries them', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('retrieveTask')!.handler({ taskId: ' task-1 ' } as never, context);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/qwen-image/tasks');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({ action: 'retrieve', id: 'task-1' });
  await plugin.getToolHandler('retrieveTasks')!.handler({ taskIds: [' task-1 ', ' task-2 '] } as never, context);
  expect(JSON.parse(fetch.mock.calls[1][1].body)).toEqual({ action: 'retrieve_batch', ids: ['task-1', 'task-2'] });
  expect(fetch).toHaveBeenCalledTimes(2);
});

test.each([
  ['retrieveTask', { taskId: ' ' }],
  ['retrieveTasks', { taskIds: [] }],
  ['retrieveTasks', { taskIds: ['task-1', ' '] }],
  ['retrieveTasks', { taskIds: Array.from({ length: 21 }, (_, i) => `task-${i}`) }]
])('host rejects invalid %s input before sending', async (tool, input) => {
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  await expect(plugin.getToolHandler(tool as string)!.handler(input as never, context)).rejects.toThrow();
  expect(fetch).not.toHaveBeenCalled();
});
