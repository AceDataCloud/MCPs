type Field = { key: string; kind: string; required: boolean };
type Operation = { endpoint: string; body: Record<string, unknown>; fields: Record<string, Field> };
const operations: Record<string, Operation> = {
  "generate": {
    "endpoint": "audios",
    "body": {
      "action": "generate",
      "custom": false,
      "async": true
    },
    "fields": {
      "prompt": {
        "key": "prompt",
        "kind": "text",
        "required": true
      },
      "model": {
        "key": "model",
        "kind": "model",
        "required": false
      },
      "asset_id": {
        "key": "asset_id",
        "kind": "text",
        "required": false
      },
      "asset_type": {
        "key": "asset_type",
        "kind": "asset_type",
        "required": false
      }
    }
  },
  "custom": {
    "endpoint": "audios",
    "body": {
      "action": "generate",
      "custom": true,
      "async": true
    },
    "fields": {
      "lyric": {
        "key": "lyric",
        "kind": "text",
        "required": true
      },
      "style": {
        "key": "style",
        "kind": "text",
        "required": true
      },
      "title": {
        "key": "title",
        "kind": "text",
        "required": true
      },
      "model": {
        "key": "model",
        "kind": "model",
        "required": false
      },
      "style_influence": {
        "key": "style_influence",
        "kind": "style_strength",
        "required": false
      }
    }
  },
  "upload": {
    "endpoint": "audios",
    "body": {
      "action": "upload",
      "async": true
    },
    "fields": {
      "audio_url": {
        "key": "audio_url",
        "kind": "url",
        "required": true
      },
      "name": {
        "key": "name",
        "kind": "text",
        "required": false
      },
      "audio_id": {
        "key": "audio_id",
        "kind": "text",
        "required": false
      }
    }
  },
  "cover": {
    "endpoint": "audios",
    "body": {
      "action": "cover",
      "model": "acemusic-v1.1",
      "async": true
    },
    "fields": {
      "audio_id": {
        "key": "audio_id",
        "kind": "text",
        "required": true
      },
      "lyric": {
        "key": "lyric",
        "kind": "text",
        "required": true
      },
      "style": {
        "key": "style",
        "kind": "text",
        "required": true
      },
      "title": {
        "key": "title",
        "kind": "text",
        "required": false
      },
      "audio_influence": {
        "key": "audio_influence",
        "kind": "strength",
        "required": false
      },
      "style_influence": {
        "key": "style_influence",
        "kind": "style_strength",
        "required": false
      }
    }
  },
  "mashup": {
    "endpoint": "audios",
    "body": {
      "action": "mashup",
      "model": "acemusic-v1.1",
      "async": true
    },
    "fields": {
      "first_audio_id": {
        "key": "first_audio_id",
        "kind": "text",
        "required": true
      },
      "second_audio_id": {
        "key": "second_audio_id",
        "kind": "text",
        "required": true
      },
      "lyric": {
        "key": "lyric",
        "kind": "text",
        "required": true
      },
      "style": {
        "key": "style",
        "kind": "text",
        "required": true
      },
      "title": {
        "key": "title",
        "kind": "text",
        "required": false
      },
      "audio_influence": {
        "key": "audio_influence",
        "kind": "strength",
        "required": false
      },
      "style_influence": {
        "key": "style_influence",
        "kind": "style_strength",
        "required": false
      },
      "third_audio_id": {
        "key": "third_audio_id",
        "kind": "text",
        "required": false
      }
    }
  },
  "lyrics": {
    "endpoint": "lyrics",
    "body": {},
    "fields": {
      "prompt": {
        "key": "prompt",
        "kind": "text",
        "required": true
      },
      "style": {
        "key": "style",
        "kind": "text",
        "required": false
      }
    }
  },
  "retrieve": {
    "endpoint": "tasks",
    "body": {
      "action": "retrieve"
    },
    "fields": {
      "task_id": {
        "key": "id",
        "kind": "text",
        "required": true
      }
    }
  },
  "batch": {
    "endpoint": "tasks",
    "body": {
      "action": "retrieve_batch"
    },
    "fields": {
      "task_ids": {
        "key": "ids",
        "kind": "ids",
        "required": true
      }
    }
  },
  "history": {
    "endpoint": "tasks",
    "body": {
      "action": "list"
    },
    "fields": {
      "type": {
        "key": "type",
        "kind": "task_type",
        "required": false
      },
      "created_at_min": {
        "key": "created_at_min",
        "kind": "timestamp",
        "required": false
      },
      "created_at_max": {
        "key": "created_at_max",
        "kind": "timestamp",
        "required": false
      },
      "cursor": { "key": "cursor", "kind": "text", "required": false },
      "page": {
        "key": "page",
        "kind": "page",
        "required": false
      },
      "page_size": {
        "key": "page_size",
        "kind": "size",
        "required": false
      }
    }
  },
  "upload_asset": {
    "endpoint": "assets",
    "body": {
      "action": "upload",
      "async": true
    },
    "fields": {
      "type": {
        "key": "type",
        "kind": "asset_type",
        "required": true
      },
      "url": {
        "key": "url",
        "kind": "url",
        "required": true
      },
      "name": {
        "key": "name",
        "kind": "text",
        "required": false
      }
    }
  },
  "get_asset": {
    "endpoint": "assets",
    "body": {
      "action": "retrieve"
    },
    "fields": {
      "id": {
        "key": "id",
        "kind": "text",
        "required": true
      }
    }
  },
  "list_assets": {
    "endpoint": "assets",
    "body": {
      "action": "retrieve"
    },
    "fields": {
      "type": {
        "key": "type",
        "kind": "asset_type",
        "required": false
      },
      "page": {
        "key": "page",
        "kind": "page",
        "required": false
      },
      "page_size": {
        "key": "page_size",
        "kind": "size",
        "required": false
      }
    }
  }
};

