import { afterEach, expect, test, vi } from 'vitest';
import plugin from '../index.ts';

afterEach(() => vi.unstubAllGlobals());

test('host invocation applies defaults before sending and normalizing the response', async () => {
  const fetch = vi.fn().mockResolvedValue(Response.json({
    organic: Array.from({ length: 5 }, (_, i) => ({ title: `Result ${i}` }))
  }));
  vi.stubGlobal('fetch', fetch);
  const tool = plugin.getToolHandler();
  const context = { secrets: { apiKey: 'fixture-key' } } as Parameters<typeof tool.handler>[1];

  // FastGPT can invoke the handler without first applying schema defaults.
  const result = await tool.handler({ query: '  FastGPT  ' } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    query: 'FastGPT', type: 'search', number: 3, page: 1
  });
  expect(result).toMatchObject({ query: 'FastGPT', searchType: 'search', returnedCount: 5 });
  expect(result.items).toHaveLength(3);
});

test('host invocation forwards explicit link resolution', async () => {
  const fetch = vi.fn().mockResolvedValue(Response.json({ organic: [] }));
  vi.stubGlobal('fetch', fetch);
  const tool = plugin.getToolHandler();
  const context = { secrets: { apiKey: 'fixture-key' } } as Parameters<typeof tool.handler>[1];

  await tool.handler({ query: 'tomllib', resolveLinks: true } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    query: 'tomllib', type: 'search', number: 3, page: 1, resolve_links: true
  });
});

test('host invocation preserves explicit search options', async () => {
  const fetch = vi.fn().mockResolvedValue(Response.json({
    images: [{ title: 'First' }, { title: 'Second' }]
  }));
  vi.stubGlobal('fetch', fetch);
  const tool = plugin.getToolHandler();
  const context = { secrets: { apiKey: 'fixture-key' } } as Parameters<typeof tool.handler>[1];

  const result = await tool.handler({
    query: 'photos', searchType: 'images', number: 1, page: 2, country: 'us', imageSize: 'large'
  } as never, context);
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    query: 'photos', type: 'images', number: 1, page: 2, country: 'us', image_size: 'large'
  });
  expect(result).toMatchObject({ searchType: 'images', returnedCount: 2 });
  expect(result.items).toHaveLength(1);
});

test.each([
  { query: '   ' },
  { query: 'test', searchType: 'unknown' },
  { query: 'test', number: 0 },
  { query: 'test', number: 1.5 },
  { query: 'test', page: 101 },
  { query: 'test', resolveLinks: 'true' },
  { query: 'test', resolveLinks: 1 },
  { query: 'test', resolveLinks: null }
])('host invocation rejects invalid input before sending: %o', async (input) => {
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  const tool = plugin.getToolHandler();
  const context = { secrets: { apiKey: 'fixture-key' } } as Parameters<typeof tool.handler>[1];
  await expect(tool.handler(input as never, context)).rejects.toThrow();
  expect(fetch).not.toHaveBeenCalled();
});

test('cleared optional locale fields are omitted from the request', async () => {
  const fetch = vi.fn().mockResolvedValue(Response.json({organic:[]}));
  vi.stubGlobal('fetch',fetch);
  const tool=plugin.getToolHandler();
  const context={secrets:{apiKey:'fixture-key'}} as Parameters<typeof tool.handler>[1];
  await tool.handler({query:'Test',country:' ',language:''} as never,context);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({query:'Test',type:'search',number:3,page:1});
});
