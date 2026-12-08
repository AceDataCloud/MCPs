import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';

afterEach(() => vi.unstubAllGlobals());

const context = { secrets: { apiKey: 'fixture-key' } } as never;

function mockAcceptedTask() {
  const fetch = vi.fn().mockImplementation(async () => Response.json({ task_id: 'fixture-task', status: 'pending' }));
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

test('host applies the declared generation defaults', async () => {
  const fetch = mockAcceptedTask();
  const result = await plugin.getToolHandler('generate')!.handler({ prompt: '  A slow orbit  ' } as never, context);
  expect(result).toMatchObject({ taskId: 'fixture-task', status: 'pending' });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/kling/videos');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'A slow orbit', model: 'kling-v3-turbo', mode: 'std', duration: 5, aspect_ratio: '16:9', action: 'text2video', async: true
  });
});

test('host sends a selected image-to-video model and frames once', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generate')!.handler({
    prompt: ' Move ', action: 'image2video', model: 'kling-v3', mode: 'pro', duration: 5,
    aspect_ratio: '9:16', startImageUrl: ' https://example.com/start.png ', endImageUrl: 'https://example.com/end.png'
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'Move', model: 'kling-v3', mode: 'pro', duration: 5, aspect_ratio: '9:16', action: 'image2video',
    start_image_url: 'https://example.com/start.png', end_image_url: 'https://example.com/end.png', async: true
  });
});

test('host extends an existing video without changing the selected model', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generate')!.handler({
    prompt: 'Continue', action: 'extend', model: 'kling-v2-5-turbo', videoId: ' video-1 '
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'Continue', model: 'kling-v2-5-turbo', mode: 'std', duration: 5, aspect_ratio: '16:9',
    action: 'extend', video_id: 'video-1', async: true
  });
});

test.each([
  { prompt: ' ' },
  { prompt: 'Move', duration: 16 },
  { prompt: 'Move', action: 'image2video' },
  { prompt: 'Move', action: 'image2video', startImageUrl: 'http://example.com/start.png' },
  { prompt: 'Move', action: 'image2video', startImageUrl: 'https://example.com/start.png', endImageUrl: 'https://example.com/end.png' },
  { prompt: 'Move', action: 'text2video', startImageUrl: 'https://example.com/start.png' },
  { prompt: 'Move', action: 'extend', model: 'kling-v2-5-turbo' },
  { prompt: 'Move', action: 'extend', videoId: 'video-1' },
  { prompt: 'Move', videoId: 'video-1' }
])('host rejects invalid generation input before sending: %o', async (input) => {
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  await expect(plugin.getToolHandler('generate')!.handler(input as never, context)).rejects.toThrow();
  expect(fetch).not.toHaveBeenCalled();
});

test('host trims existing task IDs and only queries them', async () => {
  const fetch=vi.fn()
    .mockResolvedValueOnce(Response.json({id:'task-1',status:'pending'}))
    .mockResolvedValueOnce(Response.json({items:[{id:'task-1',status:'pending'}],count:1}));
  vi.stubGlobal('fetch',fetch);
  await plugin.getToolHandler('retrieveTask')!.handler({ taskId: ' task-1 ' } as never, context);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/kling/tasks');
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