function taskKey(id: string): string {
  return /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(id) ? id.toLowerCase() : id;
}

function parseTaskIds(value: unknown): string[] {
  if (typeof value !== 'string') throw new Error('Enter one task ID per line');
  const ids = value.split(/\r?\n/).map(id => id.trim()).filter(Boolean);
  if (ids.length < 1 || ids.length > 100) throw new Error('Provide 1 to 100 task IDs');
  if (new Set(ids.map(taskKey)).size !== ids.length) throw new Error('Task IDs must be unique');
  return ids;
}

export function buildRequest(operation: string, values: Record<string, unknown>) {
  const spec = operations[operation];
  if (!spec) throw new Error("Unknown ACE Music operation");
  const body = { ...spec.body };
  for (const [field, entry] of Object.entries(spec.fields)) {
    let value = values[field];
    if (typeof value === "string") value = value.trim();
    if (value == null || value === "") {
      if (entry.required) throw new Error(field + " is required");
      continue;
    }
    const kind = entry.kind;
    if (["strength", "style_strength", "page", "size"].includes(kind)) {
      const max = kind === "page" ? 10001 : 100;
      if (typeof value !== "number" || !Number.isFinite(value) || value < 1 || value > max ||
          (kind !== "strength" && !Number.isInteger(value))) throw new Error("Invalid " + field);
    } else if (kind === "ids") {
      value = parseTaskIds(value);
    } else if (kind === "timestamp") {
      if (typeof value !== "number" || !Number.isFinite(value) || value < 0) throw new Error("Invalid " + field);
    } else {
      if (typeof value !== "string" || value.length > 20000) throw new Error("Invalid " + field);
      if (kind === "task_type" && !['audios', 'lyrics'].includes(value)) throw new Error('History type must be audios or lyrics');
      if (kind === "model" && !["acemusic-v1.1", "acemusic-v1"].includes(value)) throw new Error("Unknown ACE Music model");
      if (kind === "asset_type" && !["midi", "image", "video"].includes(value)) throw new Error("Choose midi, image or video");
      if (kind === "url") {
        const parsed = new URL(value);
        if (parsed.protocol !== "https:" || !parsed.hostname || parsed.username || parsed.password) throw new Error("Use a public HTTPS URL");
      }
    }
    body[entry.key] = value;
  }
  if (operation === "generate" && (body.asset_id || body.asset_type)) {
    if (!body.asset_id || !body.asset_type || (body.model && body.model !== "acemusic-v1.1"))
      throw new Error("Reference generation requires an asset ID and type with ACE Music v1.1");
  }
  if (operation === "custom" && body.style_influence !== undefined && body.model === "acemusic-v1")
    throw new Error("Style influence requires acemusic-v1.1");
  if (operation === "mashup") {
    const references = [body.first_audio_id, body.second_audio_id];
    if (body.third_audio_id) references.push(body.third_audio_id);
    if (new Set(references).size !== references.length) throw new Error("The reference track IDs must be distinct");
    body.mashup_audio_ids = references;
    delete body.third_audio_id;
    delete body.first_audio_id;
    delete body.second_audio_id;
  }
  if (operation === 'history') {
    if (body.cursor !== undefined) {
      if (body.page !== undefined) throw new Error('Use cursor or page, not both');
      if (body.page_size !== undefined) body.limit = body.page_size;
      delete body.page_size;
    }
    if (typeof body.created_at_min === 'number' && typeof body.created_at_max === 'number' &&
        body.created_at_min > body.created_at_max) {
      throw new Error('Creation time minimum must not exceed maximum');
    }
    if ((Number(body.page ?? 1) - 1) * Number(body.page_size ?? 20) > 10_000) {
      throw new Error('History offset must not exceed 10,000');
    }
  }
  return { endpoint: spec.endpoint, body };
}

