import z from 'zod';
const httpsUrl = z.string().url().startsWith('https://').meta({ format: 'uri' });
import { ACTIONS, MEDIA_TYPES } from './model-catalog.ts';
export const referenceInputs = {
  action: z.enum(ACTIONS).default('text2video').meta({ title: 'Mode', description: 'Choose the mode for Wan 2.6. Wan 3 infers its mode from typed media.' }),
  imageUrl: httpsUrl.optional().meta({ title: 'First frame image URL' }),
  referenceVideoUrls: z.array(httpsUrl).min(1).max(3).optional().meta({ title: 'Reference video URLs' }),
  audioUrl: httpsUrl.optional().meta({ title: 'Reference audio URL' }),
  media: z.array(z.object({ type: z.enum(MEDIA_TYPES), url: httpsUrl })).min(1).max(70).optional().meta({ title: 'Wan 3 reference media' })
};
const schema = z.object(referenceInputs);
export type ReferenceInput = z.input<typeof schema>;
export function referencePayload(input: ReferenceInput & { model: string }) {
  const refs = schema.parse(input);
  if (['wan3.0-video', 'wan3.0-video-prime', 'happywan', 'happywan-prime'].includes(input.model) && (refs.imageUrl || refs.referenceVideoUrls || refs.audioUrl)) throw new Error('Wan 3 uses typed media: use first_frame, reference_video, or reference_audio instead of the Wan 2.6 reference fields.');
  if (refs.action === 'image2video' && !refs.imageUrl && !refs.referenceVideoUrls?.length && !refs.media?.length) throw new Error('Image-to-video requires an image, reference video, or supported reference media.');
  if (input.model === 'wan2.6-t2v' && (refs.action !== 'text2video' || refs.imageUrl || refs.referenceVideoUrls)) throw new Error('Wan 2.6 text-to-video requires text-to-video mode without image or video references.');
  if (input.model === 'wan2.6-r2v' && (refs.action !== 'image2video' || !refs.referenceVideoUrls?.length)) throw new Error('Wan 2.6 reference-to-video requires image-to-video mode and reference videos.');
  if (['wan2.6-i2v', 'wan2.6-i2v-flash'].includes(input.model) && (refs.action !== 'image2video' || !refs.imageUrl)) throw new Error('Wan 2.6 image models require image-to-video mode and a first frame image.');
  if (['wan2.6-i2v', 'wan2.6-i2v-flash'].includes(input.model) && refs.referenceVideoUrls) throw new Error('Wan 2.6 reference videos require the reference-to-video model.');
  if (['wan2.6-t2v', 'wan2.6-i2v', 'wan2.6-i2v-flash', 'wan2.6-r2v'].includes(input.model) && refs.media) throw new Error('Typed media is for Wan 3; use the Wan 2.6 reference fields for this model.');
  if (['wan3.0-video','wan3.0-video-prime'].includes(input.model) && (refs.media?.length ?? 0) > 10) throw new Error('Wan 3 accepts at most 10 media items.');
  if (['happywan','happywan-prime'].includes(input.model)) {
    if (refs.media?.some(i => ['file','link'].includes(i.type))) throw new Error('HappyWan requires typed frame or reference media.');
    return refs.media ? { media: refs.media } : {};
  }
  return { action: refs.action, ...(refs.imageUrl ? { image_url: refs.imageUrl } : {}), ...(refs.referenceVideoUrls ? { reference_video_urls: refs.referenceVideoUrls } : {}), ...(refs.audioUrl ? { audio_url: refs.audioUrl } : {}), ...(refs.media ? { media: refs.media } : {}) };
}
