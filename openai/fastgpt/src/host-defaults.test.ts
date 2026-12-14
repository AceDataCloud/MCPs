import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';

afterEach(() => vi.unstubAllGlobals());

const context = { secrets: { apiKey: 'fixture-key' } } as never;

function mockAcceptedTask() {
  const fetch = vi.fn().mockResolvedValue(Response.json({ task_id: 'fixture-task', status: 'pending' }));
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

test('host generation applies declared defaults and legacy quality once', async () => {
  const fetch = mockAcceptedTask();
  const tool = plugin.getToolHandler('generateImage')!;
  const result = await tool.handler({ prompt: '  A blue sphere  ' } as never, context);
  expect(result).toMatchObject({ taskId: 'fixture-task', status: 'pending' });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/openai/images/generations');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'A blue sphere', model: 'gpt-image-2', size: '1024x1024', quality: 'low',
    n: 1, async: true, response_format: 'url'
  });
});

test('host generation preserves explicit model, size, quality and count', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generateImage')!.handler({
    prompt: 'Two spheres', model: 'gpt-image-2.5-flare', size: '1536x1024', quality: 'high', count: 2
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({
    model: 'gpt-image-2.5-flare', size: '1536x1024', quality: 'high', n: 2
  });
});

test('host edit applies defaults while preserving the reference image', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('editImage')!.handler({
    prompt: 'Make it blue', imageUrl: 'https://example.com/image.png'
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/openai/images/edits');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'Make it blue', image: 'https://example.com/image.png', model: 'gpt-image-2',
    size: '1024x1024', quality: 'low', n: 1, async: true, response_format: 'url'
  });
});

test('host edit leaves quality unspecified for a non-legacy model', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('editImage')!.handler({
    prompt: 'Edit', imageUrl: 'https://example.com/image.png', model: 'gpt-image-2.5-flare', count: 2
  } as never, context);
  const body = JSON.parse(fetch.mock.calls[0][1].body);
  expect(body).toMatchObject({ model: 'gpt-image-2.5-flare', size: '1024x1024', n: 2 });
  expect(body).not.toHaveProperty('quality');
});

test.each([
  ['generateImage', { prompt: ' ', count: 1 }],
  ['generateImage', { prompt: 'Image', count: 11 }],
  ['generateImage', { prompt: 'Image', model: 'unknown' }],
  ['editImage', { prompt: 'Edit', imageUrl: 'http://example.com/image.png' }],
  ['retrieveTask', { taskId: ' ' }],
  ['retrieveTasks', { taskIds: Array.from({ length: 21 }, (_, i) => `task-${i}`) }]
])('host rejects invalid %s input before sending', async (toolId, input) => {
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  await expect(plugin.getToolHandler(toolId as string)!.handler(input as never, context)).rejects.toThrow();
  expect(fetch).not.toHaveBeenCalled();
});

test('host trims an existing task ID before retrieval', async () => {
  const fetch = vi.fn().mockResolvedValue(Response.json({ id: 'task-1', finished_at: null }));
  vi.stubGlobal('fetch', fetch);
  await plugin.getToolHandler('retrieveTask')!.handler({ taskId: '  task-1  ' } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({ action: 'retrieve', id: 'task-1' });
});
