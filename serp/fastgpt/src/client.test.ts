import { afterEach, expect, test, vi } from 'vitest';
import { googleSearch, normalizeSearch, type SearchInput } from './client.js';

const input: SearchInput = { query: 'FastGPT', searchType: 'search', number: 3, page: 1 };
afterEach(() => vi.unstubAllGlobals());

test('web search maps real organic fields and Credits', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({
    organic: [{ title: 'FastGPT Docs', link: 'https://fastgpt.io/docs', snippet: 'Plugin guide' }],
    cost: { amount: 0.009, currency: 'credit' }
  }), { status: 200, headers: { 'x-trace-id': 'trace-1' } }));
  vi.stubGlobal('fetch', fetch);
  const result = await googleSearch(input, 'test-key');
  expect(result.items[0]).toMatchObject({ title: 'FastGPT Docs', url: 'https://fastgpt.io/docs' });
  expect(result.costCredits).toBe(0.009);
  expect(result.traceId).toBe('trace-1');
  expect(fetch).toHaveBeenCalledTimes(1);
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({ query: 'FastGPT', type: 'search', number: 3, page: 1 });
});

test.each(['search', 'images', 'news', 'maps', 'places', 'videos'] as const)(
  'link resolution is opt-in for %s and keeps destination and unresolved links', async (searchType) => {
    const links = [
      'https://docs.python.org/3/library/tomllib.html',
      'https://www.google.com/url?q=https://example.org/unresolved'
    ];
    const responseKey = searchType === 'search' ? 'organic' : searchType;
    const fetch = vi.fn().mockImplementation(async () => Response.json({
      [responseKey]: links.map((link) => ({ title: 'Fixture', link }))
    }));
    vi.stubGlobal('fetch', fetch);
    for (const resolveLinks of [undefined, false, true]) {
      const result = await googleSearch({ ...input, searchType, resolveLinks }, 'fixture-key');
      const body = JSON.parse(fetch.mock.calls.at(-1)![1].body);
      expect(body).toEqual({ query: 'FastGPT', type: searchType, number: 3, page: 1,
        ...(resolveLinks ? { resolve_links: true } : {}) });
      expect(result.items.map((item) => item.url)).toEqual(links);
    }
    expect(fetch).toHaveBeenCalledTimes(3);
  }
);

test('image and place responses keep usable result fields', () => {
  const image = normalizeSearch({ images: [{ title: 'Photo', image_url: 'https://example.com/full.jpg', thumbnail_url: 'https://example.com/thumb.jpg' }] }, { ...input, searchType: 'images' });
  expect(image.items[0]?.imageUrl).toBe('https://example.com/full.jpg');
  const place = normalizeSearch({ places: [{ title: 'Cafe', address: 'Seattle', latitude: 47.6, longitude: -122.3, website: 'https://cafe.example' }] }, { ...input, searchType: 'places' });
  expect(place.items[0]).toMatchObject({ title: 'Cafe', address: 'Seattle', latitude: 47.6, url: 'https://cafe.example' });
});

test('limits displayed items even when Google returns more than requested', () => {
  const result = normalizeSearch({ news: Array.from({ length: 9 }, (_, i) => ({ title: String(i) })) }, { ...input, searchType: 'news' });
  expect(result.returnedCount).toBe(9);
  expect(result.items).toHaveLength(3);
});

test('accepts a genuine empty result list', () => {
  const result = normalizeSearch({ organic: [], cost: { amount: 0.009 } }, input);
  expect(result.items).toEqual([]);
  expect(result.returnedCount).toBe(0);
});

test('rejects filters on incompatible search types before sending', async () => {
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  await expect(googleSearch({ ...input, searchType: 'places', timeRange: 'd' }, 'key')).rejects.toThrow('Time range');
  await expect(googleSearch({ ...input, imageSize: 'large' }, 'key')).rejects.toThrow('Image size');
  await expect(googleSearch({ ...input, timeRange: 'invalid' }, 'key')).rejects.toThrow('Unsupported time range');
  await expect(googleSearch({ ...input, searchType: 'images', imageSize: 'invalid' }, 'key')).rejects.toThrow('Unsupported image size');
  expect(fetch).not.toHaveBeenCalled();
});

test('HTTP errors never reflect provider body or API key', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(
    JSON.stringify({ error: { message: 'private secret' } }), { status: 403 }
  )));
  await expect(googleSearch(input, 'test-private-key')).rejects.toThrow('HTTP 403');
});

test('Maps uses its own list and keeps the previous Places fallback', () => {
  const maps = {...input,searchType:'maps' as const};
  const map = {title:'Map row',link:'https://example.com/map',latitude:47.6,longitude:-122.3,position:1};
  const place = {title:'Place row',website:'https://example.com/place'};
  expect(normalizeSearch({maps:[map],places:[place]},maps).items).toMatchObject([
    {title:'Map row',url:'https://example.com/map',latitude:47.6,longitude:-122.3,position:1},
  ]);
  expect(normalizeSearch({maps:[],places:[place]},maps).items).toEqual([]);
  expect(normalizeSearch({places:[place]},maps).items).toMatchObject([{title:'Place row'}]);
  expect(normalizeSearch({maps:[map],places:[place]},{...input,searchType:'places'}).items)
    .toMatchObject([{title:'Place row'}]);
});

test('image, news and video retain the type-specific fields', () => {
  expect(normalizeSearch({images:[{title:'Photo',image_url:'https://example.com/full.png',
    thumbnail_url:'https://example.com/thumb.jpg',image_width:2400,image_height:1600,position:1}]},
    {...input,searchType:'images'}).items[0]).toMatchObject({
      imageUrl:'https://example.com/full.png',thumbnailUrl:'https://example.com/thumb.jpg',
      imageWidth:2400,imageHeight:1600,position:1,
    });
  expect(normalizeSearch({news:[{title:'Headline',date:'2 hours ago'}]},{...input,searchType:'news'}).items[0])
    .toMatchObject({date:'2 hours ago'});
  expect(normalizeSearch({videos:[{title:'Clip',duration:'13:04'}]},{...input,searchType:'videos'}).items[0])
    .toMatchObject({duration:'13:04'});
});

test('a direct answer is usable when web search has no organic list', () => {
  const result = normalizeSearch({
    answer_box:{ title:'Test answer', answer:'42',link:'https://example.com/answer' },
    knowledge_graph:{ title:'Test entity',description:'Context',description_link:'https://example.com/description' },
    related_searches:[{query:'similar'},{query:''}],
  },input);
  expect(result).toMatchObject({
    items:[],returnedCount:0,
    answerBox:{title:'Test answer',answer:'42',url:'https://example.com/answer'},
    knowledgeGraph:{title:'Test entity',description:'Context',url:'https://example.com/description'},
    relatedSearches:['similar'],
  });
  expect(()=>normalizeSearch({organic:{},answer_box:{answer:'42'}},input)).toThrow('unexpected result shape');
  expect(()=>normalizeSearch({},input)).toThrow('unexpected result shape');
});
