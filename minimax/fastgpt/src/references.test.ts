import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';

const context = { secrets: { apiKey: 'fixture-key' } } as never;
afterEach(() => vi.unstubAllGlobals());

function fixture() {
  const fetch = vi.fn().mockResolvedValue(Response.json({ task_id: 'fixture-task', status: 'pending' }));
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

test('submits first and last frames once with the selected ratio', async () => {
  const fetch = fixture();
  await plugin.getToolHandler('generate')!.handler({
    prompt: 'A moving scene', firstFrameUrl: 'https://example.com/first.png',
    lastFrameUrl: 'mm_file://last-frame', ratio: 'adaptive'
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toMatchObject({
    content: [
      { type: 'text', text: 'A moving scene' },
      { type: 'image_url', image_url: { url: 'https://example.com/first.png' }, role: 'first_frame' },
      { type: 'image_url', image_url: { url: 'mm_file://last-frame' }, role: 'last_frame' }
    ], ratio: 'adaptive', async: true
  });
});

test('accepts a last frame without a first frame', async () => {
  const fetch = fixture();
  await plugin.getToolHandler('generate')!.handler({
    prompt: 'End here', lastFrameUrl: 'https://example.com/end.png', ratio: 'adaptive'
  } as never, context);
  expect(JSON.parse(fetch.mock.calls[0][1].body).content[1].role).toBe('last_frame');
});

test('preserves image, video and audio reference roles and supported address forms', async () => {
  const fetch = fixture();
  await plugin.getToolHandler('generate')!.handler({
    prompt: 'Follow the references',
    referenceImageUrls: ['https://example.com/a.png', 'data:image/png;base64,YQ=='],
    referenceVideoUrls: ['mm_file://video-id'],
    referenceAudioUrls: ['https://example.com/a.mp3']
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body).content).toEqual([
    { type: 'text', text: 'Follow the references' },
    { type: 'image_url', image_url: { url: 'https://example.com/a.png' }, role: 'reference_image' },
    { type: 'image_url', image_url: { url: 'data:image/png;base64,YQ==' }, role: 'reference_image' },
    { type: 'video_url', video_url: { url: 'mm_file://video-id' }, role: 'reference_video' },
    { type: 'audio_url', audio_url: { url: 'https://example.com/a.mp3' }, role: 'reference_audio' }
  ]);
});

test.each([
  { prompt: 'x', firstFrameUrl: 'https://example.com/a.png', referenceImageUrls: ['https://example.com/b.png'] },
  { prompt: 'x', ratio: 'adaptive' },
  { prompt: 'x', referenceImageUrls: Array(10).fill('https://example.com/a.png') },
  { prompt: 'x', referenceVideoUrls: Array(4).fill('https://example.com/a.mp4') },
  { prompt: 'x', referenceAudioUrls: Array(4).fill('https://example.com/a.mp3') },
  { prompt: 'x', referenceImageUrls: Array(9).fill('https://example.com/a.png'), referenceVideoUrls: Array(3).fill('https://example.com/a.mp4'), referenceAudioUrls: ['https://example.com/a.mp3'] },
  { prompt: 'x', firstFrameUrl: 'http://example.com/a.png' },
  { prompt: 'x', firstFrameUrl: 'https://user:password@example.com/a.png' },
  { prompt: 'x', referenceAudioUrls: ['data:image/png;base64,YQ=='] },
  { prompt: 'x', referenceVideoUrls: ['mm_file://'] }
])('rejects invalid media inputs before sending', async (input) => {
  const fetch = fixture();
  await expect(plugin.getToolHandler('generate')!.handler(input as never, context)).rejects.toThrow();
  expect(fetch).not.toHaveBeenCalled();
});

test('rejects a request over the documented 64 MB limit before sending', async () => {
  const fetch = fixture();
  const inlineImage = 'data:image/png;base64,' + 'A'.repeat(64 * 1024 * 1024 - 60);
  await expect(plugin.getToolHandler('generate')!.handler({
    prompt: 'x', firstFrameUrl: inlineImage
  } as never, context)).rejects.toThrow('64 MB');
  expect(fetch).not.toHaveBeenCalled();
});
