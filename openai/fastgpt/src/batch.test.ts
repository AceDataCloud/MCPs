import { afterEach, describe, expect, it, vi } from 'vitest';
import { retrieveTasks } from './client.ts';

afterEach(() => vi.unstubAllGlobals());

const completed = (id: string) => ({
  id,
  finished_at: 1,
  response: { success: true, data: [{ url: `https://example.com/${id}.png` }] }
});

describe('batch task identity and completeness', () => {
  it('does not mark an omitted task as completed or assign its ID by position', async () => {
    const fetchMock = vi.fn().mockResolvedValue(Response.json({ items: [completed('second')] }));
    vi.stubGlobal('fetch', fetchMock);
    const result = await retrieveTasks(['first', 'second'], 'test-key');
    expect(result.status).toBe('pending');
    expect(result.success).toBe(false);
    expect(result.mediaUrls).toEqual([]);
    expect(result.items[0].taskId).toBe('second');
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({
      action: 'retrieve_batch', ids: ['first', 'second']
    });
  });

  it('requires every returned ID to belong to the requested tasks', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(Response.json({
      items: [completed('first'), completed('other')]
    })));
    await expect(retrieveTasks(['first', 'second'], 'test-key')).rejects.toThrow(/requested original tasks/);
  });

  it('does not invent an ID for an unidentified response item', async () => {
    const { id: _id, ...unidentified } = completed('first');
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(Response.json({ items: [unidentified] })));
    await expect(retrieveTasks(['first'], 'test-key')).rejects.toThrow(/requested original tasks/);
  });

  it('accepts complete successful items in a different order', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(Response.json({
      items: [completed('second'), completed('first')]
    })));
    const result = await retrieveTasks(['first', 'second'], 'test-key');
    expect(result.status).toBe('succeeded');
    expect(result.success).toBe(true);
    expect(result.items.map(item => item.taskId)).toEqual(['second', 'first']);
  });

  it('rejects duplicate requested or returned task IDs without exposing unrelated media', async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal('fetch', fetchMock);
    await expect(retrieveTasks(['first', 'first'], 'test-key')).rejects.toThrow(/unique/);
    expect(fetchMock).not.toHaveBeenCalled();
    fetchMock.mockResolvedValue(Response.json({ items: [completed('first'), completed('first')] }));
    await expect(retrieveTasks(['first'], 'test-key')).rejects.toThrow(/requested original tasks/);
  });

  it('keeps a successful item while treating a completed task with no image as failed', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(Response.json({ items: [
      completed('first'), { id: 'second', finished_at: 1, response: { task_id: 'second', success: true, data: [] } }
    ] })));
    const result = await retrieveTasks(['first', 'second'], 'test-key');
    expect(result.status).toBe('failed');
    expect(result.items[0]).toMatchObject({ taskId: 'first', status: 'succeeded', mediaUrls: ['https://example.com/first.png'] });
    expect(result.items[1]).toMatchObject({ taskId: 'second', status: 'failed', success: false, mediaUrls: [], errorCode: 'missing_image' });
  });

  it('preserves a completed Base64 image alongside a URL result', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(Response.json({ items: [
      completed('first'), { id: 'second', finished_at: 1, response: { task_id: 'second', success: true, data: [{ b64_json: 'aW1hZ2U=' }] } }
    ] })));
    const result = await retrieveTasks(['first', 'second'], 'test-key');
    expect(result).toMatchObject({ status: 'succeeded', success: true, mediaUrls: ['https://example.com/first.png'] });
    expect(result.items[1]).toMatchObject({ taskId: 'second', status: 'succeeded', mediaUrls: [], base64Images: ['aW1hZ2U='] });
  });
});
