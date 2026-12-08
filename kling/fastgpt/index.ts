import {
  createToolHandler,
  defineToolSet,
  type InputSchemaMetaType,
  type OutputSchemaMetaType,
  type SecretSchemaMetaType
} from '@fastgpt-plugin/sdk-factory';
import z from 'zod';

import { submitGeneration, retrieveTask, retrieveTasks } from './src/client.ts';

const secretSchema = z.object({
  apiKey: z.string().min(1).meta({
    title: 'Ace Data Cloud API key',
    description: 'Create an application API key at platform.acedata.cloud. Do not include Bearer.',
    isSecret: true
  } satisfies SecretSchemaMetaType)
});

const outputSchema = z.object({
  taskId: z.string().meta({ title: 'Task ID' } satisfies OutputSchemaMetaType),
  traceId: z.string().meta({ title: 'Trace ID' } satisfies OutputSchemaMetaType),
  status: z.enum(['pending', 'succeeded', 'failed']).meta({ title: 'Task status' } satisfies OutputSchemaMetaType),
  success: z.boolean().meta({ title: 'Succeeded' } satisfies OutputSchemaMetaType),
  mediaUrls: z.array(z.string()).meta({ title: 'Media URLs' } satisfies OutputSchemaMetaType),
  costCredits: z.number().nullable().meta({ title: 'Reported Credits' } satisfies OutputSchemaMetaType),
  videoId: z.string().optional().meta({ title: 'Delivered Kling video ID' } satisfies OutputSchemaMetaType),
  durationSeconds: z.number().positive().optional().meta({ title: 'Delivered video duration (seconds)' } satisfies OutputSchemaMetaType),
  errorCode: z.literal('missing_video').optional().meta({ title: 'Result error' } satisfies OutputSchemaMetaType)
});

const httpsUrl = z.string().trim().url().startsWith('https://').meta({ format: 'uri' });
const generateInput = z.object({
  prompt: z.string().trim().min(1).max(10000).meta({ title: 'Prompt', isToolParam: true } satisfies InputSchemaMetaType),
  model: z.string().trim().min(1).max(256).default('kling-v3-turbo').meta({ title: 'Model', description: 'For extend choose kling-v1, kling-v1-6 or kling-v2-5-turbo. Model choice affects price.' } satisfies InputSchemaMetaType),
  mode: z.string().trim().min(1).max(256).default('std').meta({ title: 'Mode' } satisfies InputSchemaMetaType),
  duration: z.number().int().min(3).max(15).default(5).meta({ title: 'Duration' } satisfies InputSchemaMetaType),
  aspect_ratio: z.string().trim().min(1).max(256).default('16:9').meta({ title: 'Aspect Ratio' } satisfies InputSchemaMetaType),
  action: z.enum(['text2video', 'image2video', 'extend']).default('text2video').meta({ title: 'Action' } satisfies InputSchemaMetaType),
  startImageUrl: httpsUrl.optional().meta({ title: 'Start image URL', description: 'HTTPS first frame, required for image-to-video.' } satisfies InputSchemaMetaType),
  endImageUrl: httpsUrl.optional().meta({ title: 'End image URL', description: 'Optional HTTPS end frame; model and duration restrictions apply.' } satisfies InputSchemaMetaType),
  videoId: z.string().trim().min(1).optional().meta({ title: 'Existing video ID', description: 'Required to extend an existing Kling video.' } satisfies InputSchemaMetaType),
}).superRefine((input, ctx) => {
  const issue = (path: string, message: string) => ctx.addIssue({ code: 'custom', path: [path], message });
  if (input.action === 'image2video' && !input.startImageUrl) issue('startImageUrl', 'Image-to-video requires a start image URL.');
  if (input.action !== 'image2video' && (input.startImageUrl || input.endImageUrl)) issue('action', 'Choose image-to-video when providing frame images.');
  if (input.endImageUrl && !input.startImageUrl) issue('startImageUrl', 'An end frame also requires a start frame.');
  if (input.action === 'extend' && !input.videoId) issue('videoId', 'Extend requires an existing video ID.');
  if (input.action !== 'extend' && input.videoId) issue('videoId', 'An existing video ID is only used for extend.');
  if (input.action === 'extend' && !['kling-v1', 'kling-v1-6', 'kling-v2-5-turbo'].includes(input.model)) issue('model', 'Extend supports kling-v1, kling-v1-6 or kling-v2-5-turbo.');
  if (input.model === 'kling-v3-turbo' && input.endImageUrl) issue('endImageUrl', 'kling-v3-turbo does not support an end frame.');
});

