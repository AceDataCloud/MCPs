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
  prompt: z.string().trim().min(1).max(10000).meta({ title: 'Prompt', description: 'Generation prompt or editing instruction.', isToolParam: true } satisfies InputSchemaMetaType),
  model: z.string().trim().min(1).max(256).default('qwen-image-3.0').meta({ title: 'Model' } satisfies InputSchemaMetaType),
  size: z.string().trim().min(1).max(256).default('1024*1024').meta({ title: 'Size' } satisfies InputSchemaMetaType),
  n: z.number().int().min(1).max(6).default(1).meta({ title: 'N' } satisfies InputSchemaMetaType),
  watermark: z.boolean().default(false).meta({ title: 'Watermark' } satisfies InputSchemaMetaType),
  imageUrls: z.array(httpsUrl).min(1).max(3).optional().meta({ title: 'Reference image URLs', description: 'Optional 1–3 HTTPS images for editing; input images affect the price.' } satisfies InputSchemaMetaType),
  promptExtend: z.boolean().optional().meta({ title: 'Prompt enhancement' } satisfies InputSchemaMetaType),
  promptExtendMode: z.enum(['direct', 'agent']).optional().meta({ title: 'Prompt enhancement mode', description: 'Agent mode is for text-to-image only.' } satisfies InputSchemaMetaType),
  enableThinking: z.boolean().optional().meta({ title: 'Enhanced reasoning' } satisfies InputSchemaMetaType),
  negativePrompt: z.string().trim().min(1).optional().meta({ title: 'Negative prompt' } satisfies InputSchemaMetaType),
  seed: z.number().int().min(0).max(2147483647).optional().meta({ title: 'Seed' } satisfies InputSchemaMetaType),
}).superRefine((input, ctx) => {
  if (input.imageUrls?.length && input.promptExtendMode === 'agent') {
    ctx.addIssue({ code: 'custom', path: ['promptExtendMode'], message: 'Agent mode is only available for text-to-image.' });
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
    pluginId: 'acedataQwenImage',
    version: '0.2.6',
    name: { en: 'Ace Data Cloud Qwen Image', 'zh-CN': 'Ace Data Cloud Qwen Image 图像' },
    description: {
      en: 'Generate or edit images with Qwen Image through Ace Data Cloud and retrieve the same task.',
      'zh-CN': '通过 Ace Data Cloud Qwen Image 生成或编辑图像并查询同一任务。'
    },
    versionDescription: { en: 'Illustrated installation, API key setup and first workflow in English and Chinese', 'zh-CN': '中英文图文指南：安装、配置应用密钥及运行第一个工作流' },
    author: 'Ace Data Cloud',
    repoUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/qwen-image/fastgpt',
    tutorialUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/qwen-image/fastgpt#quick-start',
    tags: ['multimodal'],
    permission: []
  },
  secretSchema,
  children: [
    {
      id: 'generate',
      name: { en: 'Generate or edit image', 'zh-CN': '生成或编辑 Qwen Image 图像' },
      description: { en: 'Submit one Qwen Image generation or edit and return its task ID.', 'zh-CN': '提交一次 Qwen Image 图像生成或编辑并返回任务 ID。' },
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
      description: { en: 'Read the status and result of an existing Qwen Image task.', 'zh-CN': '读取已有Qwen Image 图像任务的状态和结果。' },
      toolDescription: 'Read an existing task by ID without submitting a new generation.',
      handler: retrieveHandler
    }
  ]
});
