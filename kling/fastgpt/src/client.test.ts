import { afterEach, expect, test, vi } from 'vitest';
import { normalizeTask, retrieveTask, submitGeneration, retrieveTasks } from './client.js';

afterEach(() => vi.unstubAllGlobals());

test('submits one generation to the fixed service endpoint', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ task_id: 'task-1', status: 'pending' }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const result = await submitGeneration({"prompt": "A teal cube on a cream table, gentle camera orbit, studio lighting, no text.", "model": "kling-v3-turbo", "mode": "std", "duration": 5, "aspect_ratio": "16:9"}, 'test-key');
  expect(result).toMatchObject({ taskId: 'task-1', status: 'pending', success: false });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/kling/videos');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({"prompt": "A teal cube on a cream table, gentle camera orbit, studio lighting, no text.", "model": "kling-v3-turbo", "mode": "std", "duration": 5, "aspect_ratio": "16:9", "action": "text2video"});
});

test('retrieves the same task and its terminal media URL without generating', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({
    id: 'task-1', finished_at: 123,
    response: { success: true, data: [{ video_url: 'https://cdn.example/result.mp4' }], cost: { amount: 0.099 } }
  }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const result = await retrieveTask('task-1', 'test-key');
  expect(result).toMatchObject({ taskId: 'task-1', status: 'succeeded', success: true, costCredits: 0.099 });
  expect(result.mediaUrls).toEqual(['https://cdn.example/result.mp4']);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/kling/tasks');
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
    response: { success: true, data: [{ url: 'https://cdn.example/partial.mp4' }] }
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
    response: { data: [{ url: 'https://cdn.example/partial.mp4' }] }
  });
  expect(task.status).toBe('pending');
  expect(task.mediaUrls).toEqual([]);
});

test('completed task extracts media from a JSON-string response', () => {
  const task = normalizeTask({
    id: 'task-complete', finished_at: 123,
    response: JSON.stringify({ success: true, data: [{ url: 'https://cdn.example/final.mp4' }] })
  });
  expect(task.status).toBe('succeeded');
  expect(task.mediaUrls).toEqual(['https://cdn.example/final.mp4']);
});

test('batch retrieval sends one read-only query and keeps per-task status', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ items: [
    { id: 'task-1', finished_at: 123, response: { success: true, data: [{ url: 'https://cdn.example/final.mp4' }] } },
    { id: 'task-2', status: 'processing', finished_at: null }
  ] }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const result = await retrieveTasks(['task-1', 'task-2'], 'test-key');
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/kling/tasks');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({ action: 'retrieve_batch', ids: ['task-1', 'task-2'] });
  expect(result).toMatchObject({ status: 'pending', success: false, taskIds: ['task-1', 'task-2'] });
  expect(result.items.map((item) => item.status)).toEqual(['succeeded', 'pending']);
  expect(result.mediaUrls).toEqual([]);
});

test('documented succeed state preserves playable video ID and actual duration', () => {
  const result=normalizeTask({id:'original',finished_at:2,response:{
    task_id:'original',state:'succeed',video_id:'900798310464749610',duration:'5.041',
    video_url:'https://example.com/signed-video?key=test',image_url:'https://example.com/cover.png',
  }},{lookup:true});
  expect(result).toMatchObject({status:'succeeded',mediaUrls:['https://example.com/signed-video?key=test'],
    videoId:'900798310464749610',durationSeconds:5.041});
});

test('a cover or audio alone cannot satisfy a finished Kling video task', () => {
  const task=normalizeTask({id:'original',finished_at:2,response:{
    task_id:'original',state:'succeed',success:true,
    image_url:'https://example.com/cover.png',audio_url:'https://example.com/audio.mp3',
  }},{lookup:true});
  expect(task).toMatchObject({status:'failed',errorCode:'missing_video',mediaUrls:[]});
});

test('unfinished previews do not expose video metadata', () => {
  const task=normalizeTask({id:'original',created_at:1,response:{
    task_id:'original',state:'succeed',video_id:'not-yet',duration:'5.0',video_url:'https://example.com/preview.mp4',
  }},{lookup:true});
  expect(task).toMatchObject({status:'pending',mediaUrls:[]});
  expect(task.videoId).toBeUndefined();
  expect(task.durationSeconds).toBeUndefined();
});

test('lookup validates original task ID and trace', async () => {
  const fetch=vi.fn()
    .mockResolvedValueOnce(Response.json({}))
    .mockResolvedValueOnce(Response.json({id:'other',finished_at:2}))
    .mockResolvedValueOnce(Response.json({id:'original',trace_id:'a',response:{task_id:'original',trace_id:'b'}}));
  vi.stubGlobal('fetch',fetch);
  await expect(retrieveTask('original','fixture-key')).rejects.toThrow('not found');
  await expect(retrieveTask('original','fixture-key')).rejects.toThrow('original task');
  await expect(retrieveTask('original','fixture-key')).rejects.toThrow('original task trace');
});

test('a processing response with success false stays pending', () => {
  const result=normalizeTask({id:'original',created_at:1,response:{
    task_id:'original',state:'processing',success:false,video_url:'https://example.com/preview.mp4',
  }},{lookup:true});
  expect(result).toMatchObject({status:'pending',mediaUrls:[]});
});
