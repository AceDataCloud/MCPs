import {
  createToolHandler,
  defineToolSet,
  type InputSchemaMetaType,
  type OutputSchemaMetaType,
  type SecretSchemaMetaType
} from '@fastgpt-plugin/sdk-factory';
import z from 'zod';
import { referenceInputs } from './src/references.ts';
import { MODEL_HELP } from './src/model-catalog.ts';

import { submitGeneration, retrieveTask, retrieveTasks } from './src/client.ts';
import type { TaskResult } from './src/client.ts';

// Keep the published nullable JSON Schema shape for existing workflows.
const creditValue = () => z.union([z.number(), z.null().describe('Not reported')]);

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
  costCredits: creditValue().meta({ title: 'Reported Credits' } satisfies OutputSchemaMetaType),
  videoId: z.string().optional().meta({ title: 'Video ID' } satisfies OutputSchemaMetaType),
  errorCode: z.literal('missing_video').optional().meta({ title: 'Error code' } satisfies OutputSchemaMetaType)
});

const generateInput = z.object({
  ...referenceInputs,
  prompt: z.string().trim().min(1).max(10000).optional().meta({ title: 'Prompt', description: 'Required except for Wan 2.7 frame animation, continuation or video editing.', isToolParam: true } satisfies InputSchemaMetaType),
  model: z.string().trim().min(1).max(256).default('wan3.0-video').meta({ title: 'Model', description: MODEL_HELP } satisfies InputSchemaMetaType),
  referenceTaskType: z.enum(['auto','reference','edit','extend']).optional().meta({ title: 'HappyWan task type' } satisfies InputSchemaMetaType),
  outputFormat: z.enum(['mp4','mov']).optional().meta({ title: 'HappyWan output format' } satisfies InputSchemaMetaType),
  returnLastFrame: z.boolean().optional().meta({ title: 'Return last frame (HappyWan)' } satisfies InputSchemaMetaType),
  duration: z.union([z.literal(-1), z.literal(0), z.number().int().min(2).max(45)]).optional().meta({ title: 'Duration', description: 'Defaults to 5 seconds except Wan 2.7 video editing, where omission or 0 keeps the source length.' } satisfies InputSchemaMetaType),
  resolution: z.string().trim().min(1).max(256).default('720P').meta({ title: 'Resolution' } satisfies InputSchemaMetaType),
  ratio: z.string().trim().min(1).max(256).default('16:9').meta({ title: 'Ratio' } satisfies InputSchemaMetaType),
  audio: z.boolean().default(false).meta({ title: 'Audio' } satisfies InputSchemaMetaType),
});

const generateHandler = createToolHandler({
  inputSchema: generateInput,
  outputSchema,
  secretSchema,
  // FastGPT can invoke the handler without applying schema defaults or validation.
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
    costCredits: creditValue(),
    videoId: z.string().optional(),
    errorCode: z.literal('missing_video').optional(),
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
    pluginId: 'acedataWan',
    version: '0.2.13',
    name: { en: 'Ace Data Cloud Wan', 'zh-CN': 'Ace Data Cloud Wan 视频' },
    description: {
      en: 'Generate video with Wan through Ace Data Cloud and retrieve the same task.',
      'zh-CN': '通过 Ace Data Cloud Wan 视频生成并查询同一任务。'
    },
    versionDescription: { en: 'Adds Wan 2.7 and Wan 2.6 Reference Flash workflows', 'zh-CN': '新增 Wan 2.7 和 Wan 2.6 参考视频 Flash 工作流' },
    author: 'Ace Data Cloud',
    repoUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/wan/fastgpt',
    tutorialUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/wan/fastgpt#quick-start',
    tags: ['multimodal'],
    permission: []
  },
  secretSchema,
  children: [
    {
      id: 'generate',
      name: { en: 'Generate video', 'zh-CN': '生成Wan 视频' },
      description: { en: 'Submit one Wan generation and return its task ID.', 'zh-CN': '提交一次Wan 视频生成并返回任务 ID。' },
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
      description: { en: 'Read the status and result of an existing Wan task.', 'zh-CN': '读取已有Wan 视频任务的状态和结果。' },
      toolDescription: 'Read an existing task by ID without submitting a new generation.',
      handler: retrieveHandler
    }
  ]
});
