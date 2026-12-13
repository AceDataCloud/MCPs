import {
  createToolHandler,
  defineToolSet,
  type InputSchemaMetaType,
  type OutputSchemaMetaType,
  type SecretSchemaMetaType
} from '@fastgpt-plugin/sdk-factory';
import z from 'zod';
import type { TaskResult } from './src/client.ts';

import { editImage, generateImage, retrieveTask, retrieveTasks } from './src/client.ts';
import { GENERATION_MODELS, GENERATION_QUALITIES, EDIT_MODELS, EDIT_QUALITIES } from './src/model-catalog.ts';

// Saved workflows may contain these IDs. Only current models appear in the host schema.
const legacyImageModels = ['dall-e-2', 'dall-e-3', 'gpt-image-1', 'gpt-image-1.5'] as const;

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
  status: z.enum(['pending', 'succeeded', 'failed']).meta({
    title: 'Task status'
  } satisfies OutputSchemaMetaType),
  success: z.boolean().meta({ title: 'Succeeded' } satisfies OutputSchemaMetaType),
  mediaUrls: z.array(z.string()).meta({ title: 'Image URLs' } satisfies OutputSchemaMetaType),
  base64Images: z.array(z.string()).optional().meta({ title: 'Base64 images' } satisfies OutputSchemaMetaType),
  errorCode: z.enum(['missing_image']).optional().meta({ title: 'Failure code' } satisfies OutputSchemaMetaType)
});

const generateInput = z.object({
  prompt: z.string().trim().min(1).max(32000).meta({
    title: 'Prompt',
    description: 'Describe one image to generate.',
    isToolParam: true
  } satisfies InputSchemaMetaType),
  model: z.enum([...GENERATION_MODELS, ...legacyImageModels]).default('gpt-image-2').meta({
    title: 'Model',
    enum: [...GENERATION_MODELS],
    description: 'Check access and current price before switching models.'
  }),
  size: z.enum(['1024x1024', '1024x1536', '1536x1024']).default('1024x1024').meta({
    title: 'Size'
  } satisfies InputSchemaMetaType),
  quality: z.enum(GENERATION_QUALITIES).optional().meta({
    title: 'Quality',
    description: 'Optional. Check the selected model\'s quality options and current pricing.'
  } satisfies InputSchemaMetaType),
  count: z.number().int().min(1).max(10).default(1).meta({
    title: 'Image count',
    description: 'Each output image may be billed. Keep 1 for the first run.'
  } satisfies InputSchemaMetaType)
});

const generateHandler = createToolHandler({
  inputSchema: generateInput,
  outputSchema,
  secretSchema,
  // FastGPT can invoke handlers without first applying schema defaults or validation.
  handler: async (input, ctx) => generateImage(generateInput.parse(input), ctx.secrets?.apiKey ?? '')
});

const editInput = z.object({
  imageUrl: z.string().url().startsWith('https://').meta({ format: 'uri' }).meta({
    title: 'Reference image URL',
    description: 'An accessible HTTPS image that you may edit.'
  } satisfies InputSchemaMetaType),
  prompt: z.string().trim().min(1).max(32000).meta({ title: 'Edit prompt', isToolParam: true } satisfies InputSchemaMetaType),
  model: z.enum([...EDIT_MODELS, ...legacyImageModels]).default('gpt-image-2').meta({ title: 'Model', enum: [...EDIT_MODELS] }),
  size: z.enum(['1024x1024', '1024x1536', '1536x1024']).default('1024x1024').meta({ title: 'Size' } satisfies InputSchemaMetaType),
  quality: z.enum(EDIT_QUALITIES).optional().meta({ title: 'Quality' } satisfies InputSchemaMetaType),
  count: z.number().int().min(1).max(10).default(1).meta({ title: 'Image count' } satisfies InputSchemaMetaType)
});

const editHandler = createToolHandler({
  inputSchema: editInput,
  outputSchema,
  secretSchema,
  handler: async (input, ctx) => editImage(editInput.parse(input), ctx.secrets?.apiKey ?? '')
});

const retrieveInput = z.object({
  taskId: z.string().trim().min(1).meta({
    title: 'Task ID',
    description: 'Bind this to Generate image → Task ID. Querying the same ID does not generate again.',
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
    base64Images: z.array(z.string()).optional(),
    errorCode: z.enum(['missing_image']).optional(),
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
    pluginId: 'acedataGptImage',
    version: '0.2.13',
    name: { en: 'GPT Image by Ace Data Cloud', 'zh-CN': 'GPT Image 图像 · Ace Data Cloud' },
    description: {
      en: 'Generate and edit images using the published Ace Data Cloud image API models; retrieve a single task or existing task batch.',
      'zh-CN': '使用 Ace Data Cloud 图像 API 已公布的模型生成和编辑图像，支持单项或批量查询已有任务。'
    },
    versionDescription: { en: 'Illustrated installation, API key setup and first workflow in English and Chinese', 'zh-CN': '中英文图文指南：安装、配置应用密钥及运行第一个工作流' },
    author: 'Ace Data Cloud',
    repoUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/openai/fastgpt',
    tutorialUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/openai/fastgpt#quick-start',
    tags: ['multimodal'],
    permission: []
  },
  secretSchema,
  children: [
    {
      id: 'generateImage',
      name: { en: 'Generate GPT Image', 'zh-CN': '生成图像' },
      description: {
        en: 'Submit one GPT Image generation and return its task ID.',
        'zh-CN': '提交一次 GPT 图像生成并返回任务 ID。'
      },
      toolDescription: 'Generate one image. Do not call again to check a pending task.',
      handler: generateHandler
    },
    {
      id: 'editImage',
      name: { en: 'Edit GPT Image image', 'zh-CN': '编辑图像' },
      description: { en: 'Edit one authorized image and return its task ID.', 'zh-CN': '编辑一张经授权的图片并返回任务 ID。' },
      toolDescription: 'Submit one edit. Use Retrieve task to check its ID without editing again.',
      handler: editHandler
    },
    {
      id: 'retrieveTasks',
      name: { en: 'Retrieve GPT Image tasks', 'zh-CN': '批量查询任务' },
      description: { en: 'Read existing task IDs without submitting a generation.', 'zh-CN': '只读查询已有任务 ID，不重新生成。' },
      toolDescription: 'Use only existing task IDs. Each item retains its own pending, failed, or succeeded state.',
      handler: batchHandler
    },
    {
      id: 'retrieveTask',
      name: { en: 'Retrieve GPT Image task', 'zh-CN': '查询任务' },
      description: {
        en: 'Read the current status and result of an existing GPT Image task.',
        'zh-CN': '读取已有 GPT 图像任务的状态和结果。'
      },
      toolDescription: 'Retrieve an existing task by ID without submitting a new generation.',
      handler: retrieveHandler
    }
  ]
});