export async function invoke(token: string, operation: string, values: Record<string, unknown>): Promise<Record<string, unknown>> {
  if (!token?.trim()) throw new Error("Configure an Ace Data Cloud application API key");
  const { endpoint, body } = buildRequest(operation, values);
  const response = await fetch("https://api.acedata.cloud/acemusic/" + endpoint, {
    method: "POST",
    headers: { Authorization: "Bearer " + token.trim(), "Content-Type": "application/json" },
    body: JSON.stringify(body),
    redirect: "error",
    signal: AbortSignal.timeout(120000),
  });
  if (!response.ok) throw new Error("ACE Music returned HTTP " + response.status + ". Check task history before submitting again.");
  const result = await response.json();
  if (!result || typeof result !== "object" || Array.isArray(result)) throw new Error("Unexpected ACE Music response");
  return result as Record<string, unknown>;
}


type RecordValue = Record<string, unknown>;
export const taskStatuses = ['pending', 'submission_unknown', 'succeeded', 'partial_failed', 'failed', 'not_found'] as const;
type TaskStatus = typeof taskStatuses[number];
type TaskOutput = {
  task_id: string;
  task_status: TaskStatus;
  audio_urls: string[];
  asset_id?: string;
  error_code?: 'missing_result';
};

type ToolResult = { result: RecordValue; task_id: string } &
  Partial<Omit<TaskOutput, 'task_id'> & { task_results: TaskOutput[]; missing_task_ids: string[] }>;
const terminalStates = new Set(['succeeded', 'partial_failed', 'failed']);
const pendingStates = new Set(['created', 'submitting', 'processing', 'storing', 'submission_unknown', 'pending']);
const submissions = new Set(['generate', 'custom', 'upload', 'cover', 'mashup', 'upload_asset']);

function record(value: unknown): RecordValue | undefined {
  return value && typeof value === 'object' && !Array.isArray(value) ? value as RecordValue : undefined;
}

function text(value: unknown): string {
  return typeof value === 'string' ? value.trim() : '';
}

function state(value: RecordValue): string {
  return (text(value.state) || text(value.status)).toLowerCase();
}

function taskPayload(row: RecordValue): RecordValue {
  if (!('response' in row)) return row;
  if (typeof row.response !== 'string') return record(row.response) ?? {};
  try { return record(JSON.parse(row.response)) ?? {}; } catch { return {}; }
}

function availableAsset(value: unknown): string {
  const asset = record(value);
  return asset && asset.status === 'available' ? text(asset.id) : '';
}

