import { afterEach, expect, test, vi } from 'vitest';
import { editImage, generateImage, normalizeTask, retrieveTask, retrieveTasks } from './client.js';

afterEach(() => vi.unstubAllGlobals());

test('accepted generation returns a task ID without claiming success', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ task_id: 'task-1', status: 'pending' }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const result = await generateImage(
    { prompt: 'One blue sphere', model: 'gpt-image-2', size: '1024x1024', quality: 'low', count: 1 },
    'test-key'
  );
  expect(result).toEqual({ taskId: 'task-1', traceId: '', status: 'pending', success: false, mediaUrls: [] });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/openai/images/generations');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({ n: 1, async: true, response_format: 'url' });
});

test('retrieval only reads the same task and extracts the terminal URL', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({
    id: 'task-1', status: 'succeeded', result: { data: [{ url: 'https://cdn.example/result.png' }] }
  }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const result = await retrieveTask('task-1', 'test-key');
  expect(result).toEqual({
    taskId: 'task-1', traceId: '', status: 'succeeded', success: true,
    mediaUrls: ['https://cdn.example/result.png']
  });
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/openai/tasks');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({ action: 'retrieve', id: 'task-1' });
});

test('failed task and empty accepted task remain distinct', () => {
  expect(normalizeTask({ task_id: 't', status: 'failed', error: { message: 'private upstream' } }).status).toBe('failed');
  expect(normalizeTask({ task_id: 't', status: 'pending' }).success).toBe(false);
});

test('normalizes the current task API response envelope', () => {
  expect(normalizeTask({
    id: 'task-1', finished_at: 123,
    response: { task_id: 'task-1', success: true, data: [{ url: 'https://cdn.example/image.png' }] }
  })).toEqual({
    taskId: 'task-1', traceId: '', status: 'succeeded', success: true,
    mediaUrls: ['https://cdn.example/image.png']
  });
});

test('HTTP errors do not expose API payloads or secrets', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(
    JSON.stringify({ error: { message: 'private upstream and secret' } }), { status: 403 }
  )));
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
    response: JSON.stringify({ success: true, data: [{ url: 'https://cdn.example/final.png' }] })
  });
  expect(task.status).toBe('succeeded');
  expect(task.mediaUrls).toEqual(['https://cdn.example/final.png']);
});

test.each([undefined, null, 0])('a task record without a valid finished timestamp keeps previews pending', (finishedAt) => {
  const task = normalizeTask({
    id: 'task-1', finished_at: finishedAt,
    response: { task_id: 'task-1', success: true, data: [{ url: 'https://cdn.example/preview.png' }] }
  }, 'task-1');
  expect(task).toMatchObject({ taskId: 'task-1', status: 'pending', success: false, mediaUrls: [] });
});

test('a finished task without an image is failed, never a successful delivery', () => {
  const task = normalizeTask({ id: 'task-1', finished_at: 123, response: { task_id: 'task-1', success: true, data: [] } }, 'task-1');
  expect(task).toMatchObject({ taskId: 'task-1', status: 'failed', success: false, mediaUrls: [], errorCode: 'missing_image' });
});

test('a finished Base64-only task returns its image without an invented URL', async () => {
  const image = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Y9ZyuoAAAAASUVORK5CYII=';
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(Response.json({
    id: 'task-1', finished_at: 123, response: { task_id: 'task-1', success: true, data: [{ b64_json: image }] }
  })));
  expect(await retrieveTask('task-1', 'test-key')).toEqual({
    taskId: 'task-1', traceId: '', status: 'succeeded', success: true, mediaUrls: [], base64Images: [image]
  });
});

test('Base64 previews stay hidden until the original task is finished', () => {
  const task = normalizeTask({
    id: 'task-1', created_at: 100, response: { task_id: 'task-1', success: true, data: [{ b64_json: 'aW1hZ2U=' }] }
  }, 'task-1');
  expect(task).toEqual({ taskId: 'task-1', traceId: '', status: 'pending', success: false, mediaUrls: [] });
});

test('an empty Base64 field is not an image result', () => {
  const task = normalizeTask({ id: 'task-1', finished_at: 123, response: { success: true, data: [{ b64_json: '  ' }] } }, 'task-1');
  expect(task).toMatchObject({ status: 'failed', success: false, errorCode: 'missing_image' });
});

test('task lookup rejects missing, unrelated and internally inconsistent identities', async () => {
  for (const body of [
    {},
    { id: 'other', finished_at: 123, response: { task_id: 'other', success: true, data: [{ url: 'https://cdn.example/other.png' }] } },
    { id: 'task-1', finished_at: 123, response: { task_id: 'other', success: true, data: [{ url: 'https://cdn.example/other.png' }] } },
    { id: 'task-1', trace_id: 'one', finished_at: 123, response: { task_id: 'task-1', trace_id: 'other', success: true, data: [{ url: 'https://cdn.example/other.png' }] } }
  ]) {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(Response.json(body)));
    await expect(retrieveTask('task-1', 'test-key')).rejects.toThrow(/not found|original task/);
  }
});

test('image count is passed through without multiplying retries', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ task_id: 'task-2', status: 'pending' }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  await generateImage({ prompt: 'Two blue spheres', model: 'gpt-image-2', size: '1024x1024', quality: 'low', count: 2 }, 'test-key');
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body).n).toBe(2);
});

test('edit submits once to the fixed service endpoint', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ task_id: 'edit-task', status: 'pending' }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const result = await editImage({ prompt: 'Make it blue', imageUrl: 'https://cdn.example/source.png', model: 'gpt-image-2', size: '1024x1024', quality: 'low', count: 1 }, 'test-key');
  expect(result).toMatchObject({ taskId: 'edit-task', status: 'pending', success: false });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/openai/images/edits');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({ image: 'https://cdn.example/source.png', prompt: 'Make it blue', n: 1, async: true });
});

test('batch retrieval sends one read-only query and keeps per-task status', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ items: [
    { id: 'task-1', finished_at: 123, response: { success: true, data: [{ url: 'https://cdn.example/final.png' }] } },
    { id: 'task-2', status: 'processing', finished_at: null }
  ] }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const result = await retrieveTasks(['task-1', 'task-2'], 'test-key');
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/openai/tasks');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({ action: 'retrieve_batch', ids: ['task-1', 'task-2'] });
  expect(result).toMatchObject({ status: 'pending', success: false, taskIds: ['task-1', 'task-2'] });
  expect(result.items.map((item) => item.status)).toEqual(['succeeded', 'pending']);
  expect(result.mediaUrls).toEqual([]);
});
