<script lang="ts">
  import { uiStore } from '../../stores/uiStore.svelte';

  let activeTab = $state<'overview' | 'markdown' | 'word'>('overview');
</script>

{#if uiStore.activeModal === 'guide'}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content guide-modal" onclick={(e) => e.stopPropagation()}>
      <div class="modal-header">
        <div style="display:flex; align-items:center; gap:8px;">
          <i class="ti ti-help-circle" style="color:var(--accent); font-size:1.3rem;"></i>
          <h3 style="font-size:1.1rem; font-weight:700;">Manuscript Formatting Guide</h3>
        </div>
        <button class="btn-icon" onclick={() => uiStore.closeModal()} title="Close">
          <i class="ti ti-x"></i>
        </button>
      </div>

      <!-- Tab Navigation -->
      <div class="guide-tabs">
        <button
          class="guide-tab-btn {activeTab === 'overview' ? 'active' : ''}"
          onclick={() => activeTab = 'overview'}
        >
          Overview
        </button>
        <button
          class="guide-tab-btn {activeTab === 'markdown' ? 'active' : ''}"
          onclick={() => activeTab = 'markdown'}
        >
          Markdown (.md)
        </button>
        <button
          class="guide-tab-btn {activeTab === 'word' ? 'active' : ''}"
          onclick={() => activeTab = 'word'}
        >
          Word (.docx)
        </button>
      </div>

      <!-- Tab Contents -->
      <div class="guide-body">
        {#if activeTab === 'overview'}
          <div class="guide-pane">
            <p>
              LegacyRyta Studio enables authors and publishers to import complete book manuscripts and compile them into stunning, professional-grade PDFs (Print & E-Copy) and EPUBs.
            </p>

            <div class="tip-box">
              <strong>💡 Pro Tip:</strong> Structuring your manuscript using the guidelines in this guide will automatically split your text into chapters, apply design preset styles, import editor comments, and preserve table layouts, quotes, lists, and callouts!
            </div>

            <h4 style="font-size:0.95rem; font-weight:700; color:var(--text-main); margin-top:16px;">Supported Formats</h4>
            <ul style="padding-left:20px; display:flex; flex-direction:column; gap:6px;">
              <li><strong>Markdown (<code>.md</code> / <code>.markdown</code>)</strong>: Ideal for clean, layout-decoupled prose with YAML frontmatter.</li>
              <li><strong>Microsoft Word (<code>.docx</code>)</strong>: Popular for collaborative writing. Supports native Word Heading styles, metadata tables, and review comments.</li>
            </ul>

            <h4 style="font-size:0.95rem; font-weight:700; color:var(--text-main); margin-top:20px;">Download Starter Templates</h4>
            <p style="font-size:0.82rem; color:var(--text-muted);">
              We recommend starting with our pre-formatted templates to ensure the best import compatibility:
            </p>

            <div style="display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-top:12px;">
              <a href="/static/templates/sample_template.md" download class="btn btn-secondary template-btn">
                <i class="ti ti-markdown"></i>
                <span>Download Markdown Template</span>
              </a>
              <a href="/static/templates/sample_template.docx" download class="btn btn-secondary template-btn">
                <i class="ti ti-file-text"></i>
                <span>Download Word (.docx) Template</span>
              </a>
            </div>
          </div>

        {:else if activeTab === 'markdown'}
          <div class="guide-pane">
            <h4 style="font-size:0.95rem; font-weight:700; color:var(--text-main);">YAML Front Matter (Settings)</h4>
            <p style="font-size:0.82rem; color:var(--text-muted);">
              Put a YAML block at the absolute top of your Markdown file to automatically configure your book:
            </p>
            <pre class="code-example"><code>---
title: The Chronicles of LegacyRyta
subtitle: Volume One: The Awakening
author: Jane Doe
publisher: Legacy Publishing House
preset: modern
font_body: Lora
font_headings: Montserrat
paper_size: 6x9
margin_top: 0.8
---</code></pre>

            <h4 style="font-size:0.95rem; font-weight:700; color:var(--text-main); margin-top:18px;">Structural Markdown Elements</h4>
            <table class="guide-table">
              <thead>
                <tr>
                  <th style="width:130px;">Element</th>
                  <th>Markdown Syntax</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>Chapter Title</strong></td>
                  <td><code># Chapter Title</code></td>
                </tr>
                <tr>
                  <td><strong>Subheadings</strong></td>
                  <td><code>## Section Title</code> or <code>### Subsection</code></td>
                </tr>
                <tr>
                  <td><strong>Blockquotes</strong></td>
                  <td><code>&gt; "Quote text here..." — Author</code></td>
                </tr>
                <tr>
                  <td><strong>Lists</strong></td>
                  <td><code>- Bullet Item</code> or <code>1. Numbered Item</code></td>
                </tr>
                <tr>
                  <td><strong>Callout Boxes</strong></td>
                  <td>
                    <code>::: callout-note Title</code><br />
                    <code>Callout body text goes here...</code><br />
                    <code>:::</code>
                    <div style="font-size:0.75rem; color:var(--text-muted); margin-top:3px;">
                      Types: note, tip, warning, caution, danger, info
                    </div>
                  </td>
                </tr>
                <tr>
                  <td><strong>Scene Breaks</strong></td>
                  <td><code>***</code> or <code>* * *</code> or <code>⁂</code></td>
                </tr>
                <tr>
                  <td><strong>Comments</strong></td>
                  <td><code>&lt;!-- Editorial Comment --&gt;</code></td>
                </tr>
              </tbody>
            </table>
          </div>

        {:else if activeTab === 'word'}
          <div class="guide-pane">
            <h4 style="font-size:0.95rem; font-weight:700; color:var(--text-main);">Document Metadata Table</h4>
            <p style="font-size:0.82rem; color:var(--text-muted);">
              Add a 2-column key-value table at the very top of your Word document to configure settings:
            </p>

            <table class="guide-table" style="margin-bottom:16px;">
              <tbody>
                <tr><td style="width:130px; font-weight:700; color:var(--accent);">title</td><td>The Chronicles of LegacyRyta</td></tr>
                <tr><td style="font-weight:700; color:var(--accent);">author</td><td>Jane Doe</td></tr>
                <tr><td style="font-weight:700; color:var(--accent);">preset</td><td>classic</td></tr>
                <tr><td style="font-weight:700; color:var(--accent);">paper_size</td><td>6x9</td></tr>
              </tbody>
            </table>

            <h4 style="font-size:0.95rem; font-weight:700; color:var(--text-main);">Native Word Styles & Formatting</h4>
            <ul style="padding-left:20px; display:flex; flex-direction:column; gap:8px;">
              <li><strong>Chapters (Heading 1)</strong>: Apply the Word <strong>Heading 1</strong> style to create chapters.</li>
              <li><strong>Chapter Subtitles (Subtitle)</strong>: Apply the <strong>Subtitle</strong> style directly beneath Heading 1.</li>
              <li><strong>Subheadings (Heading 2, 3, 4)</strong>: Use standard Word Heading 2/3 styles for subsections.</li>
              <li><strong>Quotes</strong>: Use paragraph styles containing the word <em>Quote</em> or prefix lines with <code>&gt;</code>.</li>
              <li><strong>Callouts</strong>: Use triple colons <code>::: callout-tip Tip Title</code> in standard text.</li>
              <li><strong>Review Comments</strong>: Word comments (<em>Review &gt; New Comment</em>) are imported directly into the editor as comment blocks.</li>
            </ul>
          </div>
        {/if}
      </div>

      <div class="modal-footer" style="margin-top:auto; padding-top:14px; border-top:1px solid var(--border-color); display:flex; justify-content:flex-end;">
        <button class="btn btn-secondary" onclick={() => uiStore.closeModal()}>
          Close Guide
        </button>
      </div>
    </div>
  </div>
{/if}

<style>
  .guide-modal {
    max-width: 720px;
    width: 90%;
    max-height: 85vh;
    display: flex;
    flex-direction: column;
  }

  .guide-tabs {
    display: flex;
    gap: 6px;
    border-bottom: 1px solid var(--border-color);
    padding-bottom: 10px;
    margin-bottom: 14px;
  }

  .guide-tab-btn {
    flex: 1;
    padding: 7px 12px;
    border-radius: 6px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--text-muted);
    font-size: 0.82rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .guide-tab-btn:hover {
    color: var(--text-main);
    background: var(--card-bg-hover);
  }

  .guide-tab-btn.active {
    background: rgba(197, 160, 89, 0.15);
    color: var(--accent);
    border-color: rgba(197, 160, 89, 0.35);
  }

  .guide-body {
    flex: 1;
    overflow-y: auto;
    padding-right: 4px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .guide-pane {
    display: flex;
    flex-direction: column;
    gap: 12px;
    font-size: 0.85rem;
    line-height: 1.55;
    color: var(--text-muted);
  }

  .tip-box {
    background: rgba(197, 160, 89, 0.08);
    border-left: 4px solid var(--accent);
    padding: 12px 14px;
    border-radius: 0 6px 6px 0;
    font-size: 0.82rem;
    color: var(--text-main);
  }

  .template-btn {
    padding: 10px 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    text-decoration: none;
    font-size: 0.8rem;
    font-weight: 600;
  }

  .code-example {
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid var(--border-color);
    padding: 12px;
    border-radius: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    color: var(--text-main);
    overflow-x: auto;
  }

  .guide-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.82rem;
  }

  .guide-table th,
  .guide-table td {
    padding: 8px 10px;
    border-bottom: 1px solid var(--border-color);
    text-align: left;
  }

  .guide-table th {
    color: var(--text-main);
    font-weight: 600;
    background: rgba(255, 255, 255, 0.02);
  }

  .guide-table code {
    background: rgba(0, 0, 0, 0.3);
    padding: 2px 6px;
    border-radius: 3px;
    font-family: 'JetBrains Mono', monospace;
    color: var(--accent);
    font-size: 0.78rem;
  }
</style>
