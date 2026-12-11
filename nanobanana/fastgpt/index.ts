import {
  createToolHandler,
  defineToolSet,
  type InputSchemaMetaType,
  type OutputSchemaMetaType,
  type SecretSchemaMetaType
} from '@fastgpt-plugin/sdk-factory';
import z from 'zod';

import { submitEdit, submitGeneration, retrieveTask, retrieveTasks } from './src/client.ts';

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
  errorCode: z.literal('missing_image').optional().meta({ title: 'Result error' } satisfies OutputSchemaMetaType)
});

const generateInput = z.object({
  prompt: z.string().trim().min(1).max(10000).meta({ title: 'Prompt', isToolParam: true } satisfies InputSchemaMetaType),
  model: z.string().trim().min(1).max(256).default('nano-banana-2-lite').meta({ title: 'Model' } satisfies InputSchemaMetaType),
  resolution: z.string().trim().min(1).max(256).default('1K').meta({ title: 'Resolution' } satisfies InputSchemaMetaType),
  aspect_ratio: z.string().trim().min(1).max(256).default('1:1').meta({ title: 'Aspect Ratio' } satisfies InputSchemaMetaType),
  count: z.number().int().min(1).max(4).default(1).meta({ title: 'Count' } satisfies InputSchemaMetaType),
  background: z.enum(['auto', 'opaque', 'transparent']).optional().meta({
    title: 'Background', description: 'Nano Banana 3 only. transparent returns a PNG with Alpha; do not combine with layers.'
  } satisfies InputSchemaMetaType),
  layers: z.boolean().optional().meta({
    title: 'Layers', description: 'Nano Banana 3 only. Use count=1 and background omitted, auto, or opaque. Returns an opaque base followed by aligned transparent foregrounds; a layer set is billed once.'
  } satisfies InputSchemaMetaType),
});

const generateHandler = createToolHandler({
  inputSchema: generateInput,
  outputSchema,
  secretSchema,
  // FastGPT can invoke handlers without first applying schema defaults or validation.
  handler: async (input, ctx) => submitGeneration(generateInput.parse(input), ctx.secrets?.apiKey ?? '')
});

const editInput = z.object({
  prompt: z.string().trim().min(1).max(10000).meta({ title: 'Edit prompt', isToolParam: true } satisfies InputSchemaMetaType),
  imageUrl: z.string().url().startsWith('https://').meta({ format: 'uri' }).meta({ title: 'Reference image URL' } satisfies InputSchemaMetaType),
  model: z.string().trim().min(1).max(256).default('nano-banana-2-lite').meta({ title: 'Model' } satisfies InputSchemaMetaType),
  resolution: z.string().trim().min(1).max(256).default('1K').meta({ title: 'Resolution' } satisfies InputSchemaMetaType),
  aspect_ratio: z.string().trim().max(256).optional().meta({
    title: 'Aspect Ratio', description: 'Leave blank to follow the reference image. Use auto for a prompt-based ratio.'
  } satisfies InputSchemaMetaType),
  count: z.number().int().min(1).max(4).default(1).meta({ title: 'Count' } satisfies InputSchemaMetaType),
  background: z.enum(['auto', 'opaque', 'transparent']).optional().meta({
    title: 'Background', description: 'Nano Banana 3 only. transparent returns a PNG with Alpha; do not combine with layers.'
  } satisfies InputSchemaMetaType),
  layers: z.boolean().optional().meta({
    title: 'Layers', description: 'Nano Banana 3 only. Use count=1 and background omitted, auto, or opaque. Returns an opaque base followed by aligned transparent foregrounds; a layer set is billed once.'
  } satisfies InputSchemaMetaType),
});

const editHandler = createToolHandler({
  inputSchema: editInput,
  outputSchema,
  secretSchema,
  handler: async (input, ctx) => submitEdit(editInput.parse(input), ctx.secrets?.apiKey ?? '')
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
    pluginId: 'acedataNanoBanana',
    version: '0.2.11',
    name: { en: 'Nano Banana by Ace Data Cloud', 'zh-CN': 'Nano Banana 图像 · Ace Data Cloud' },
    description: {
      en: 'Generate and edit Nano Banana (NanoBanana) images through Ace Data Cloud and retrieve the same task.',
      'zh-CN': '通过 Ace Data Cloud 生成和编辑 Nano Banana（NanoBanana）图像并查询同一任务。'
    },
    versionDescription: { en: 'Illustrated installation, API key setup and first workflow in English and Chinese', 'zh-CN': '中英文图文指南：安装、配置应用密钥及运行第一个工作流' },
    author: 'Ace Data Cloud',
    repoUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/nanobanana/fastgpt',
    tutorialUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/nanobanana/fastgpt#quick-start',
    tags: ['multimodal'],
    permission: []
  },
  secretSchema,
  children: [
    {
      id: 'generate',
      name: { en: 'Generate Nano Banana image', 'zh-CN': '生成Nano Banana 图像' },
      description: { en: 'Submit one Nano Banana generation and return its task ID.', 'zh-CN': '提交一次Nano Banana 图像生成并返回任务 ID。' },
      toolDescription: 'Submit once. Do not call again to check a pending task.',
      handler: generateHandler
    },
    {
      id: 'editImage',
      name: { en: 'Edit Nano Banana image', 'zh-CN': '编辑图像' },
      description: { en: 'Edit one authorized image and return its task ID.', 'zh-CN': '编辑一张经授权的图片并返回任务 ID。' },
      toolDescription: 'Submit one edit. Use Retrieve task to check its ID without editing again.',
      handler: editHandler
    },
    {
      id: 'retrieveTasks',
      name: { en: 'Retrieve Nano Banana tasks', 'zh-CN': '批量查询任务' },
      description: { en: 'Read existing task IDs without submitting a generation.', 'zh-CN': '只读查询已有任务 ID，不重新生成。' },
      toolDescription: 'Use only existing task IDs. Each item retains its own pending, failed, or succeeded state.',
      handler: batchHandler
    },
    {
      id: 'retrieveTask',
      name: { en: 'Retrieve Nano Banana task', 'zh-CN': '查询任务' },
      description: { en: 'Read the status and result of an existing Nano Banana task.', 'zh-CN': '读取已有Nano Banana 图像任务的状态和结果。' },
      toolDescription: 'Read an existing task by ID without submitting a new generation.',
      handler: retrieveHandler
    }
  ]
});
