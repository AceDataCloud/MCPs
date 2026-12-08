export type TaskResult = {
  taskId: string;
  traceId: string;
  status: 'pending' | 'succeeded' | 'failed';
  success: boolean;
  mediaUrls: string[];
  costCredits: number | null;
  errorCode?: 'missing_audio';
};

export type GenerateInput = {
  text: string;
  model: string;
  format: string;
};

const GENERATE_PATH = '/fish/tts';
const TASK_PATH = '/fish/tasks';
const failed = new Set(['failed', 'failure', 'error', 'cancelled', 'canceled', 'rejected']);
const pending = new Set(['pending', 'queued', 'processing', 'running', 'in_progress', 'accepted', 'submitted', 'waiting']);
const resultKeys = ['data', 'content', 'result', 'output', 'audios', 'items', 'task'] as const;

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

function audioUrls(records: Record<string, unknown>[]): string[] {
  const urls = new Set<string>();
  for (const record of records) {
    const otherUrls = [record.url, record.file_url, record.media_url,
      ...(Array.isArray(record.media_urls) ? record.media_urls : [])];
    if (typeof record.audio_url === 'string' && URL.canParse(record.audio_url)
      && new URL(record.audio_url).protocol === 'https:') {
      urls.add(record.audio_url);
    }
    for (const url of otherUrls) {
      if (typeof url !== 'string' || !URL.canParse(url)) continue;
      const parsed = new URL(url);
      if (parsed.protocol === 'https:' && /\.(mp3|wav|pcm|ogg|opus|aac|m4a|flac)$/i.test(parsed.pathname)) urls.add(url);
    }
  }
  return [...urls];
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
    if (!taskId) throw new Error('Fish Audio task was not found. Check the original task ID.');
    const expected = taskKey(options.taskId ?? taskId);
    if (returnedIds.some((value) => taskKey(value) !== expected)) {
      throw new Error('Fish Audio returned a different task. Check the original task ID.');
    }
    if (traceIds.some((value) => value !== traceId)) {
      throw new Error('Fish Audio returned a different trace for the original task.');
    }
  }

  const payload = 'response' in data ? response : data;
  const results = resultRecords(payload);
  const records = [data, ...resultRecords(task), ...results];
  const urls = audioUrls(results);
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
      errorCode = 'missing_audio';
    }
  }

  const cost = obj(response?.cost) ?? obj(data.cost);
  const amount = cost?.amount;
  return {
    taskId, traceId, status, success: status === 'succeeded',
    mediaUrls: status === 'succeeded' ? urls : [],
    costCredits: typeof amount === 'number' && Number.isFinite(amount) ? amount : null,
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
  const payload: Record<string, unknown> = {
    text: input.text,
    format: input.format,
    async: true,
  };
  const body = await post(GENERATE_PATH, apiKey, payload, { model: input.model });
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
    throw new Error('Fish Audio batch results did not match the original tasks.');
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
