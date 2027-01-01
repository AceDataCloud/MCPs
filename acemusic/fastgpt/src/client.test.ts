import { readFileSync } from 'node:fs';
import { describe, expect, it, vi } from 'vitest';
import { buildRequest, invoke, invokeTool } from './client.ts';

const cases = JSON.parse(readFileSync(new URL('../test/requests.json', import.meta.url), 'utf8'));
describe('ACE Music operations', () => {
  for (const name of Object.keys(cases)) {
    it('serializes ' + name, () => {
      const [values, [endpoint, body]] = cases[name];
      expect(buildRequest(name, values)).toEqual({ endpoint, body });
    });
  }
  it('preserves the original task and partial completion', async () => {
    const result = { id: 't1', response: { status: 'partial_failed', data: [{ audio_url: 'https://example.com/a.mp3' }] } };
    const send = vi.spyOn(globalThis, 'fetch').mockResolvedValue(Response.json(result));
    try {
      expect(await invoke('fixture', 'retrieve', { task_id: 't1' })).toEqual(result);
      expect(send).toHaveBeenCalledTimes(1);
      expect(JSON.parse(String(send.mock.calls[0][1]?.body))).toEqual({ action: 'retrieve', id: 't1' });
    } finally { send.mockRestore(); }
  });
});

describe('FastGPT task outputs', () => {
  const playUrl='https://example.com/final.mp3';
  const fakeTrack={id:'track-1',state:'succeeded',audio_url:playUrl};
  const retrieve = async (result: Record<string, unknown>, id='task-1') => {
    const send=vi.spyOn(globalThis,'fetch').mockResolvedValueOnce(Response.json(result));
    try { return await invokeTool('fixture','retrieve',{task_id:id}); } finally { send.mockRestore(); }
  };

  it('preserves the original response and distinguishes pending and submission uncertainty', async () => {
    const original={id:'task-1',type:'audios',state:'processing',
      response:{task_id:'task-1',success:false,data:[fakeTrack]}};
    expect(await retrieve(original)).toEqual({
      result:original,task_id:'task-1',task_status:'pending',audio_urls:[],
    });
    expect(await retrieve({...original,state:'submission_unknown'})).toMatchObject({
      task_status:'submission_unknown',task_id:'task-1',audio_urls:[],
    });
    expect(await retrieve({...original,state:'storing'})).toMatchObject({task_status:'pending',audio_urls:[]});
  });

  it('returns only playable tracks from partial_failed and successful audio tasks', async () => {
    const original={id:'task-1',type:'audios',state:'partial_failed',finished_at:2,
      response:{task_id:'task-1',status:'partial_failed',success:false,
        data:[fakeTrack,{state:'failed',audio_url:'https://example.com/preview.mp3'}]}};
    expect(await retrieve(original)).toMatchObject({
      result:original,task_status:'partial_failed',task_id:'task-1',audio_urls:[playUrl],
    });
    expect(await retrieve({...original,state:'succeeded'})).toMatchObject({task_status:'succeeded',audio_urls:[playUrl]});
  });

  it('reports no playable result for a finished task with cover art only', async () => {
    const row={id:'task-1',type:'audios',state:'succeeded',
      response:{task_id:'task-1',success:true,data:[{id:'asset',image_url:'https://example.com/cover.png'}]}};
    expect(await retrieve(row)).toMatchObject({task_status:'failed',error_code:'missing_result',audio_urls:[]});
  });

  it('accepts completed lyrics and reference assets without audio', async () => {
    const row={id:'task-1',state:'succeeded',finished_at:2};
    expect(await retrieve({...row,type:'lyrics',response:{task_id:'task-1',data:[{title:'Dawn',text:'First light'}]}}))
      .toMatchObject({task_status:'succeeded',audio_urls:[]});
    expect(await retrieve({...row,type:'assets',response:{task_id:'task-1',data:{id:'asset-1',type:'midi',status:'available'}}}))
      .toMatchObject({task_status:'succeeded',asset_id:'asset-1',audio_urls:[]});
  });

  it('distinguishes a missing task from a foreign result or conflicting trace', async () => {
    expect(await retrieve({})).toMatchObject({task_id:'task-1',task_status:'not_found'});
    await expect(retrieve({id:'another-task',state:'succeeded'})).rejects.toThrow('original ACE Music task');
    await expect(retrieve({id:'task-1',response:{task_id:'another-task'}})).rejects.toThrow('original ACE Music task');
    await expect(retrieve({id:'task-1',trace_id:'a',response:{task_id:'task-1',trace_id:'b'}}))
      .rejects.toThrow('original ACE Music task trace');
  });

  it('rejects ambiguous submission receipts while preserving the one original accepted ID', async () => {
    const send=vi.spyOn(globalThis,'fetch')
      .mockResolvedValueOnce(Response.json({success:true}))
      .mockResolvedValueOnce(Response.json({task_id:'original-task'}));
    try {
      await expect(invokeTool('fixture','generate',{prompt:'One short song'})).rejects.toThrow('no task ID');
      expect(await invokeTool('fixture','generate',{prompt:'Another explicit song'})).toMatchObject({
        task_id:'original-task',task_status:'pending',audio_urls:[],
      });
      expect(send).toHaveBeenCalledTimes(2);
    } finally {send.mockRestore();}
  });

  it('keeps each batch result and reports exact IDs omitted by the API', async () => {
    const item={id:'task-1',type:'audios',status:'succeeded',response:{task_id:'task-1',data:[fakeTrack]}};
    const send=vi.spyOn(globalThis,'fetch').mockResolvedValueOnce(Response.json({items:[item],count:1}))
      .mockResolvedValueOnce(Response.json({items:[{...item,id:'foreign',response:{task_id:'foreign'}}],count:1}));
    try {
      expect(await invokeTool('fixture','batch',{task_ids:'task-1\nmissing'})).toMatchObject({
        task_results:[{task_id:'task-1',task_status:'succeeded',audio_urls:[playUrl]}],
        missing_task_ids:['missing'],
      });
      await expect(invokeTool('fixture','batch',{task_ids:'task-1'})).rejects.toThrow('requested original ACE Music tasks');
      await expect(invokeTool('fixture','batch',{task_ids:'task-1\ntask-1'})).rejects.toThrow('unique');
      expect(send).toHaveBeenCalledTimes(2);
    } finally {send.mockRestore();}
  });
});

it('history forwards the published type and creation bounds', () => {
  expect(buildRequest('history',{type:'lyrics',page:2,page_size:10,created_at_min:0,created_at_max:12.5}))
    .toEqual({endpoint:'tasks',body:{action:'list',type:'lyrics',page:2,page_size:10,created_at_min:0,created_at_max:12.5}});
  expect(()=>buildRequest('history',{type:'assets'})).toThrow('audios or lyrics');
  expect(()=>buildRequest('history',{created_at_min:12,created_at_max:6})).toThrow('minimum must not exceed');
  expect(()=>buildRequest('history',{page:102,page_size:100})).toThrow('offset');
});

it('continues history with an opaque cursor, without legacy page fields', () => {
  expect(buildRequest('history', {cursor:'older', page_size:5, type:'lyrics'}).body)
    .toEqual({action:'list', cursor:'older', limit:5, type:'lyrics'});
  expect(()=>buildRequest('history', {cursor:'older', page:2})).toThrow('cursor or page');
});
