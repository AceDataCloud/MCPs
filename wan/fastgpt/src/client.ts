import { referencePayload, usesReferenceModel, type ReferenceInput } from './references.ts';

export type TaskResult = {
  taskId: string;
  traceId: string;
  status: 'pending' | 'succeeded' | 'failed';
  success: boolean;
  mediaUrls: string[];
  costCredits: number | null;
  videoId?: string;
  errorCode?: 'missing_video';
};

export type GenerateInput = {
  prompt?: string | undefined;
  referenceTaskType?: string | undefined;
  returnLastFrame?: boolean | undefined;
  outputFormat?: string | undefined;
  model: string;
  duration?: number | undefined;
  resolution: string;
  ratio: string;
  audio: boolean;
} & ReferenceInput;

const GENERATE_PATH = '/wan/videos';
const TASK_PATH = '/wan/tasks';
const failed = new Set(['failed', 'failure', 'error', 'cancelled', 'canceled', 'rejected']);
const pending = new Set(['pending', 'queued', 'processing', 'running', 'in_progress', 'accepted', 'submitted', 'waiting']);
const resultKeys = ['data', 'content', 'result', 'output', 'videos', 'items', 'task'] as const;

function obj(value: unknown): Record<string, unknown> | null {
  return value && typeof value === 'object' && !Array.isArray(value)
    ? value as Record<string, unknown> : null;
}

function str(value: unknown): string {
  return typeof value === 'string' ? value : '';
}

function id(value: unknown): string {
  return typeof value === 'string' || typeof value === 'number' ? String(value) : '';
}

function taskKey(value: string): string {
  const uuid = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;
  return uuid.test(value) ? value.toLowerCase() : value;
}

function resultRecords(value: unknown): Record<string, unknown>[] {
  if (Array.isArray(value)) return value.flatMap(resultRecords);
  const data = obj(value);
  return data ? [data, ...resultKeys.flatMap((key) => resultRecords(data[key]))] : [];
}

function states(value: Record<string, unknown>): string[] {
  return [str(value.status).trim().toLowerCase(), str(value.state).trim().toLowerCase()];
}

function videos(records: Record<string, unknown>[]): { urls: string[]; videoId: string } {
  const urls = new Set<string>();
  let videoId = '';
  for (const record of records) {
    const direct = str(record.video_url);
    if (URL.canParse(direct) && new URL(direct).protocol === 'https:') {
      urls.add(direct);
      videoId ||= str(record.video_id);
    }
    const otherUrls = [record.url, record.file_url, record.media_url,
      ...(Array.isArray(record.media_urls) ? record.media_urls : [])];
    for (const url of otherUrls) {
      if (typeof url !== 'string' || !URL.canParse(url)) continue;
      const parsed = new URL(url);
      if (parsed.protocol === 'https:' && /\.(mp4|webm|mov|m4v|mkv|avi|mpeg)$/i.test(parsed.pathname)) urls.add(url);
    }
  }
  return { urls: [...urls], videoId };
}

export function normalizeTask(body: unknown, options: { lookup?: boolean; taskId?: string } = {}): TaskResult {
  const data = obj(body);
  if (!data) throw new Error('Ace Data Cloud returned an invalid task response.');
  let responseValue: unknown = data.response;
  if (typeof responseValue === 'string') {
    try { responseValue = JSON.parse(responseValue); } catch { responseValue = null; }
  }
  const response = obj(responseValue);
  const task = obj(data.task);
  const returnedIds = [id(data.task_id), id(data.id), id(task?.id), id(response?.task_id)].filter(Boolean);
  const traceIds = [str(data.trace_id), str(response?.trace_id), str(task?.trace_id)].filter(Boolean);
  const taskId = returnedIds[0] ?? '';
  const traceId = traceIds[0] ?? '';
  if (options.lookup) {
    if (!taskId) throw new Error('Wan task was not found. Check the original task ID.');
    const expected = taskKey(options.taskId ?? taskId);
    if (returnedIds.some((value) => taskKey(value) !== expected)) {
      throw new Error('Wan returned a different task. Check the original task ID.');
    }
    if (traceIds.some((value) => value !== traceId)) {
      throw new Error('Wan returned a different trace for the original task.');
    }
  }

  const payload = 'response' in data ? response : data;
  const results = resultRecords(payload);
  const records = [data, ...resultRecords(task), ...results];
  const { urls, videoId } = videos(results);
  const hasFinish = data.finished_at != null && data.finished_at !== '';
  const isPending = records.some((value) => states(value).some((state) => pending.has(state)));
  const hasFailure = records.some((value) => {
    const indicators = states(value);
    return indicators.some((state) => failed.has(state))
      || (!indicators.some((state) => pending.has(state)) && (value.success === false || Boolean(value.error)));
  });

  let status: TaskResult['status'] = 'pending';
  let errorCode: TaskResult['errorCode'];
  if (!states(data).some((state) => pending.has(state)) && hasFailure) {
    status = 'failed';
  } else if (!isPending && (!options.lookup || hasFinish)) {
    if (urls.length > 0) status = 'succeeded';
    else if (hasFinish) {
      status = 'failed';
      errorCode = 'missing_video';
    }
  }

  const cost = obj(response?.cost) ?? obj(data.cost);
  const amount = cost?.amount;
  return {
    taskId, traceId, status, success: status === 'succeeded',
    mediaUrls: status === 'succeeded' ? urls : [],
    costCredits: typeof amount === 'number' && Number.isFinite(amount) ? amount : null,
    ...(status === 'succeeded' && videoId ? { videoId } : {}),
    ...(errorCode ? { errorCode } : {})
  };
}

