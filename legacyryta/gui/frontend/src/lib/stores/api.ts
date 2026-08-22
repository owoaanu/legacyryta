import type { BookAST } from '../types';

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

export async function runAIAssist(action: string, text: string, option: string = ''): Promise<any> {
  const res = await fetch(`${API_BASE}/api/ai/assist`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ action, text, option }),
  });
  if (!res.ok) throw new Error('AI action failed');
  return await res.json();
}
