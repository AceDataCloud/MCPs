import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';

const context = { secrets: { apiKey: 'fixture-key' } } as never;
const image = 'https://example.com/image.png';
const video = 'https://example.com/video.mp4';
afterEach(() => vi.unstubAllGlobals());

function mockAcceptedTask() {
  const fetch = vi.fn().mockResolvedValue(Response.json({ task_id: 'fixture-task', status: 'pending' }));
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

test('host generation applies the declared text-to-video defaults', async () => {
  const fetch = mockAcceptedTask();
  const tool = plugin.getToolHandler('generate')!;
  expect(tool.inputSchema.parse({ prompt: 'A horse' }).model).toBeUndefined();
  const result = await tool.handler({ prompt: '  A horse  ' } as never, context);
  expect(result).toMatchObject({ taskId: 'fixture-task', status: 'pending' });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/happyhorse/videos');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'A horse', model: 'happyhorse-1.1-t2v', resolution: '720P', ratio: '16:9',
    duration: 3, watermark: false, action: 'generate', async: true
  });
});

test('host generation preserves explicit settings and model', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generate')!.handler({
    prompt: 'A horse', model: 'happyhorse-1.0-t2v', resolution: '1080P', ratio: '9:16',
    duration: 5, watermark: true
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({
    model: 'happyhorse-1.0-t2v', resolution: '1080P', ratio: '9:16', duration: 5,
    watermark: true, action: 'generate'
  });
});

test.each([
  ['image_to_video', { imageUrl: image }, { image_url: image }],
  ['reference_to_video', { imageUrls: [image] }, { image_urls: [image] }],
  ['video_edit', { videoUrl: video }, { video_url: video }]
])('host leaves %s model to the existing action-specific service default', async (action, refs, expectedRefs) => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generate')!.handler({ prompt: 'A horse', action, ...refs } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  const body = JSON.parse(fetch.mock.calls[0][1].body);
  expect(body).toMatchObject({ action, ...expectedRefs, resolution: '720P', ratio: '16:9', duration: 3, watermark: false });
  expect(body).not.toHaveProperty('model');
});

test('host preserves an explicit model for a non-default mode', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generate')!.handler({
    prompt: 'Animate', action: 'image_to_video', imageUrl: image, model: 'happyhorse-1.0-i2v'
  } as never, context);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({ action: 'image_to_video', model: 'happyhorse-1.0-i2v', image_url: image });
});

test('an empty optional model remains omitted for a non-default mode', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('generate')!.handler({ prompt: 'Animate', action: 'image_to_video', imageUrl: image, model: ' ' } as never, context);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).not.toHaveProperty('model');
});

test.each([
  ['generate', { prompt: 'A horse', duration: 2 }],
  ['generate', { prompt: 'A horse', action: 'unknown' }],
  ['generate', { prompt: 'A horse', action: 'image_to_video', imageUrl: 'http://example.com/image.png' }],
  ['generate', { prompt: 'A horse', action: 'reference_to_video', imageUrls: Array(10).fill(image) }],
  ['generate', { prompt: 'A horse', action: 'video_edit', videoUrl: video, imageUrls: Array(6).fill(image) }],
  ['retrieveTask', { taskId: ' ' }],
  ['retrieveTasks', { taskIds: Array.from({ length: 21 }, (_, i) => `task-${i}`) }]
])('host rejects invalid %s input before network access', async (toolId, input) => {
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
