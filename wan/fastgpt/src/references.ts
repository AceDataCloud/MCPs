import z from 'zod';
const httpsUrl = z.string().url().startsWith('https://').meta({ format: 'uri' });
import { ACTIONS, MEDIA_TYPES } from './model-catalog.ts';
export const referenceInputs = {
  action: z.enum(ACTIONS).default('text2video').meta({ title: 'Mode', description: 'Choose the mode for Wan 2.6. Wan 3 infers its mode from typed media.' }),
  imageUrl: httpsUrl.optional().meta({ title: 'First frame image URL' }),
  referenceVideoUrls: z.array(httpsUrl).min(1).max(3).optional().meta({ title: 'Reference video URLs' }),
  audioUrl: httpsUrl.optional().meta({ title: 'Reference audio URL' }),
  audioSetting: z.enum(['auto', 'origin']).optional().meta({ title: 'Wan 2.7 edit audio', description: 'Use origin to retain the source audio.' }),
  media: z.array(z.object({ type: z.enum(MEDIA_TYPES), url: httpsUrl, reference_voice: httpsUrl.optional() })).min(1).max(70).optional().meta({ title: 'Typed media' })
};
const schema = z.object(referenceInputs);
export type ReferenceInput = z.input<typeof schema>;
const referenceModels = ['wan2.6-r2v-flash', 'wan2.7-t2v', 'wan2.7-i2v', 'wan2.7-r2v', 'wan2.7-videoedit'];
export const usesReferenceModel = (model: string) => referenceModels.includes(model);

export function referencePayload(input: ReferenceInput & { model: string; duration?: number | undefined }) {
  const refs = schema.parse(input);
  if (usesReferenceModel(input.model)) {
    const model = input.model;
    if (refs.imageUrl || refs.referenceVideoUrls || (refs.audioUrl && model !== 'wan2.7-t2v')) {
      throw new Error('Use typed media for this model; audioUrl is only for Wan 2.7 text-to-video.');
    }
    if (refs.audioSetting && model !== 'wan2.7-videoedit') throw new Error('Edit audio requires wan2.7-videoedit.');
    const media = refs.media ?? [];
    const count = (type: string) => media.filter(item => item.type === type).length;
    const images = count('reference_image');
    const videos = count('reference_video');
    const first = count('first_frame');
    const clip = count('first_clip');
    const last = count('last_frame');
    const driving = count('driving_audio');
    const source = count('video');
    if (media.some(item => item.reference_voice && (model !== 'wan2.7-r2v' || !['reference_image', 'reference_video'].includes(item.type)))) {
      throw new Error('Reference voice requires Wan 2.7 reference images or videos.');
    }
    const total = images + videos;
    let max = 15;
    if (model === 'wan2.7-t2v') {
      if (media.length) throw new Error('Wan 2.7 text-to-video does not accept typed media.');
    } else if (model === 'wan2.7-i2v') {
      if (first + clip !== 1 || last > 1 || driving > first || media.length !== first + clip + last + driving) {
        throw new Error('Use one first_frame or first_clip, optional last_frame, and driving_audio only with first_frame.');
      }
    } else if (model === 'wan2.7-videoedit') {
      max = 10;
      if (source !== 1 || images > 4 || media.length !== source + images) throw new Error('Use one video and up to four reference images.');
    } else {
      const flash = model === 'wan2.6-r2v-flash';
      if (total < 1 || total > 5 || media.length !== total + (flash ? 0 : first) || (flash ? videos > 3 : first > 1)) {
        throw new Error('Provide one to five supported reference images or videos.');
      }
      if (flash || videos) max = 10;
    }
    const duration = input.duration;
    if (duration !== undefined && !(duration >= 2 && duration <= max) && !(duration === 0 && model === 'wan2.7-videoedit')) {
      throw new Error('Duration is outside the range for this model.');
    }
    return { ...(refs.media ? { media: refs.media } : {}), ...(refs.audioUrl ? { audio_url: refs.audioUrl } : {}), ...(refs.audioSetting ? { audio_setting: refs.audioSetting } : {}) };
  }
  if (refs.audioSetting || refs.media?.some(item => item.reference_voice || ['first_clip', 'driving_audio', 'video'].includes(item.type))) {
    throw new Error('These audio and media options require Wan 2.7.');
  }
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
