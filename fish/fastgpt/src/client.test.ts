import { afterEach, expect, test, vi } from 'vitest';
import { normalizeTask, retrieveTask, submitGeneration, retrieveTasks } from './client.js';

afterEach(() => vi.unstubAllGlobals());

test('submits one generation to the fixed service endpoint', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ task_id: 'task-1', status: 'pending' }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const result = await submitGeneration({"text": "Hello. This is the Ace Data Cloud FastGPT integration test.", "model": "s2-pro", "format": "mp3"}, 'test-key');
  expect(result).toMatchObject({ taskId: 'task-1', status: 'pending', success: false });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/fish/tts');
  expect(fetch.mock.calls[0][1].headers.model).toBe('s2-pro');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({"text": "Hello. This is the Ace Data Cloud FastGPT integration test."});
});

test('retrieves the same task and its terminal media URL without generating', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({
    id: 'task-1', finished_at: 123,
    response: { success: true, data: [{ audio_url: 'https://cdn.example/result.mp3' }], cost: { amount: 0.099 } }
  }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const result = await retrieveTask('task-1', 'test-key');
  expect(result).toMatchObject({ taskId: 'task-1', status: 'succeeded', success: true, costCredits: 0.099 });
  expect(result.mediaUrls).toEqual(['https://cdn.example/result.mp3']);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/fish/tasks');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({ action: 'retrieve', id: 'task-1' });
});

test('unfinished task is pending even when a partial response exists', () => {
  expect(normalizeTask({ id: 'task-1', finished_at: null, response: { success: true } }).status).toBe('pending');
});

test('HTTP errors and validation never expose secrets', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(JSON.stringify({ error: { message: 'private upstream secret' } }), { status: 403 })));
  await expect(retrieveTask('task-1', 'private-key')).rejects.toThrow('HTTP 403');
  await expect(retrieveTask('task-1', 'Bearer private-key')).rejects.toThrow('without the Bearer prefix');
});

test('pending envelope remains pending even with nested success and media', () => {
  const task = normalizeTask({
    task_id: 'task-pending', status: 'processing',
    response: { success: true, data: [{ url: 'https://cdn.example/partial.png' }] }
  });
  expect(task.status).toBe('pending');
  expect(task.success).toBe(false);
  expect(task.mediaUrls).toEqual([]);
});

test('explicit nested failure takes precedence over an unfinished timestamp', () => {
  const task = normalizeTask({
    task_id: 'task-failed', finished_at: null,
    response: { status: 'failed', error: { message: 'private upstream' } }
  });
  expect(task.status).toBe('failed');
  expect(task.success).toBe(false);
  expect(task.mediaUrls).toEqual([]);
});

test('outer pending status wins over nested failure details', () => {
  const task = normalizeTask({
    task_id: 'task-pending-error', status: 'processing', finished_at: null,
    response: { success: false, error: { message: 'partial failure' } }
  });
  expect(task.status).toBe('pending');
  expect(task.success).toBe(false);
});

test('nested task state remains pending despite a partial media URL', () => {
  const task = normalizeTask({
    task: { id: 'task-nested', state: 'queued' },
    response: { data: [{ url: 'https://cdn.example/partial.png' }] }
  });
  expect(task.status).toBe('pending');
  expect(task.mediaUrls).toEqual([]);
});

test('completed task extracts media from a JSON-string response', () => {
  const task = normalizeTask({
    id: 'task-complete', finished_at: 123,
    response: JSON.stringify({ success: true, data: [{ url: 'https://cdn.example/final.wav?download=1' }] })
  });
  expect(task.status).toBe('succeeded');
  expect(task.mediaUrls).toEqual(['https://cdn.example/final.wav?download=1']);
});

test.each([undefined, null])('a lookup without a finished_at value (%s) withholds preview audio', (finished_at) => {
  const result = normalizeTask({
    id: 'task-1', finished_at, response: { success: true, audio_url: 'https://cdn.example/preview.mp3' }
  }, { lookup: true, taskId: 'task-1' });
  expect(result).toMatchObject({ taskId: 'task-1', status: 'pending', success: false, mediaUrls: [] });
});

