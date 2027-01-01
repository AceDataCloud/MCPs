import { createToolHandler, defineToolSet } from '@fastgpt-plugin/sdk-factory';
import z from 'zod';

import { invokeTool, taskStatuses } from './src/client.ts';

const secretSchema = z.object({
  apiKey: z.string().min(1).meta({ title: 'Ace Data Cloud application API key', isSecret: true }),
});

const taskResultSchema = z.object({
  task_id: z.string().meta({ title: 'Original task ID' }),
  task_status: z.enum(taskStatuses).meta({ title: 'Task status' }),
  audio_urls: z.array(z.string()).meta({ title: 'Delivered audio URLs' }),
  asset_id: z.string().optional().meta({ title: 'Available reference asset ID' }),
  error_code: z.literal('missing_result').optional().meta({ title: 'Result error' }),
});

const resultSchema = taskResultSchema.partial().extend({
  result: z.record(z.string(), z.unknown()).meta({ title: 'ACE Music response' }),
  task_id: z.string().meta({ title: 'Original task ID, when available' }),
  task_results: z.array(taskResultSchema).optional().meta({ title: 'Task results' }),
  missing_task_ids: z.array(z.string()).optional().meta({ title: 'Task IDs omitted by the API' }),
});

export default defineToolSet({
  manifest: {
    pluginId: 'acedataAceMusic', version: '0.2.6',
    name: { en: 'ACE Music by Ace Data Cloud', 'zh-CN': 'ACE Music 音乐' },
    description: { en: 'Create music and lyrics, import references and retrieve tasks.', 'zh-CN': '生成歌曲和歌词、导入参考音轨并查询任务。' },
    versionDescription: { en: 'Continue task history with next_cursor', 'zh-CN': '支持使用 next_cursor 继续查询任务历史' },
    author: 'Ace Data Cloud', repoUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/acemusic/fastgpt',
    tutorialUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/acemusic/fastgpt#readme', tags: ['multimodal'], permission: [],
  },
  secretSchema,
  children: [
    {
      id: 'generate',
      name: { en: 'Create song from idea', 'zh-CN': '按描述生成歌曲' },
      description: { en: 'Submit one paid song generation. Save its task ID.', 'zh-CN': '按描述生成歌曲' },
      toolDescription: 'Submit one paid song generation. Save its task ID.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          asset_id: z.string().trim().min(1).optional().meta({ title: 'Reference asset ID', isToolParam: true }),
          asset_type: z.enum(['midi', 'image', 'video']).optional().meta({ title: 'Reference asset type', isToolParam: true }),
          prompt: z.string().trim().min(1).max(20000).meta({ title: 'Music or lyrics idea', isToolParam: true }),
          model: z.enum(['acemusic-v1.1', 'acemusic-v1']).optional().meta({ title: 'Model', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'generate', input),
      }),
    },
    {
      id: 'upload_asset',
      name: { en: 'Import reference asset', 'zh-CN': '导入参考素材' },
      description: { en: 'Import reference asset', 'zh-CN': '导入参考素材' },
      toolDescription: 'Submit one separately billed reference import where enabled.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          type: z.enum(['midi','image','video']).meta({ title: 'Asset type', isToolParam: true }),
          url: z.string().url().meta({ title: 'Public HTTPS file URL', isToolParam: true }),
          name: z.string().optional().meta({ title: 'Display name', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'upload_asset', input),
      }),
    },
    {
      id: 'get_asset',
      name: { en: 'Get reference asset', 'zh-CN': '查询参考素材' },
      description: { en: 'Get reference asset', 'zh-CN': '查询参考素材' },
      toolDescription: 'Read caller-owned reference assets for free.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          id: z.string().min(1).meta({ title: 'Owned asset ID', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'get_asset', input),
      }),
    },
    {
      id: 'list_assets',
      name: { en: 'List reference assets', 'zh-CN': '列出参考素材' },
      description: { en: 'List reference assets', 'zh-CN': '列出参考素材' },
      toolDescription: 'Read caller-owned reference assets for free.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          type: z.enum(['midi','image','video']).optional().meta({ title: 'Optional asset type', isToolParam: true }),
          page: z.number().int().min(1).optional().meta({ title: 'Page', isToolParam: true }),
          page_size: z.number().int().min(1).max(100).optional().meta({ title: 'Page size', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'list_assets', input),
      }),
    },
    {
      id: 'custom',
      name: { en: 'Create song from lyrics', 'zh-CN': '按歌词生成歌曲' },
      description: { en: 'Submit one paid song generation with your own lyrics, style and title.', 'zh-CN': '按歌词生成歌曲' },
      toolDescription: 'Submit one paid song generation with your own lyrics, style and title.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          lyric: z.string().trim().min(1).max(20000).meta({ title: 'Lyrics', isToolParam: true }),
          style: z.string().trim().min(1).max(20000).meta({ title: 'Musical style', isToolParam: true }),
          style_influence: z.number().int().min(1).max(100).optional().meta({ title: 'Style influence (v1.1, 1–100)', isToolParam: true }),
          title: z.string().trim().min(1).max(20000).meta({ title: 'Title', isToolParam: true }),
          model: z.enum(['acemusic-v1.1', 'acemusic-v1']).optional().meta({ title: 'Model', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'custom', input),
      }),
    },
    {
      id: 'upload',
      name: { en: 'Import reference MP3', 'zh-CN': '导入参考 MP3' },
      description: { en: 'Import one publicly accessible HTTPS MP3 as a separately priced reference.', 'zh-CN': '导入参考 MP3' },
      toolDescription: 'Import one publicly accessible HTTPS MP3 as a separately priced reference.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          audio_url: z.string().trim().min(1).max(20000).meta({ title: 'Public HTTPS MP3 URL', isToolParam: true }),
          name: z.string().trim().min(1).max(20000).optional().meta({ title: 'Display name', isToolParam: true }),
          audio_id: z.string().trim().min(1).max(20000).optional().meta({ title: 'Owned track ID', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'upload', input),
      }),
    },
    {
      id: 'cover',
      name: { en: 'Cover a track', 'zh-CN': '翻唱音轨' },
      description: { en: 'Submit one paid cover using a caller-owned track ID and new lyrics and style.', 'zh-CN': '翻唱音轨' },
      toolDescription: 'Submit one paid cover using a caller-owned track ID and new lyrics and style.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          audio_id: z.string().trim().min(1).max(20000).meta({ title: 'Owned track ID', isToolParam: true }),
          lyric: z.string().trim().min(1).max(20000).meta({ title: 'Lyrics', isToolParam: true }),
          style: z.string().trim().min(1).max(20000).meta({ title: 'Musical style', isToolParam: true }),
          style_influence: z.number().int().min(1).max(100).optional().meta({ title: 'Style influence (v1.1, 1–100)', isToolParam: true }),
          title: z.string().trim().min(1).max(20000).optional().meta({ title: 'Title', isToolParam: true }),
          audio_influence: z.number().min(1).max(100).optional().meta({ title: 'Audio influence (1–100)', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'cover', input),
      }),
    },
    {
      id: 'mashup',
      name: { en: 'Blend tracks', 'zh-CN': '融合两至三首音轨' },
      description: { en: 'Submit one paid mashup with two or three distinct, compatible caller-owned track IDs.', 'zh-CN': '融合两至三首音轨' },
      toolDescription: 'Submit one paid mashup with two or three distinct, compatible caller-owned track IDs.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          first_audio_id: z.string().trim().min(1).max(20000).meta({ title: 'First owned track ID', isToolParam: true }),
          second_audio_id: z.string().trim().min(1).max(20000).meta({ title: 'Second owned track ID', isToolParam: true }),
          third_audio_id: z.string().trim().min(1).max(20000).optional().meta({ title: 'Third owned track ID', isToolParam: true }),
          lyric: z.string().trim().min(1).max(20000).meta({ title: 'Lyrics', isToolParam: true }),
          style: z.string().trim().min(1).max(20000).meta({ title: 'Musical style', isToolParam: true }),
          style_influence: z.number().int().min(1).max(100).optional().meta({ title: 'Style influence (v1.1, 1–100)', isToolParam: true }),
          title: z.string().trim().min(1).max(20000).optional().meta({ title: 'Title', isToolParam: true }),
          audio_influence: z.number().min(1).max(100).optional().meta({ title: 'Audio influence (1–100)', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'mashup', input),
      }),
    },
    {
      id: 'lyrics',
      name: { en: 'Generate lyrics', 'zh-CN': '生成歌词' },
      description: { en: 'Request paid lyrics independently. The reply may contain lyrics or a pending task ID.', 'zh-CN': '生成歌词' },
      toolDescription: 'Request paid lyrics independently. The reply may contain lyrics or a pending task ID.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          prompt: z.string().trim().min(1).max(20000).meta({ title: 'Music or lyrics idea', isToolParam: true }),
          style: z.string().trim().min(1).max(20000).optional().meta({ title: 'Musical style', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'lyrics', input),
      }),
    },
    {
      id: 'retrieve',
      name: { en: 'Retrieve task', 'zh-CN': '查询任务' },
      description: { en: 'Read the same task ID. Inspect its state and response for tracks or lyrics.', 'zh-CN': '查询任务' },
      toolDescription: 'Read the same task ID. Inspect its state and response for tracks or lyrics.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          task_id: z.string().trim().min(1).max(20000).meta({ title: 'Task ID', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'retrieve', input),
      }),
    },
    {
      id: 'batch',
      name: { en: 'Retrieve multiple tasks', 'zh-CN': '批量查询任务' },
      description: { en: 'Read 1 to 100 existing task IDs, one per line.', 'zh-CN': '批量查询任务' },
      toolDescription: 'Read 1 to 100 existing task IDs, one per line.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          task_ids: z.string().trim().min(1).meta({ title: 'Task IDs (one per line)', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'batch', input),
      }),
    },
    {
      id: 'history',
      name: { en: 'List task history', 'zh-CN': '查询任务历史' },
      description: { en: 'Read one page of the authenticated application’s task history.', 'zh-CN': '查询任务历史' },
      toolDescription: 'Read one page of the authenticated application’s task history.',
      handler: createToolHandler({
        secretSchema, outputSchema: resultSchema,
        inputSchema: z.object({
          type: z.enum(['audios','lyrics']).optional().meta({ title: 'Task type', isToolParam: true }),
          created_at_min: z.number().nonnegative().optional().meta({ title: 'Earliest creation time (Unix seconds)', isToolParam: true }),
          created_at_max: z.number().nonnegative().optional().meta({ title: 'Latest creation time (Unix seconds)', isToolParam: true }),
          cursor: z.string().min(1).max(256).optional().meta({ title: 'Previous result.next_cursor (omit page)', isToolParam: true }),
          page: z.number().int().min(1).max(10001).optional().meta({ title: 'Page (1–10001)', isToolParam: true }),
          page_size: z.number().int().min(1).max(100).optional().meta({ title: 'Items per page (1–100)', isToolParam: true }),
        }),
        handler: async (input, ctx) => invokeTool(ctx.secrets?.apiKey ?? '', 'history', input),
      }),
    },
  ],
});