const generateHandler = createToolHandler({
  inputSchema: generateInput,
  outputSchema,
  secretSchema,
  // FastGPT can invoke handlers without first applying schema defaults or validation.
  handler: async (input, ctx) => submitGeneration(generateInput.parse(input), ctx.secrets?.apiKey ?? '')
});

const retrieveInput = z.object({
  taskId: z.string().trim().min(1).meta({
    title: 'Task ID',
    description: 'Bind to Generate → Task ID. Querying this ID does not generate again.',
    isToolParam: true
  } satisfies InputSchemaMetaType)
});

const retrieveHandler = createToolHandler({
  inputSchema: retrieveInput,
  outputSchema,
  secretSchema,
  handler: async (input, ctx) => retrieveTask(retrieveInput.parse(input).taskId, ctx.secrets?.apiKey ?? '')
});

const batchOutputSchema = z.object({
  status: z.enum(['pending', 'succeeded', 'failed']).meta({ title: 'Batch status' } satisfies OutputSchemaMetaType),
  success: z.boolean().meta({ title: 'All succeeded' } satisfies OutputSchemaMetaType),
  taskIds: z.array(z.string()).meta({ title: 'Requested task IDs' } satisfies OutputSchemaMetaType),
  mediaUrls: z.array(z.string()).meta({ title: 'Completed media URLs' } satisfies OutputSchemaMetaType),
  items: z.array(outputSchema).meta({ title: 'Tasks' } satisfies OutputSchemaMetaType)
});

const batchInput = z.object({
  taskIds: z.array(z.string().trim().min(1)).min(1).max(20).meta({
    title: 'Task IDs',
    description: 'Existing task IDs only. Batch retrieval never submits a new generation.'
  } satisfies InputSchemaMetaType)
});

const batchHandler = createToolHandler({
  inputSchema: batchInput,
  outputSchema: batchOutputSchema,
  secretSchema,
  handler: async (input, ctx) => retrieveTasks(batchInput.parse(input).taskIds, ctx.secrets?.apiKey ?? '')
});

export default defineToolSet({
  manifest: {
    pluginId: 'acedataKling',
    version: '0.2.9',
    name: { en: 'Ace Data Cloud Kling', 'zh-CN': 'Ace Data Cloud Kling 视频' },
    description: {
      en: 'Generate video with Kling through Ace Data Cloud and retrieve the same task.',
      'zh-CN': '通过 Ace Data Cloud Kling 视频生成并查询同一任务。'
    },
    versionDescription: { en: 'Illustrated installation, API key setup and first workflow in English and Chinese', 'zh-CN': '中英文图文指南：安装、配置应用密钥及运行第一个工作流' },
    author: 'Ace Data Cloud',
    repoUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/kling/fastgpt',
    tutorialUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/kling/fastgpt#quick-start',
    tags: ['multimodal'],
    permission: []
  },
  secretSchema,
  children: [
    {
      id: 'generate',
      name: { en: 'Generate video', 'zh-CN': '生成Kling 视频' },
      description: { en: 'Submit one Kling generation and return its task ID.', 'zh-CN': '提交一次Kling 视频生成并返回任务 ID。' },
      toolDescription: 'Submit once. Do not call again to check a pending task.',
      handler: generateHandler
    },
    {
      id: 'retrieveTasks',
      name: { en: 'Retrieve tasks', 'zh-CN': '批量查询任务' },
      description: { en: 'Read existing task IDs without submitting a generation.', 'zh-CN': '只读查询已有任务 ID，不重新生成。' },
      toolDescription: 'Use only existing task IDs. Each item retains its own pending, failed, or succeeded state.',
      handler: batchHandler
    },
    {
      id: 'retrieveTask',
      name: { en: 'Retrieve task', 'zh-CN': '查询任务' },
      description: { en: 'Read the status and result of an existing Kling task.', 'zh-CN': '读取已有Kling 视频任务的状态和结果。' },
      toolDescription: 'Read an existing task by ID without submitting a new generation.',
      handler: retrieveHandler
    }
  ]
});
