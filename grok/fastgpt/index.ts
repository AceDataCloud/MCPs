import {
  createToolHandler,
  defineToolSet,
  type InputSchemaMetaType,
  type OutputSchemaMetaType,
  type SecretSchemaMetaType
} from '@fastgpt-plugin/sdk-factory';
import z from 'zod';

import { submitGeneration, retrieveTask, retrieveTasks } from './src/client.ts';
import type { TaskResult } from './src/client.ts';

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
  costCredits: z.number().nullable().meta({ title: 'Reported Credits' } satisfies OutputSchemaMetaType)
});

const httpsUrl = z.string().trim().url().startsWith('https://').meta({ format: 'uri' });
const generateInput = z.object({
  prompt: z.string().trim().max(10000).optional().meta({ title: 'Prompt', description: 'Required for text-to-video; optional with an input image.', isToolParam: true } satisfies InputSchemaMetaType),
  model: z.enum(['grok-imagine-video:reverse', 'grok-imagine-video:official', 'grok-imagine-video-1.5:official', 'grok-imagine-video']).default('grok-imagine-video:reverse').meta({ title: 'Model', description: 'The default costs 0.132 Credits per second. For grok-imagine-video-1.5:official, provide an input image. Model choice affects price.' } satisfies InputSchemaMetaType),
  imageUrl: httpsUrl.optional().meta({ title: 'Input image URL', description: 'HTTPS image for image-to-video. Required for grok-imagine-video-1.5:official.' } satisfies InputSchemaMetaType),
  referenceImageUrls: z.array(httpsUrl).min(1).optional().meta({ title: 'Reference image URLs', description: 'Optional HTTPS images to guide the video style or content.' } satisfies InputSchemaMetaType),
  aspectRatio: z.enum(['1:1', '16:9', '9:16', '4:3', '3:4', '3:2', '2:3']).optional().meta({ title: 'Aspect ratio' } satisfies InputSchemaMetaType),
  resolution: z.string().trim().min(1).max(256).default('480p').meta({ title: 'Resolution' } satisfies InputSchemaMetaType),
  duration: z.number().int().min(1).max(15).default(6).meta({ title: 'Duration' } satisfies InputSchemaMetaType),
}).superRefine((input, ctx) => {
  if (!input.prompt && !input.imageUrl) {
    ctx.addIssue({ code: 'custom', path: ['prompt'], message: 'Provide a prompt for text-to-video or an input image URL.' });
  }
  if (input.model === 'grok-imagine-video-1.5:official' && !input.imageUrl) {
    ctx.addIssue({ code: 'custom', path: ['imageUrl'], message: 'This model requires an input image URL.' });
  }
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
  items: z.array(z.object({
    taskId: z.string(),
    traceId: z.string(),
    status: z.enum(['pending', 'succeeded', 'failed']),
    success: z.boolean(),
    mediaUrls: z.array(z.string()),
    costCredits: z.number().nullable(),
  })).meta({ title: 'Tasks' } satisfies OutputSchemaMetaType)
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
    pluginId: 'acedataGrok',
    version: '0.2.7',
    name: { en: 'Ace Data Cloud Grok', 'zh-CN': 'Ace Data Cloud Grok 视频' },
    description: {
      en: 'Generate video with Grok through Ace Data Cloud and retrieve the same task.',
      'zh-CN': '通过 Ace Data Cloud Grok 视频生成并查询同一任务。'
    },
    versionDescription: { en: 'Illustrated installation, API key setup and first workflow in English and Chinese', 'zh-CN': '中英文图文指南：安装、配置应用密钥及运行第一个工作流' },
    author: 'Ace Data Cloud',
    repoUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/grok/fastgpt',
    tutorialUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/grok/fastgpt#quick-start',
    tags: ['multimodal'],
    permission: []
  },
  secretSchema,
  children: [
    {
      id: 'generate',
      name: { en: 'Generate video', 'zh-CN': '生成Grok 视频' },
      description: { en: 'Submit one Grok generation and return its task ID.', 'zh-CN': '提交一次Grok 视频生成并返回任务 ID。' },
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
      description: { en: 'Read the status and result of an existing Grok task.', 'zh-CN': '读取已有Grok 视频任务的状态和结果。' },
      toolDescription: 'Read an existing task by ID without submitting a new generation.',
      handler: retrieveHandler
    }
  ]
});
