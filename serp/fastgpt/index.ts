import {
  createToolHandler,
  defineTool,
  type InputSchemaMetaType,
  type OutputSchemaMetaType,
  type SecretSchemaMetaType
} from '@fastgpt-plugin/sdk-factory';
import z from 'zod';

import { googleSearch } from './src/client.ts';

const secretSchema = z.object({
  apiKey: z.string().min(1).meta({
    title: 'Ace Data Cloud API key',
    description: 'Create an application API key at platform.acedata.cloud. Do not include Bearer.',
    isSecret: true
  } satisfies SecretSchemaMetaType)
});

const searchType = z.enum(['search', 'images', 'news', 'maps', 'places', 'videos']);

const inputSchema = z.object({
  query: z.string().trim().min(1).max(2048).meta({
    title: 'Query',
    description: 'Google search query.',
    isToolParam: true
  } satisfies InputSchemaMetaType),
  searchType: searchType.default('search').meta({
    title: 'Search type',
    description: 'Web, image, news, maps, places, or video results.'
  } satisfies InputSchemaMetaType),
  number: z.number().int().min(1).max(100).default(3).meta({
    title: 'Results to show',
    description: 'The API may return more; the tool shows at most this many.'
  } satisfies InputSchemaMetaType),
  page: z.number().int().min(1).max(100).default(1).meta({
    title: 'Page'
  } satisfies InputSchemaMetaType),
  country: z.string().trim().max(32).optional().meta({
    title: 'Country code',
    description: 'Optional country, for example us or cn.'
  } satisfies InputSchemaMetaType),
  language: z.string().trim().max(32).optional().meta({
    title: 'Language code',
    description: 'Optional language, for example en or zh.'
  } satisfies InputSchemaMetaType),
  timeRange: z.string().trim().max(8).optional().meta({
    title: 'Time range',
    description: 'Only for web search and news: h, d, w, m, y, or qdr:h/d/w/m/y. Leave blank otherwise.'
  } satisfies InputSchemaMetaType),
  imageSize: z.string().trim().max(8).optional().meta({
    title: 'Image size',
    description: 'Only for image search: large, medium, icon, or 2mp through 70mp. Leave blank otherwise.'
  } satisfies InputSchemaMetaType)
});

const handler = createToolHandler({
  inputSchema,
  outputSchema: z.object({
    query: z.string().meta({ title: 'Query' } satisfies OutputSchemaMetaType),
    searchType: searchType.meta({ title: 'Search type' } satisfies OutputSchemaMetaType),
    items: z.array(z.object({
      title: z.string(),
      url: z.string(),
      snippet: z.string(),
      imageUrl: z.string(),
      source: z.string(),
      address: z.string(),
      latitude: z.number().nullable(),
      longitude: z.number().nullable(),
      date: z.string().optional(),
      position: z.number().optional(),
      thumbnailUrl: z.string().optional(),
      imageWidth: z.number().optional(),
      imageHeight: z.number().optional(),
      duration: z.string().optional()
    })).meta({ title: 'Results' } satisfies OutputSchemaMetaType),
    answerBox: z.object({
      title: z.string(), answer: z.string(), url: z.string()
    }).optional().meta({ title: 'Direct answer' } satisfies OutputSchemaMetaType),
    knowledgeGraph: z.object({
      title: z.string(), description: z.string(), url: z.string()
    }).optional().meta({ title: 'Knowledge panel' } satisfies OutputSchemaMetaType),
    relatedSearches: z.array(z.string()).optional().meta({ title: 'Related searches' } satisfies OutputSchemaMetaType),
    returnedCount: z.number().int().meta({ title: 'API result count' } satisfies OutputSchemaMetaType),
    costCredits: z.number().nullable().meta({ title: 'Reported Credits' } satisfies OutputSchemaMetaType),
    traceId: z.string().meta({ title: 'Trace ID' } satisfies OutputSchemaMetaType)
  }),
  secretSchema,
  // FastGPT can invoke the handler without first applying schema defaults.
  handler: async (input, ctx) => googleSearch(inputSchema.parse(input), ctx.secrets?.apiKey ?? '')
});

export default defineTool({
  manifest: {
    pluginId: 'acedataGoogleSearch',
    version: '0.1.6',
    name: { en: 'Ace Data Cloud Google Search', 'zh-CN': 'Ace Data Cloud 谷歌搜索' },
    description: {
      en: 'Search Google web, images, news, maps, places, and videos through Ace Data Cloud.',
      'zh-CN': '通过 Ace Data Cloud 搜索谷歌网页、图片、新闻、地图、地点和视频。'
    },
    versionDescription: { en: 'Illustrated installation, API key setup and first workflow in English and Chinese', 'zh-CN': '中英文图文指南：安装、配置应用密钥及运行第一个工作流' },
    author: 'Ace Data Cloud',
    repoUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/serp/fastgpt',
    tutorialUrl: 'https://github.com/AceDataCloud/MCPs/tree/main/serp/fastgpt#quick-start',
    tags: ['search'],
    permission: []
  },
  handler
});
