import type { BookAST, ReadingAnalytics, CoverDimensions, CoverConfig, DistributionAuditReport, CompileSaveResponse } from '../types';

const API_BASE = '';

export async function fetchAutosave(): Promise<BookAST | null> {
  try {
    const res = await fetch(`${API_BASE}/api/project/autosave`);
    if (!res.ok) return null;
    return await res.json();
  } catch (err) {
    console.error('Failed to fetch autosave:', err);
    return null;
  }
}

export async function saveAutosave(ast: BookAST): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/api/project/autosave`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(ast),
    });
    return res.ok;
  } catch (err) {
    console.error('Failed to save autosave:', err);
    return false;
  }
}

export async function fetchTypstPreview(ast: BookAST, target: 'print' | 'ecopy' | 'epub' = 'ecopy'): Promise<string[]> {
  try {
    const res = await fetch(`${API_BASE}/api/preview/typst?target=${target}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(ast),
    });
    if (!res.ok) return [];
    const data = await res.json();
    return data.pages || [];
  } catch (err) {
    console.error('Failed to fetch Typst preview:', err);
    return [];
  }
}

export async function fetchPresets(): Promise<Record<string, any>> {

  try {
    const res = await fetch(`${API_BASE}/api/presets`);
    if (!res.ok) return {};
    return await res.json();
  } catch (err) {
    console.error('Failed to fetch presets:', err);
    return {};
  }
}

export async function saveCustomPresets(presets: Record<string, any>): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/api/presets`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(presets),
    });
    return res.ok;
  } catch (err) {
    console.error('Failed to save presets:', err);
    return false;
  }
}

export async function fetchFonts(): Promise<string[]> {
  try {
    const res = await fetch(`${API_BASE}/api/fonts`);
    if (!res.ok) return [];
    const data = await res.json();
    return data.fonts || [];
  } catch (err) {
    console.error('Failed to fetch fonts:', err);
    return [];
  }
}

export async function parseManuscriptFile(file: File): Promise<BookAST> {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(`${API_BASE}/api/parse`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Parse failed' }));
    throw new Error(err.detail || 'Failed to parse manuscript');
  }
  return await res.json();
}

export async function compileBook(ast: BookAST, target: 'print' | 'ecopy' | 'epub' = 'print'): Promise<Blob> {
  const res = await fetch(`${API_BASE}/api/compile?target=${target}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(ast),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Compilation failed' }));
    throw new Error(err.detail || 'Compilation failed');
  }
  return await res.blob();
}

export async function compileAndSaveBook(
  ast: BookAST,
  target: 'print' | 'ecopy' | 'epub' = 'print',
  customFilename?: string
): Promise<CompileSaveResponse> {
  const url = `${API_BASE}/api/compile/save?target=${target}${customFilename ? `&filename=${encodeURIComponent(customFilename)}` : ''}`;
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(ast),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Compilation & save failed' }));
    throw new Error(err.detail || 'Compilation & save failed');
  }
  return await res.json();
}

export async function openSystemFile(filepath: string): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/api/system/open-file`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ filepath }),
    });
    return res.ok;
  } catch (err) {
    console.error('Failed to open system file:', err);
    return false;
  }
}

export async function showInFolder(filepath: string): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/api/system/show-in-folder`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ filepath }),
    });
    return res.ok;
  } catch (err) {
    console.error('Failed to show file in folder:', err);
    return false;
  }
}

export async function exportProject(ast: BookAST): Promise<Blob> {
  const res = await fetch(`${API_BASE}/api/project/export`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(ast),
  });
  if (!res.ok) throw new Error('Failed to export project');
  return await res.blob();
}

export async function importProject(file: File): Promise<BookAST> {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(`${API_BASE}/api/project/import`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Import failed' }));
    throw new Error(err.detail || 'Failed to import project');
  }
  return await res.json();
}

export async function runPreflight(ast: BookAST): Promise<any> {
  const res = await fetch(`${API_BASE}/api/preflight`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(ast),
  });
  if (!res.ok) throw new Error('Preflight audit failed');
  return await res.json();
}

export async function listSnapshots(): Promise<any[]> {
  try {
    const res = await fetch(`${API_BASE}/api/versioning/snapshots`);
    if (!res.ok) return [];
    const data = await res.json();
    return data.snapshots || [];
  } catch (err) {
    console.error('Failed to list snapshots:', err);
    return [];
  }
}

export async function createSnapshot(ast: BookAST, label?: string): Promise<any> {
  const res = await fetch(`${API_BASE}/api/versioning/snapshots`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ast, label }),
  });
  if (!res.ok) throw new Error('Failed to create snapshot');
  return await res.json();
}

export async function deleteSnapshot(snapId: string): Promise<boolean> {
  const res = await fetch(`${API_BASE}/api/versioning/snapshots/${snapId}`, {
    method: 'DELETE',
  });
  return res.ok;
}

export async function compareSnapshots(snapIdA: string, snapIdB: string): Promise<any> {
  const res = await fetch(`${API_BASE}/api/versioning/compare`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ snap_id_a: snapIdA, snap_id_b: snapIdB }),
  });
  if (!res.ok) throw new Error('Comparison failed');
  return await res.json();
}

export async function runAIAssist(
  action: string,
  text: string,
  option: string = '',
  storyBible?: any
): Promise<any> {
  const res = await fetch(`${API_BASE}/api/ai/assist`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ action, text, option, story_bible: storyBible }),
  });
  if (!res.ok) throw new Error('AI action failed');
  return await res.json();
}

