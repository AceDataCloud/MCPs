import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';

afterEach(() => vi.unstubAllGlobals());

const context = { secrets: { apiKey: 'fixture-key' } } as never;

function mockAcceptedTask(taskId = 'fixture-task') {
  const fetch = vi.fn().mockResolvedValue(Response.json({ task_id: taskId, status: 'pending' }));
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

test('host generation applies the declared defaults once', async () => {
  const fetch = mockAcceptedTask();
  const result = await plugin.getToolHandler('generate')!.handler({ prompt: '  A blue sphere  ' } as never, context);
  expect(result).toMatchObject({ taskId: 'fixture-task', status: 'pending' });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/nano-banana/images');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'A blue sphere', model: 'nano-banana-2-lite', resolution: '1K', aspect_ratio: '1:1',
    count: 1, action: 'generate', async: true
  });
});

test('host edit omits a missing ratio and retains the reference image', async () => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('editImage')!.handler({
    prompt: 'Make it blue', imageUrl: 'https://example.com/image.png'
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'Make it blue', model: 'nano-banana-2-lite', resolution: '1K',
    count: 1, image_urls: ['https://example.com/image.png'], action: 'edit', async: true
  });
});

test.each(['generate', 'editImage'])('host preserves explicit options for %s', async (toolId) => {
  const fetch = mockAcceptedTask();
  const input = {
    prompt: 'A landscape', model: 'nano-banana-pro', resolution: '2K', aspect_ratio: '16:9', count: 2,
    ...(toolId === 'editImage' ? { imageUrl: 'https://example.com/image.png' } : {})
  };
  await plugin.getToolHandler(toolId)!.handler(input as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({
    model: 'nano-banana-pro', resolution: '2K', aspect_ratio: '16:9', count: 2,
    action: toolId === 'editImage' ? 'edit' : 'generate'
  });
});

test.each([
  ['generate', { prompt: ' ' }],
  ['generate', { prompt: 'Image', count: 5 }],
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
  const fetch = mockAcceptedTask('task-1');
  await plugin.getToolHandler('retrieveTask')!.handler({ taskId: '  task-1  ' } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({ action: 'retrieve', id: 'task-1' });
});

test.each([
  ['edits with a blank ratio omit it', ' ', undefined],
  ['explicit auto reaches the API', 'auto', 'auto'],
  ['an existing explicit ratio stays unchanged', '1:1', '1:1'],
])('%s', async (_label, aspect_ratio, expected) => {
  const fetch = mockAcceptedTask();
  await plugin.getToolHandler('editImage')!.handler({
    prompt: 'Edit', imageUrl: 'https://example.com/image.png', aspect_ratio
  } as never, context);
  const body = JSON.parse(fetch.mock.calls[0][1].body);
  expect(body.aspect_ratio).toBe(expected);
  expect('aspect_ratio' in body).toBe(expected !== undefined);
});

test.each(['generate', 'editImage'])('host forwards Nano Banana 3 resolutions and long ratios for %s', async (toolId) => {
  for (const resolution of ['1K', '2K', '4K', '8K']) {
    for (const aspect_ratio of ['21:9', '5:4', '4:5', '1:4', '4:1', '1:8', '8:1', 'auto']) {
      const fetch = mockAcceptedTask();
      await plugin.getToolHandler(toolId)!.handler({
        prompt: 'A ceramic vase', model: 'nano-banana-3', resolution, aspect_ratio, count: 2,
        ...(toolId === 'editImage' ? { imageUrl: 'https://example.com/image.png' } : {})
      } as never, context);
      expect(fetch).toHaveBeenCalledTimes(1);
      expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/nano-banana/images');
      expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
        prompt: 'A ceramic vase', model: 'nano-banana-3', resolution, aspect_ratio, count: 2,
        action: toolId === 'editImage' ? 'edit' : 'generate', async: true,
        ...(toolId === 'editImage' ? { image_urls: ['https://example.com/image.png'] } : {})
      });
    }
  }
});

test.each(['generate', 'editImage'])('host forwards Nano Banana 3 background and layer options for %s', async (toolId) => {
  for (const options of [
    { background: 'transparent' },
    { background: 'auto', layers: false },
    { background: 'opaque', layers: true },
    { layers: true }
  ]) {
    const fetch = mockAcceptedTask();
    await plugin.getToolHandler(toolId)!.handler({
      prompt: 'A ceramic vase', model: 'nano-banana-3', resolution: '8K', ...options,
      ...(toolId === 'editImage' ? { imageUrl: 'https://example.com/image.png' } : {})
    } as never, context);
    expect(fetch).toHaveBeenCalledTimes(1);
    expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({
      model: 'nano-banana-3', resolution: '8K', count: 1, async: true, ...options
    });
  }
});

test.each(['generate', 'editImage'])('host rejects incompatible image options for %s before HTTP', async (toolId) => {
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  for (const options of [
    { model: 'nano-banana-2.1', resolution: '8K' },
    { model: 'nano-banana-pro', background: 'transparent' },
    { model: 'nano-banana-2', layers: true },
    { layers: true, count: 2 },
    { layers: true, background: 'transparent' },
    { background: 'invalid' }
  ]) {
    await expect(plugin.getToolHandler(toolId)!.handler({
      prompt: 'A ceramic vase', model: 'nano-banana-3', ...options,
      ...(toolId === 'editImage' ? { imageUrl: 'https://example.com/image.png' } : {})
    } as never, context)).rejects.toThrow();
  }
  expect(fetch).not.toHaveBeenCalled();
});

const oneKOnly = ['nano-banana', 'nano-banana:official', 'nano-banana-2-lite', 'nano-banana-2-lite:official'];
test.each(oneKOnly)('%s rejects upscaling parameters before HTTP', async (model) => {
  const fetch = mockAcceptedTask();
  await expect(plugin.getToolHandler('generate')!.handler({ prompt: 'Generate', model, resolution: '2K' } as never, context))
    .rejects.toThrow('only supports 1K');
  await expect(plugin.getToolHandler('editImage')!.handler({
    prompt: 'Edit', imageUrl: 'https://example.com/image.png', model, resolution: '4K'
  } as never, context)).rejects.toThrow('only supports 1K');
  expect(fetch).not.toHaveBeenCalled();
  await plugin.getToolHandler('generate')!.handler({ prompt: 'Generate', model, resolution: '1K' } as never, context);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({model, resolution: '1K'});
});