function summarizeTask(row: RecordValue, expectedId = '', submittedType = ''): TaskOutput {
  if (expectedId && Object.keys(row).length === 0) {
    return { task_id: expectedId, task_status: 'not_found', audio_urls: [] };
  }
  const payload = taskPayload(row);
  const reportedIds = [row.id, row.task_id, payload.task_id].map(text).filter(Boolean);
  const taskId = expectedId || reportedIds[0] || '';
  if (!reportedIds.length || reportedIds.some(id => taskKey(id) !== taskKey(taskId))) {
    throw new Error('The response did not match the original ACE Music task');
  }
  const trace = text(row.trace_id);
  const responseTrace = text(payload.trace_id);
  if (trace && responseTrace && trace !== responseTrace) {
    throw new Error('The response did not match the original ACE Music task trace');
  }

  const outerState = state(row);
  const payloadState = state(payload);
  if (outerState === 'submission_unknown') {
    return { task_id: taskId, task_status: 'submission_unknown', audio_urls: [] };
  }
  // Task lookups can include a partial response while the outer task is still running.
  let completedState = '';
  if (terminalStates.has(outerState)) completedState = outerState;
  else if (!pendingStates.has(outerState) && row.finished_at != null) {
    if (terminalStates.has(payloadState)) completedState = payloadState;
    else if (!payloadState && typeof payload.success === 'boolean') completedState = payload.success ? 'succeeded' : 'failed';
  }
  if (!completedState) return { task_id: taskId, task_status: 'pending', audio_urls: [] };
  if (completedState === 'failed') return { task_id: taskId, task_status: 'failed', audio_urls: [] };

  const items = Array.isArray(payload.data) ? payload.data : [];
  const audioUrls = [...new Set(items.flatMap(value => {
    const item = record(value);
    const trackState = item && state(item);
    if (!item || item.error || (trackState && !['succeeded', 'complete', 'completed'].includes(trackState))) return [];
    const url = text(item.audio_url);
    return url.startsWith('https://') ? [url] : [];
  }))];
  const hasLyrics = items.some(value => {
    const lyric = record(value);
    return lyric && !lyric.error && Boolean(text(lyric.text));
  });
  const assetId = availableAsset(payload.data);
  const type = text(row.type) || submittedType;
  const hasResult = type === 'audios' ? audioUrls.length > 0 :
    type === 'lyrics' ? hasLyrics : type === 'assets' ? Boolean(assetId) : audioUrls.length > 0 || hasLyrics || Boolean(assetId);
  if (!hasResult) {
    return { task_id: taskId, task_status: 'failed', audio_urls: [], error_code: 'missing_result' };
  }
  return {
    task_id: taskId,
    task_status: completedState === 'partial_failed' ? 'partial_failed' : 'succeeded',
    audio_urls: audioUrls,
    ...(assetId ? { asset_id: assetId } : {}),
  };
}

export async function invokeTool(token: string, operation: string, values: RecordValue): Promise<ToolResult> {
  const result = await invoke(token, operation, values);
  const output: ToolResult = { result, task_id: text(result.task_id) };
  if (operation === 'retrieve') return { result, ...summarizeTask(result, text(values.task_id)) };
  if (operation === 'batch' || operation === 'history') {
    if (!Array.isArray(result.items)) throw new Error('ACE Music did not return a task list');
    const requested = operation === 'batch' ? parseTaskIds(values.task_ids) : [];
    const requestedKeys = new Set(requested.map(taskKey));
    const returned = new Set<string>();
    const taskResults = result.items.map(value => {
      const item = record(value);
      if (!item) throw new Error('ACE Music returned an invalid task record');
      const summary = summarizeTask(item);
      const key = taskKey(summary.task_id);
      if (returned.has(key) || (operation === 'batch' && !requestedKeys.has(key))) {
        throw new Error('The response did not match the requested original ACE Music tasks');
      }
      returned.add(key);
      return summary;
    });
    const missing = requested.filter(id => !returned.has(taskKey(id)));
    return { ...output, task_results: taskResults, ...(missing.length ? { missing_task_ids: missing } : {}) };
  }
  if (submissions.has(operation)) {
    if (!output.task_id) throw new Error('ACE Music returned no task ID. Check request history before resubmitting');
    return { result, ...summarizeTask(result, '', operation === 'upload_asset' ? 'assets' : 'audios') };
  }
  if (operation === 'lyrics') {
    const current = state(result);
    if (output.task_id && current === 'submission_unknown') {
      return { ...output, task_status: 'submission_unknown', audio_urls: [] };
    }
    if (!pendingStates.has(current) && result.success === true && Array.isArray(result.data) &&
        result.data.some(value => text(record(value)?.text))) {
      return { ...output, task_status: 'succeeded', audio_urls: [] };
    }
    if (output.task_id && (pendingStates.has(current) || (result.success !== false && !current))) {
      return { ...output, task_status: 'pending', audio_urls: [] };
    }
    return { ...output, task_status: 'failed', audio_urls: [] };
  }
  if (operation === 'get_asset') {
    const returnedId = text(record(result.data)?.id);
    const assetId = availableAsset(result.data);
    if (returnedId && taskKey(returnedId) !== taskKey(text(values.id))) {
      throw new Error('The response did not match the requested reference asset');
    }
    if (assetId) return { ...output, asset_id: assetId };
  }
  return output;
}
