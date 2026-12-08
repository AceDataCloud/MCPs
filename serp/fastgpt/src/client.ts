export type SearchType = 'search' | 'images' | 'news' | 'maps' | 'places' | 'videos';

export type SearchInput = {
  query: string;
  searchType: SearchType;
  number: number;
  page: number;
  country?: string | undefined;
  language?: string | undefined;
  timeRange?: string | undefined;
  imageSize?: string | undefined;
  resolveLinks?: boolean | undefined;
};

export type SearchItem = {
  title: string;
  url: string;
  snippet: string;
  imageUrl: string;
  source: string;
  address: string;
  latitude: number | null;
  longitude: number | null;
  date?: string;
  position?: number;
  thumbnailUrl?: string;
  imageWidth?: number;
  imageHeight?: number;
  duration?: string;
};

export type SearchResult = {
  query: string;
  searchType: SearchType;
  items: SearchItem[];
  returnedCount: number;
  costCredits: number | null;
  traceId: string;
  answerBox?: { title: string; answer: string; url: string };
  knowledgeGraph?: { title: string; description: string; url: string };
  relatedSearches?: string[];
};

function obj(value: unknown): Record<string, unknown> | null {
  return value && typeof value === 'object' && !Array.isArray(value)
    ? value as Record<string, unknown>
    : null;
}

function str(value: unknown): string {
  return typeof value === 'string' ? value : '';
}

function num(value: unknown): number | null {
  return typeof value === 'number' && Number.isFinite(value) ? value : null;
}

const responseKey: Record<SearchType, string> = {
  search: 'organic',
  images: 'images',
  news: 'news',
  maps: 'maps',
  places: 'places',
  videos: 'videos'
};

const timeRanges = new Set(['h', 'd', 'w', 'm', 'y', 'qdr:h', 'qdr:d', 'qdr:w', 'qdr:m', 'qdr:y']);
const imageSizes = new Set([
  'large', 'medium', 'icon', '2mp', '4mp', '6mp', '8mp', '10mp',
  '12mp', '15mp', '20mp', '40mp', '70mp'
]);

function normalizeItem(value: unknown): SearchItem {
  const item = obj(value) ?? {};
  const date = str(item.date);
  const position = num(item.position);
  const thumbnailUrl = str(item.thumbnail_url);
  const imageWidth = num(item.image_width);
  const imageHeight = num(item.image_height);
  const duration = str(item.duration);
  return {
    title: str(item.title) || str(item.name),
    url: str(item.link) || str(item.website) || str(item.google_url),
    snippet: str(item.snippet) || str(item.description),
    imageUrl: str(item.image_url),
    source: str(item.source),
    address: str(item.address),
    latitude: num(item.latitude),
    longitude: num(item.longitude),
    ...(date ? { date } : {}),
    ...(position !== null ? { position } : {}),
    ...(thumbnailUrl ? { thumbnailUrl } : {}),
    ...(imageWidth !== null ? { imageWidth } : {}),
    ...(imageHeight !== null ? { imageHeight } : {}),
    ...(duration ? { duration } : {}),
  };
}

export function normalizeSearch(body: unknown, input: SearchInput, traceId = ''): SearchResult {
  const data = obj(body);
  if (!data) throw new Error('Ace Data Cloud returned an invalid search response.');
  if (data.error || data.success === false) throw new Error('Search failed. Check the request trace in Ace Data Cloud.');

  const responseItems = data[responseKey[input.searchType]];
  // An explicit Maps list takes precedence over the previous Places fallback.
  const raw = input.searchType === 'maps' && responseItems === undefined ? data.places : responseItems;
  const answer = obj(data.answer_box);
  const answerBox = answer && {
    title: str(answer.title), answer: str(answer.answer) || str(answer.snippet), url: str(answer.link)
  };
  const graph = obj(data.knowledge_graph);
  const knowledgeGraph = graph && {
    title: str(graph.title), description: str(graph.description),
    url: str(graph.description_link) || str(graph.website)
  };
  const relatedSearches = Array.isArray(data.related_searches)
    ? data.related_searches.map((entry) => str(obj(entry)?.query)).filter(Boolean).slice(0, input.number)
    : [];
  const hasAnswer = answerBox && Object.values(answerBox).some(Boolean);
  const hasGraph = knowledgeGraph && Object.values(knowledgeGraph).some(Boolean);
  const supplementalOnly = input.searchType === 'search' && raw === undefined &&
    (hasAnswer || hasGraph || relatedSearches.length > 0);
  if (!Array.isArray(raw) && !supplementalOnly) {
    throw new Error('Search returned an unexpected result shape.');
  }
  const rows = Array.isArray(raw) ? raw : [];
  const cost = obj(data.cost);
  return {
    query: input.query,
    searchType: input.searchType,
    items: rows.slice(0, input.number).map(normalizeItem),
    returnedCount: rows.length,
    costCredits: num(cost?.amount),
    traceId: str(data.trace_id) || traceId,
    ...(answerBox && hasAnswer ? { answerBox } : {}),
    ...(knowledgeGraph && hasGraph ? { knowledgeGraph } : {}),
    ...(relatedSearches.length ? { relatedSearches } : {}),
  };
}

export async function googleSearch(input: SearchInput, apiKey: string): Promise<SearchResult> {
  const key = apiKey.trim();
  if (!key || /^Bearer\s/i.test(key)) {
    throw new Error('Enter the Ace Data Cloud API key without the Bearer prefix.');
  }
  if (input.timeRange && !['search', 'news'].includes(input.searchType)) {
    throw new Error('Time range applies only to web search and news.');
  }
  if (input.timeRange && !timeRanges.has(input.timeRange)) {
    throw new Error('Unsupported time range. Use h, d, w, m, y, or qdr:h/d/w/m/y.');
  }
  if (input.imageSize && input.searchType !== 'images') {
    throw new Error('Image size applies only to image search.');
  }
  if (input.imageSize && !imageSizes.has(input.imageSize)) {
    throw new Error('Unsupported image size. Use large, medium, icon, or a documented mp value.');
  }
  const body: Record<string, unknown> = {
    query: input.query,
    type: input.searchType,
    number: input.number,
    page: input.page
  };
  if (input.country) body.country = input.country;
  if (input.language) body.language = input.language;
  if (input.timeRange) body.range = input.timeRange;
  if (input.imageSize) body.image_size = input.imageSize;
  if (input.resolveLinks) body.resolve_links = true;
  let response: Response;
  try {
    response = await fetch('https://api.acedata.cloud/serp/google', {
      method: 'POST',
      headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      redirect: 'error',
      signal: AbortSignal.timeout(35000)
    });
  } catch {
    throw new Error('Connection failed. Check the original request history before retrying.');
  }
  if (!response.ok) {
    throw new Error('Ace Data Cloud HTTP ' + response.status + '. Check key, Google Search access, balance, and request history.');
  }
  let data: unknown;
  try {
    data = await response.json();
  } catch {
    throw new Error('Ace Data Cloud returned invalid JSON.');
  }
  return normalizeSearch(data, input, response.headers.get('x-trace-id') ?? '');
}
