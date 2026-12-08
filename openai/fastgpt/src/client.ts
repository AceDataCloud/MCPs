export type TaskResult = {
  taskId: string;
  traceId: string;
  status: 'pending' | 'succeeded' | 'failed';
  success: boolean;
  mediaUrls: string[];
  base64Images?: string[];
  errorCode?: 'missing_image';
};

type JsonObject = Record<string, unknown>;

const BASE_URL = 'https://api.acedata.cloud';
const succeeded = new Set(['succeeded', 'success', 'completed', 'complete', 'finished']);
const failed = new Set(['failed', 'failure', 'error', 'cancelled', 'canceled', 'rejected']);
const pending = new Set(['pending', 'queued', 'processing', 'running', 'in_progress', 'accepted', 'submitted', 'waiting']);
const mediaKeys = new Set(['url', 'image_url', 'media_url', 'file_url']);
// Preserve the omitted-quality behavior of workflows created before catalog expansion.
const legacyModels = new Set(['gpt-image-1', 'gpt-image-1.5', 'gpt-image-2']);

type ImageInput = { prompt: string; model: string; size: string; quality?: string | undefined; count: number };

function imagePayload(input: ImageInput): JsonObject {
  const quality = input.quality ?? (legacyModels.has(input.model) ? 'low' : undefined);
  return {
    prompt: input.prompt,
    model: input.model,
    size: input.size,
    ...(quality === undefined ? {} : { quality }),
    n: input.count,
    async: true,
    response_format: 'url'
  };
}

function object(value: unknown): JsonObject | null {
  return value && typeof value === 'object' && !Array.isArray(value)
    ? (value as JsonObject)
    : null;
}

function string(value: unknown): string {
  return typeof value === 'string' ? value : '';
}

function sameTaskId(a: string, b: string): boolean {
  const uuid = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;
  return uuid.test(a) && uuid.test(b) ? a.toLowerCase() === b.toLowerCase() : a === b;
}

function hasFinishedAt(value: unknown): boolean {
  if (typeof value === 'number') return Number.isFinite(value) && value > 0;
  if (typeof value !== 'string' || !value.trim()) return false;
  const numeric = Number(value);
  if (Number.isFinite(numeric)) return numeric > 0;
  const date = Date.parse(value);
  return Number.isFinite(date) && date > 0;
}

