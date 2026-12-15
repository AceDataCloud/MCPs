import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';
import { submitGeneration } from './client.ts';
import { MODELS } from './model-catalog.ts';
const image = 'https://example.com/authorized.png';
const video = 'https://example.com/authorized.mp4';
const audio = 'https://example.com/authorized.mp3';
const handler = plugin.getToolHandler('generate')!;
afterEach(() => vi.unstubAllGlobals());
async function capture(values: Record<string, unknown>) {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ task_id: 'one-submission', status: 'pending' }), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  const input = handler.inputSchema.parse({ prompt: 'One blue paper sphere', ...values });
  await submitGeneration(input, 'test-key');
  expect(fetch).toHaveBeenCalledTimes(1);
  return JSON.parse(fetch.mock.calls[0]![1].body);
}
test('keeps exact custom model IDs available', () => {
  expect(handler.inputSchema.parse({ prompt: 'One blue paper sphere', model: 'future-custom-model' }).model).toBe('future-custom-model');
});

const modelInputs: Record<(typeof MODELS)[number], Record<string, unknown>> = {
  'wan2.6-t2v': { action: 'text2video' },
  'wan2.6-i2v': { action: 'image2video', imageUrl: image },
  'wan2.6-i2v-flash': { action: 'image2video', imageUrl: image },
  'wan2.6-r2v': { action: 'image2video', referenceVideoUrls: [video] },
  'wan3.0-video': { action: 'text2video' },
  'wan3.0-video-prime': { action: 'text2video' },
  happywan: {},
  'happywan-prime': {},
  'wan2.7-t2v': { audioUrl: audio },
  'wan2.7-i2v': { media: [{ type: 'first_frame', url: image }, { type: 'driving_audio', url: audio }] },
  'wan2.7-r2v': { media: [{ type: 'reference_video', url: video }] },
  'wan2.7-videoedit': { media: [{ type: 'video', url: video }] },
  'wan2.6-r2v-flash': { media: [{ type: 'reference_image', url: image }], audio: true }
};

for (const model of MODELS) test(`preserves ${model} and its required references`, async () => {
  const values = modelInputs[model];
  const body = await capture({ model, ...values });
  expect(body.model).toBe(model);
  expect(body.action).toBe(values.action);
  if ('imageUrl' in values) expect(body.image_url).toBe(image);
  if ('referenceVideoUrls' in values) expect(body.reference_video_urls).toEqual([video]);
  if ('media' in values) expect(body.media).toEqual(values.media);
  if ('audioUrl' in values) expect(body.audio_url).toBe(audio);
  if ('audio' in values) expect(body.audio).toBe(values.audio);
});
test('passes Wan 3 typed reference media without renaming', async () => {
  const media = [{ type: 'reference_image', url: image }, { type: 'reference_video', url: video }, { type: 'reference_audio', url: audio }];
  const body = await capture({ model: 'wan3.0-video', action: 'image2video', media });
  expect(body.media).toEqual(media);
  expect(body).not.toHaveProperty('audio_url');
});
test('bounds reference videos before validating a large invalid collection', () => {
  const valid = handler.inputSchema.safeParse({ prompt: 'A paper sphere', referenceVideoUrls: Array(3).fill(video) });
  expect(valid.success).toBe(true);
  expect(handler.inputSchema.safeParse({ prompt: 'A paper sphere', referenceVideoUrls: Array(4).fill(video) }).success).toBe(false);
  const oversized = handler.inputSchema.safeParse({ prompt: 'A paper sphere', referenceVideoUrls: Array(20000).fill('not-a-url') });
  expect(oversized.success).toBe(false);
  if (oversized.success) throw new Error('Expected the reference limit to reject the input');
  expect(oversized.error.issues.length).toBeLessThanOrEqual(2);
  expect(oversized.error.issues.some(issue => issue.code === 'too_big' && issue.path[0] === 'referenceVideoUrls')).toBe(true);
});
test('rejects missing image or video references before transport', async () => {
  for (const model of ['wan2.6-i2v', 'wan2.6-i2v-flash', 'wan2.6-r2v']) {
    await expect(capture({ model })).rejects.toThrow(/require/);
    expect(fetch).not.toHaveBeenCalled();
  }
});
