import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';

afterEach(() => vi.unstubAllGlobals());

const context = { secrets: { apiKey: 'fixture-key' } } as never;

function mockAcceptedTask() {
  const fetch = vi.fn().mockImplementation(async () => Response.json({ task_id: 'fixture-task', status: 'pending' }));
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

test('host applies declared generation defaults when fields are omitted', async () => {
  const fetch = mockAcceptedTask();
  const result = await plugin.getToolHandler('generate')!.handler({ prompt: '  A slow orbit  ' } as never, context);
  expect(result).toMatchObject({ taskId: 'fixture-task', status: 'pending' });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/grok/videos');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'A slow orbit', model: 'grok-imagine-video:reverse', resolution: '480p', duration: 6, async: true
  });
});

test('host keeps explicitly selected generation options', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generate')!.handler({
    prompt: ' Move ', model: 'grok-imagine-video:official', resolution: '720p', duration: 10
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'Move', model: 'grok-imagine-video:official', resolution: '720p', duration: 10, async: true
  });
});

test('host sends image-to-video and reference inputs without inventing a prompt', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generate')!.handler({
    model: 'grok-imagine-video-1.5:official', imageUrl: ' https://example.com/input.png ',
    referenceImageUrls: ['https://example.com/reference.png'], aspectRatio: '9:16',
    resolution: '1080p', duration: 10
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    model: 'grok-imagine-video-1.5:official', image_url: 'https://example.com/input.png',
    reference_image_urls: ['https://example.com/reference.png'], aspect_ratio: '9:16',
    resolution: '1080p', duration: 10, async: true
  });
});

test.each([
  { prompt: '   ' },
  { prompt: 'Move', model: 'grok-imagine-video-1.5:official' },
  { imageUrl: 'http://example.com/input.png' },
  { prompt: 'Move', referenceImageUrls: ['not-a-url'] },
  { prompt: 'Move', aspectRatio: '5:4' },
  { prompt: 'Move', duration: 0 },
  { prompt: 'Move', duration: 16 },
  { prompt: 'Move', model: 'grok-imagine-video-1.5-fast:reverse' },
  { prompt: 'Move', duration: 1.5 },
  { prompt: 'Move', model: ' ' },
  { prompt: 'Move', resolution: ' ' }
])('host rejects invalid generation input before sending: %o', async (input) => {
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  await expect(plugin.getToolHandler('generate')!.handler(input as never, context)).rejects.toThrow();
  expect(fetch).not.toHaveBeenCalled();
});

test('host trims existing task IDs and only queries them', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('retrieveTask')!.handler({ taskId: '  task-1  ' } as never, context);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/grok/tasks');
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