function imageUrls(value: unknown): string[] {
  const urls = new Set<string>();
  function visit(node: unknown): void {
    if (Array.isArray(node)) {
      node.forEach(visit);
      return;
    }
    const item = object(node);
    if (!item) return;
    for (const [key, child] of Object.entries(item)) {
      if (mediaKeys.has(key) && typeof child === 'string' && /^https:\/\//.test(child)) {
        urls.add(child);
      } else if (['data', 'result', 'response', 'output', 'images', 'media_urls'].includes(key)) {
        visit(child);
        if (key === 'media_urls' && Array.isArray(child)) {
          for (const url of child) if (typeof url === 'string' && /^https:\/\//.test(url)) urls.add(url);
        }
      }
    }
  }
  visit(value);
  return [...urls];
}

function imageBase64(value: unknown): string[] {
  const images = new Set<string>();
  function visit(node: unknown): void {
    if (Array.isArray(node)) {
      node.forEach(visit);
      return;
    }
    const item = object(node);
    if (!item) return;
    for (const [key, child] of Object.entries(item)) {
      if (key === 'b64_json' && typeof child === 'string' && child.trim()) {
        images.add(child);
      } else if (['data', 'result', 'response', 'output', 'images'].includes(key)) {
        visit(child);
      }
    }
  }
  visit(value);
  return [...images];
}

export function normalizeTask(body: unknown, fallbackTaskId = ''): TaskResult {
  const data = object(body);
  if (!data) throw new Error('Ace Data Cloud returned an invalid task response.');
  const task = object(data.task);
  const response = object(
    typeof data.response === 'string'
      ? (() => { try { return JSON.parse(data.response as string); } catch { return null; } })()
      : data.response
  );
  const ids = [data.task_id, data.id, task?.id, response?.task_id].map(string).filter(Boolean);
  if (fallbackTaskId && ids.length === 0) {
    throw new Error('Task not found or missing its original task ID.');
  }
  const expectedId = fallbackTaskId || ids[0] || '';
  if (expectedId && ids.some((id) => !sameTaskId(id, expectedId))) {
    throw new Error('The response did not match the requested original task.');
  }
  const traces = [data.trace_id, task?.trace_id, response?.trace_id].map(string).filter(Boolean);
  const firstTrace = traces[0] ?? '';
  if (traces.length > 1 && traces.some((trace) => !sameTaskId(trace, firstTrace))) {
    throw new Error('The response did not match the original task trace.');
  }
  const taskId = fallbackTaskId || ids[0] || '';
  const traceId = string(data.trace_id) || string(task?.trace_id) || string(response?.trace_id);
  const states = [data.status, data.state, task?.status, task?.state, response?.status, response?.state]
    .filter((value): value is string => typeof value === 'string')
    .map((value) => value.toLowerCase());
  const urls = [...new Set([...imageUrls(data), ...imageUrls(response)])];
  const base64 = [...new Set([...imageBase64(data), ...imageBase64(response)])];
  const hasImage = urls.length > 0 || base64.length > 0;
  const isTaskRecord = 'response' in data || 'finished_at' in data || 'created_at' in data;
  const finished = hasFinishedAt(data.finished_at);
  const unfinished = isTaskRecord && !finished;
  const hasFailure = states.some((state) => failed.has(state)) || data.success === false || response?.success === false || Boolean(data.error) || Boolean(response?.error);
  const isPending = unfinished || states.some((state) => pending.has(state));
  const hasTerminalSuccess = isTaskRecord ? finished : states.some((state) => succeeded.has(state)) || (data.success === true && hasImage);
  const outerPending = (typeof data.status === 'string' && pending.has(data.status.toLowerCase())) || (typeof data.state === 'string' && pending.has(data.state.toLowerCase()));
  const missingImage = !outerPending && !hasFailure && !isPending && hasTerminalSuccess && !hasImage;
  const status: TaskResult['status'] = outerPending ? 'pending' : hasFailure ? 'failed' : isPending ? 'pending' : missingImage ? 'failed' : hasTerminalSuccess && hasImage ? 'succeeded' : 'pending';
  return { taskId, traceId, status, success: status === 'succeeded', mediaUrls: status === 'succeeded' ? urls : [],
    ...(status === 'succeeded' && base64.length > 0 ? { base64Images: base64 } : {}),
    ...(missingImage ? { errorCode: 'missing_image' as const } : {}) };
}

async function request(path: string, apiKey: string, payload: JsonObject): Promise<unknown> {
  const key = apiKey.trim();
  if (!key || /^Bearer\s/i.test(key)) {
    throw new Error('Enter the Ace Data Cloud API key without the Bearer prefix.');
  }
  let response: Response;
  try {
    response = await fetch(BASE_URL + path, {
      method: 'POST',
      headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      redirect: 'error',
      signal: AbortSignal.timeout(60000)
    });
  } catch {
    throw new Error('Connection failed. Check the original request history before submitting again.');
  }
  if (!response.ok) {
    throw new Error(
      'Ace Data Cloud HTTP ' + response.status + '. Check your key, service access, balance, and request history.'
    );
  }
  try {
    return await response.json();
  } catch {
    throw new Error('Ace Data Cloud returned invalid JSON. Check the original request history.');
  }
}

export async function generateImage(
  input: ImageInput,
  apiKey: string
): Promise<TaskResult> {
  const body = await request('/openai/images/generations', apiKey, imagePayload(input));
  const result = normalizeTask(body);
  if (result.status === 'pending' && !result.taskId) {
    throw new Error('Generation was accepted without a task ID. Check request history before retrying.');
  }
  return result;
}

export async function editImage(
  input: ImageInput & { imageUrl: string },
  apiKey: string
): Promise<TaskResult> {
  const body = await request('/openai/images/edits', apiKey, {
    ...imagePayload(input),
    image: input.imageUrl
  });
  const result = normalizeTask(body);
  if (result.status === 'pending' && !result.taskId) {
    throw new Error('Edit was accepted without a task ID. Check request history before retrying.');
  }
  return result;
}

export async function retrieveTask(taskId: string, apiKey: string): Promise<TaskResult> {
  const body = await request('/openai/tasks', apiKey, { action: 'retrieve', id: taskId });
  return normalizeTask(body, taskId);
}

export async function retrieveTasks(taskIds: string[], apiKey: string): Promise<{ status: 'pending' | 'succeeded' | 'failed'; success: boolean; taskIds: string[]; mediaUrls: string[]; items: TaskResult[] }> {
  taskIds = taskIds.map((taskId) => taskId.trim());
  if (taskIds.length === 0 || taskIds.length > 20 || taskIds.some((taskId) => !taskId)) {
    throw new Error('Provide 1 to 20 existing task IDs.');
  }
  if (taskIds.some((id, index) => taskIds.slice(0, index).some((other) => sameTaskId(id, other)))) {
    throw new Error('Task IDs must be unique.');
  }
  const body = await request('/openai/tasks', apiKey, { action: 'retrieve_batch', ids: taskIds });
  const envelope = object(body);
  const rawItems = Array.isArray(body)
    ? body
    : Array.isArray(envelope?.items) ? envelope.items
    : Array.isArray(envelope?.tasks) ? envelope.tasks
    : Array.isArray(envelope?.data) ? envelope.data
    : null;
  if (!rawItems) throw new Error('The task batch response did not contain a task list.');
  // Batch APIs omit missing tasks; response position does not identify a task.
  const items = rawItems.map((item) => normalizeTask(item));
  const returnedIds: string[] = [];
  for (const item of items) {
    if (!item.taskId || !taskIds.some((id) => sameTaskId(id, item.taskId)) || returnedIds.some((id) => sameTaskId(id, item.taskId))) {
      throw new Error('The batch response did not match the requested original tasks.');
    }
    returnedIds.push(item.taskId);
  }
  const hasAllTasks = taskIds.every((taskId) => returnedIds.some((id) => sameTaskId(taskId, id)));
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
