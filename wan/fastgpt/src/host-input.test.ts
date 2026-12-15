import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';

const image = 'https://example.com/first.png';
const video = 'https://example.com/reference.mp4';
const context = { secrets: { apiKey: 'fixture-key' } } as any;

afterEach(() => vi.unstubAllGlobals());

function mockTransport() {
  const fetch = vi.fn().mockResolvedValue(Response.json({ task_id: 'fixture-task', status: 'pending' }));
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

async function invoke(child: string, input: unknown) {
  // The actual host calls the handler with raw input, without parsing the schema.
  return plugin.getToolHandler(child)!.handler(input as any, context);
}

test('applies declared generation defaults to raw host input', async () => {
  const fetch = mockTransport();
  const result = await invoke('generate', { prompt: '  A slow orbit  ' });
  expect(result).toMatchObject({ taskId: 'fixture-task', status: 'pending' });
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'A slow orbit', model: 'wan3.0-video', duration: 5, resolution: '720P',
    ratio: '16:9', audio: false, action: 'text2video', async: true
  });
});

test('preserves explicit Wan 2.6 image options and first frame', async () => {
  const fetch = mockTransport();
  await invoke('generate', {
    prompt: 'Animate', model: 'wan2.6-i2v', action: 'image2video', imageUrl: image,
    duration: 10, resolution: '1080P', ratio: '9:16', audio: true
  });
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    prompt: 'Animate', model: 'wan2.6-i2v', duration: 10, resolution: '1080P',
    ratio: '9:16', audio: true, action: 'image2video', image_url: image, async: true
  });
});

test('preserves Wan 2.6 reference-video mode', async () => {
  const fetch = mockTransport();
  await invoke('generate', { prompt: 'Transfer', model: 'wan2.6-r2v', action: 'image2video', referenceVideoUrls: [video] });
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({
    model: 'wan2.6-r2v', action: 'image2video', reference_video_urls: [video], duration: 5
  });
});

test('uses Wan 3 typed media with its declared default model', async () => {
  const fetch = mockTransport();
  const media = [{ type: 'first_frame', url: image }];
  await invoke('generate', { prompt: 'Animate', media });
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({ model: 'wan3.0-video', media, duration: 5 });
});

test('keeps an explicit custom model instead of substituting it', async () => {
  const fetch = mockTransport();
  await invoke('generate', { prompt: 'A sphere', model: ' future-custom-model ', duration: 8, audio: false });
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({ model: 'future-custom-model', duration: 8, audio: false });
});

test.each([
  ['default Wan 3 with a legacy first frame', { prompt: 'Animate', action: 'image2video', imageUrl: image }, /typed media/],
  ['default Wan 3 with legacy reference video', { prompt: 'Transfer', referenceVideoUrls: [video] }, /typed media/],
  ['default Wan 3 with legacy reference audio', { prompt: 'Sound', audioUrl: 'https://example.com/audio.mp3' }, /typed media/],
  ['text model with image action', { prompt: 'Animate', model: 'wan2.6-t2v', action: 'image2video', imageUrl: image }, /text-to-video/],
  ['text model with image reference', { prompt: 'Animate', model: 'wan2.6-t2v', imageUrl: image }, /text-to-video/],
  ['image model without first frame', { prompt: 'Animate', model: 'wan2.6-i2v', action: 'image2video' }, /requires/],
  ['image model with video references', { prompt: 'Animate', model: 'wan2.6-i2v', action: 'image2video', imageUrl: image, referenceVideoUrls: [video] }, /reference videos/],
  ['legacy model with Wan 3 media', { prompt: 'Animate', model: 'wan2.6-i2v', action: 'image2video', imageUrl: image, media: [{ type: 'first_frame', url: image }] }, /Typed media/],
  ['unsupported Wan 2.6 duration', { prompt: 'Animate', model: 'wan2.6-t2v', duration: 8 }, /5, 10, or 15/],
  ['invalid audio type', { prompt: 'Animate', audio: 'false' }, /boolean/],
  ['empty prompt', { prompt: '  ' }, /Too small/],
  ['too many reference videos', { prompt: 'Animate', referenceVideoUrls: Array(4).fill(video) }, /Too big/]
])('rejects %s before any request', async (_name, input, message) => {
  const fetch = mockTransport();
  await expect(invoke('generate', input)).rejects.toThrow(message);
  expect(fetch).not.toHaveBeenCalled();
});

test.each([undefined, 0])('Wan 2.7 edit keeps source length with duration %s', async (duration) => {
  const fetch = mockTransport();
  const media = [{ type: 'video', url: video }];
  await invoke('generate', { model: 'wan2.7-videoedit', media, duration, audioSetting: 'origin' });
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    model: 'wan2.7-videoedit', media, resolution: '720P', audio_setting: 'origin', async: true,
    ...(duration === 0 ? { duration: 0 } : {})
  });
});

test('forwards Wan 2.7 reference voice without legacy action', async () => {
  const fetch = mockTransport();
  const media = [{ type: 'reference_image', url: image, reference_voice: 'https://example.com/voice.mp3' }];
  await invoke('generate', { model: 'wan2.7-r2v', prompt: 'A slow orbit', media, duration: 15 });
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    model: 'wan2.7-r2v', prompt: 'A slow orbit', media, resolution: '720P', duration: 15, async: true
  });
});

test('rejects Wan 2.7 reference video durations over ten seconds before submitting', async () => {
  const fetch = mockTransport();
  await expect(invoke('generate', {
    model: 'wan2.7-r2v', prompt: 'A slow orbit', media: [{ type: 'reference_video', url: video }], duration: 11
  })).rejects.toThrow(/Duration/);
  expect(fetch).not.toHaveBeenCalled();
});

test('trims task IDs and rejects invalid lookups without generating', async () => {
  const fetch = vi.fn().mockResolvedValue(Response.json({ id: 'task-1' }));
  vi.stubGlobal('fetch', fetch);
  await invoke('retrieveTask', { taskId: ' task-1 ' });
  expect(fetch.mock.calls[0][0]).toBe('https://api.acedata.cloud/wan/tasks');
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({ action: 'retrieve', id: 'task-1' });
  fetch.mockClear();
  await expect(invoke('retrieveTask', { taskId: '  ' })).rejects.toThrow();
  await expect(invoke('retrieveTasks', { taskIds: Array(21).fill('task-1') })).rejects.toThrow();
  expect(fetch).not.toHaveBeenCalled();
});