async function post(path: string, apiKey: string, payload: Record<string, unknown>, extraHeaders: Record<string, string> = {}): Promise<unknown> {
  const key = apiKey.trim();
  if (!key || /^Bearer\s/i.test(key)) throw new Error('Enter the Ace Data Cloud API key without the Bearer prefix.');
  let response: Response;
  try {
    response = await fetch('https://api.acedata.cloud' + path, {
      method: 'POST',
      headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json', ...extraHeaders },
      body: JSON.stringify(payload),
      redirect: 'error',
      signal: AbortSignal.timeout(60000)
    });
  } catch {
    throw new Error('Connection failed. Check the original request history before submitting again.');
  }
  if (!response.ok) throw new Error('Ace Data Cloud HTTP ' + response.status + '. Check key, service access, balance, and request history.');
  try { return await response.json(); }
  catch { throw new Error('Ace Data Cloud returned invalid JSON. Check request history.'); }
}

export async function submitGeneration(input: GenerateInput, apiKey: string): Promise<TaskResult> {
  const edit = input.model === 'wan2.7-videoedit';
  const referenceModel = usesReferenceModel(input.model);
  const duration = input.duration ?? (edit ? undefined : 5);
  if (!input.prompt?.trim() && !edit && input.model !== 'wan2.7-i2v') throw new Error('Prompt is required for this model.');
  if (referenceModel && !['720P', '1080P'].includes(input.resolution)) throw new Error('Use 720P or 1080P for this model.');
  if (!edit && duration === 0) throw new Error('Duration 0 requires Wan 2.7 video editing.');
  if (['wan2.6-t2v', 'wan2.6-i2v', 'wan2.6-i2v-flash', 'wan2.6-r2v'].includes(input.model) && ![5, 10, 15].includes(duration ?? 5)) {
    throw new Error('Wan 2.6 duration must be 5, 10, or 15 seconds.');
  }
  if (['wan3.0-video','wan3.0-video-prime'].includes(input.model) && (duration ?? 5) > 30) throw new Error('Wan 3 supports at most 30 seconds.');
  const payload: Record<string, unknown> = {
    prompt: input.prompt,
    model: input.model,
    duration,
    resolution: input.resolution,
    ...(!referenceModel || input.model === 'wan2.7-t2v' ? { ratio: input.ratio } : {}),
    ...(!referenceModel || input.model === 'wan2.6-r2v-flash' ? { audio: input.audio } : {}),
    ...referencePayload(input),
    async: true,
  };
  if (['happywan','happywan-prime'].includes(input.model)) {
    if (input.referenceTaskType) payload.reference_task_type = input.referenceTaskType;
    if (input.outputFormat) payload.output_format = input.outputFormat;
    if (input.returnLastFrame !== undefined) payload.return_last_frame = input.returnLastFrame;
  }
  const body = await post(GENERATE_PATH, apiKey, payload);
  const result = normalizeTask(body);
  if (result.status === 'pending' && !result.taskId) throw new Error('Generation was accepted without a task ID. Check request history before retrying.');
  return result;
}

export async function retrieveTask(taskId: string, apiKey: string): Promise<TaskResult> {
  const body = await post(TASK_PATH, apiKey, { action: 'retrieve', id: taskId });
  return normalizeTask(body, { lookup: true, taskId });
}

export async function retrieveTasks(taskIds: string[], apiKey: string): Promise<{ status: 'pending' | 'succeeded' | 'failed'; success: boolean; taskIds: string[]; mediaUrls: string[]; items: TaskResult[] }> {
  if (taskIds.length === 0 || taskIds.length > 20 || taskIds.some((taskId) => !taskId.trim())) {
    throw new Error('Provide 1 to 20 existing task IDs.');
  }
  const body = await post(TASK_PATH, apiKey, { action: 'retrieve_batch', ids: taskIds });
  const envelope = obj(body);
  const rawItems = Array.isArray(body)
    ? body
    : Array.isArray(envelope?.items) ? envelope.items
    : Array.isArray(envelope?.tasks) ? envelope.tasks
    : Array.isArray(envelope?.data) ? envelope.data
    : [];
  // Batch APIs omit missing tasks; response position does not identify a task.
  const items = rawItems.map((item) => normalizeTask(item, { lookup: true }));
  const requestedIds = new Set(taskIds.map(taskKey));
  const returnedIds = new Set(items.map((item) => taskKey(item.taskId)));
  if (returnedIds.size !== items.length || [...returnedIds].some((taskId) => !requestedIds.has(taskId))) {
    throw new Error('Wan batch results did not match the original tasks.');
  }
  const hasAllTasks = returnedIds.size === requestedIds.size;
  const status = !hasAllTasks || items.length === 0 || items.some((item) => item.status === 'pending')
    ? 'pending'
    : items.some((item) => item.status === 'failed') ? 'failed' : 'succeeded';
  return {
    status,
    success: status === 'succeeded',
    taskIds,
    mediaUrls: status === 'succeeded' ? [...new Set(items.flatMap((item) => item.mediaUrls))] : [],
    items
  };
}