export async function generateAIOutline(
  premise: string,
  genre: string = 'Fiction',
  chapterCount: number = 5,
  storyBible?: any
): Promise<any> {
  const res = await fetch(`${API_BASE}/api/ai/outline`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      premise,
      genre,
      chapter_count: chapterCount,
      story_bible: storyBible,
    }),
  });
  if (!res.ok) throw new Error('Failed to generate chapter outline');
  return await res.json();
}

export async function calculatePrintCost(params: {
  pageCount: number;
  retailPrice?: number;
  paperType?: string;
  binding?: string;
  interiorType?: string;
  currency?: string;
}): Promise<any> {
  const res = await fetch(`${API_BASE}/api/calculator/print-cost`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      page_count: params.pageCount,
      retail_price: params.retailPrice,
      paper_type: params.paperType || 'white',
      binding: params.binding || 'paperback',
      interior_type: params.interiorType || 'black_white',
      currency: params.currency || 'USD',
    }),
  });
  if (!res.ok) throw new Error('Failed to calculate print cost');
  return await res.json();
}

export async function polishTypographyApi(ast: BookAST): Promise<BookAST> {
  const res = await fetch(`${API_BASE}/api/ast/polish-typography`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(ast),
  });
  if (!res.ok) throw new Error('Failed to polish typography');
  const data = await res.json();
  return data.ast;
}

export async function auditHouseStyle(ast: BookAST): Promise<any> {
  const res = await fetch(`${API_BASE}/api/preflight/house-style`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(ast),
  });
  if (!res.ok) throw new Error('House style audit failed');
  return await res.json();
}

export async function unifyHouseStyle(
  ast: BookAST,
  targetTerm: string,
  replacementTerm: string
): Promise<{ ast: BookAST; count: number }> {
  const res = await fetch(`${API_BASE}/api/preflight/house-style/unify`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      ast,
      target_term: targetTerm,
      replacement_term: replacementTerm,
    }),
  });
  if (!res.ok) throw new Error('Failed to unify house style term');
  return await res.json();
}

export async function exportPresetApi(name: string): Promise<any> {
  const res = await fetch(`${API_BASE}/api/presets/export/${encodeURIComponent(name)}`);
  if (!res.ok) throw new Error('Failed to export preset');
  return await res.json();
}

export async function importPresetApi(name: string, style: any): Promise<any> {
  const res = await fetch(`${API_BASE}/api/presets/import`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ preset_name: name, style }),
  });
  if (!res.ok) throw new Error('Failed to import preset');
  return await res.json();
}

export async function exportSeriesBibleApi(ast: BookAST): Promise<any> {
  const res = await fetch(`${API_BASE}/api/series/export-bible`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(ast),
  });
  if (!res.ok) throw new Error('Failed to export series bible');
  return await res.json();
}

export async function importSeriesBibleApi(ast: BookAST, storyBibleData: any): Promise<any> {
  const res = await fetch(`${API_BASE}/api/series/import-bible`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ast, story_bible_data: storyBibleData }),
  });
  if (!res.ok) throw new Error('Failed to import series bible');
  return await res.json();
}

export async function fetchReadingAnalytics(ast: BookAST): Promise<ReadingAnalytics> {
  const res = await fetch(`${API_BASE}/api/analytics/reading-stats`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(ast),
  });
  if (!res.ok) throw new Error('Failed to fetch reading analytics');
  return await res.json();
}

// Phase 5 API Functions: Wrap Cover Studio & POD Distribution Packaging

export async function fetchCoverDimensions(options: {
  trim_size: string;
  page_count: number;
  paper_type: string;
  binding: string;
  bleed?: number;
}): Promise<CoverDimensions> {
  const res = await fetch(`${API_BASE}/api/cover/calculate-dimensions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(options),
  });
  if (!res.ok) throw new Error('Failed to calculate cover dimensions');
  return await res.json();
}

export async function fetchBarcodeSvg(isbn: string, priceCode?: string): Promise<{ svg: string; isbn: string }> {
  const res = await fetch(`${API_BASE}/api/cover/generate-barcode`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ isbn, price_code: priceCode }),
  });
  if (!res.ok) throw new Error('Failed to generate ISBN barcode');
  return await res.json();
}

export async function compileWrapCover(coverConfig: CoverConfig): Promise<Blob> {
  const res = await fetch(`${API_BASE}/api/cover/compile-wrap`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(coverConfig),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Cover compilation failed' }));
    throw new Error(err.detail || 'Cover compilation failed');
  }
  return await res.blob();
}

export async function auditDistributionReadiness(
  ast: BookAST,
  targetPlatform: string = 'kdp'
): Promise<DistributionAuditReport> {
  const res = await fetch(`${API_BASE}/api/distribution/audit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ast, target_platform: targetPlatform }),
  });
  if (!res.ok) throw new Error('Failed to run preflight distribution audit');
  return await res.json();
}

export async function downloadDistributionPackage(
  ast: BookAST,
  coverConfig?: any,
  targetPlatform: string = 'kdp'
): Promise<Blob> {
  const res = await fetch(`${API_BASE}/api/distribution/package`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      ast,
      cover_config: coverConfig,
      target_platform: targetPlatform,
    }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Package generation failed' }));
    throw new Error(err.detail || 'Package generation failed');
  }
  return await res.blob();
}


