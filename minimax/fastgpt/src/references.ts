import z from 'zod';

const mediaValue = z.string().trim().min(1).max(64 * 1024 * 1024);
export const referenceInputs = {
  firstFrameUrl: mediaValue.optional().meta({ title: 'First frame image' }),
  lastFrameUrl: mediaValue.optional().meta({ title: 'Last frame image' }),
  referenceImageUrls: z.array(mediaValue).max(9).optional().meta({ title: 'Reference images' }),
  referenceVideoUrls: z.array(mediaValue).max(3).optional().meta({ title: 'Reference videos' }),
  referenceAudioUrls: z.array(mediaValue).max(3).optional().meta({ title: 'Reference audios' })
};

const schema = z.object(referenceInputs);
export type ReferenceInput = z.input<typeof schema>;

function mediaUrl(value: string, kind: 'image' | 'video' | 'audio'): string {
  if (/^mm_file:\/\/\S+$/.test(value)) return value;
  if (new RegExp(`^data:${kind}\\/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=\\r\\n]+$`).test(value)) return value;
  try {
    const url = new URL(value);
    if (url.protocol === 'https:' && url.hostname && !url.username && !url.password) return value;
  } catch { /* Report a short error without the input. */ }
  throw new Error(`Use a public HTTPS URL, mm_file reference or ${kind} data URI.`);
}

export function referenceContent(input: ReferenceInput & { prompt: string; ratio: string }): Record<string, unknown>[] {
  const refs = schema.parse(input);
  const images = refs.referenceImageUrls ?? [];
  const videos = refs.referenceVideoUrls ?? [];
  const audios = refs.referenceAudioUrls ?? [];
  const hasFrames = Boolean(refs.firstFrameUrl || refs.lastFrameUrl);
  const referenceCount = images.length + videos.length + audios.length;
  if (hasFrames && referenceCount) throw new Error('Frame images cannot be mixed with reference media.');
  if (referenceCount > 12) throw new Error('Use at most 12 reference media items in total.');
  if (!hasFrames && !referenceCount && input.ratio === 'adaptive') {
    throw new Error('Text-to-video requires a non-adaptive aspect ratio.');
  }
  const content: Record<string, unknown>[] = [{ type: 'text', text: input.prompt }];
  if (refs.firstFrameUrl) content.push({ type: 'image_url', image_url: { url: mediaUrl(refs.firstFrameUrl, 'image') }, role: 'first_frame' });
  if (refs.lastFrameUrl) content.push({ type: 'image_url', image_url: { url: mediaUrl(refs.lastFrameUrl, 'image') }, role: 'last_frame' });
  for (const url of images) content.push({ type: 'image_url', image_url: { url: mediaUrl(url, 'image') }, role: 'reference_image' });
  for (const url of videos) content.push({ type: 'video_url', video_url: { url: mediaUrl(url, 'video') }, role: 'reference_video' });
  for (const url of audios) content.push({ type: 'audio_url', audio_url: { url: mediaUrl(url, 'audio') }, role: 'reference_audio' });
  return content;
}