test('an explicitly processing result stays pending despite an audio URL', () => {
  const result = normalizeTask({
    id: 'task-1', finished_at: 123,
    response: { data: { status: 'processing', audio_url: 'https://cdn.example/audio.mp3' } }
  }, { lookup: true, taskId: 'task-1' });
  expect(result).toMatchObject({ status: 'pending', success: false, mediaUrls: [] });
});

test.each([{}, { image_url: 'https://cdn.example/cover.png', url: 'https://cdn.example/cover.png' }])(
  'a finished result without audio returns missing_audio',
  (data) => {
    const result = normalizeTask({
      id: 'task-1', finished_at: 123, response: { success: true, data }
    }, { lookup: true, taskId: 'task-1' });
    expect(result).toMatchObject({ status: 'failed', success: false, mediaUrls: [], errorCode: 'missing_audio' });
  }
);

test('a completed audio URL and zero reported Credits are preserved', () => {
  const result = normalizeTask({
    id: 'task-1', finished_at: 123,
    response: { audio_url: 'https://cdn.example/signed-audio', cost: { amount: 0, currency: 'credit' } }
  }, { lookup: true, taskId: 'task-1' });
  expect(result).toMatchObject({
    status: 'succeeded', success: true, mediaUrls: ['https://cdn.example/signed-audio'], costCredits: 0
  });
});

test.each([
  [{}, 'not found'],
  [{ id: 'foreign', finished_at: 123, response: { audio_url: 'https://cdn.example/full.wav' } }, 'different task'],
  [{ id: 'task-1', finished_at: 123, response: { task_id: 'foreign' } }, 'different task'],
  [{ id: 'task-1', trace_id: 'trace-1', response: { trace_id: 'trace-2' } }, 'different trace']
])('single task lookup checks the original result identity', async (body, error) => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(JSON.stringify(body), { status: 200 })));
  await expect(retrieveTask('task-1', 'test-key')).rejects.toThrow(error);
});

test('batch retrieval sends one read-only query and keeps per-task status', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ items: [
    { id: 'task-1', finished_at: 123, response: { success: true, data: [{ audio_url: 'https://cdn.example/final.mp3' }] } },
    { id: 'task-2', status: 'processing', finished_at: null }
  ] }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const result = await retrieveTasks(['task-1', 'task-2'], 'test-key');
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/fish/tasks');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({ action: 'retrieve_batch', ids: ['task-1', 'task-2'] });
  expect(result).toMatchObject({ status: 'pending', success: false, taskIds: ['task-1', 'task-2'] });
  expect(result.items.map((item) => item.status)).toEqual(['succeeded', 'pending']);
  expect(result.mediaUrls).toEqual([]);
});

test('batch preserves the completed audio when another task has no audio', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ items: [
    { id: 'task-1', finished_at: 123, response: { audio_url: 'https://cdn.example/final.mp3' } },
    { id: 'task-2', finished_at: 456, response: { success: true } }
  ] }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const result = await retrieveTasks(['task-1', 'task-2'], 'test-key');
  expect(result.status).toBe('failed');
  expect(result.items).toMatchObject([
    { taskId: 'task-1', mediaUrls: ['https://cdn.example/final.mp3'], status: 'succeeded' },
    { taskId: 'task-2', errorCode: 'missing_audio', status: 'failed' }
  ]);
});

test.each([{ ids: ['unrequested'] }, { ids: ['task-1', 'task-1'] }])('batch rejects foreign or duplicate returned task IDs', async ({ ids }) => {
  const items = ids.map((id) => ({ id, finished_at: 123, response: { audio_url: 'https://cdn.example/final.mp3' } }));
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(JSON.stringify({ items }), { status: 200 })));
  await expect(retrieveTasks(['task-1'], 'test-key')).rejects.toThrow('did not match the original tasks');
});
