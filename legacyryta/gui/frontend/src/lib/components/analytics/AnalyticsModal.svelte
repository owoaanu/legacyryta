<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { fetchReadingAnalytics } from '../../stores/api';
  import type { ReadingAnalytics } from '../../types';

  let loading = $state(false);
  let data = $state<ReadingAnalytics | null>(null);

  async function loadAnalytics(silent = false) {
    loading = true;
    try {
      data = await fetchReadingAnalytics(astStore.ast);
      if (!silent) {
        uiStore.showToast('Analytics refreshed', 'success');
      }
    } catch (err: any) {
      uiStore.showToast(err.message || 'Failed to load reading analytics', 'error');
    } finally {
      loading = false;
    }
  }

  $effect(() => {
    if (uiStore.activeModal === 'analytics') {
      loadAnalytics(true);
    }
  });

  function getScoreColor(score: number): string {
    if (score >= 80) return 'var(--success, #10b981)';
    if (score >= 60) return 'var(--accent, #6366f1)';
    if (score >= 50) return '#f59e0b';
    return 'var(--danger, #ef4444)';
  }
</script>

{#if uiStore.activeModal === 'analytics'}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content analytics-modal" onclick={(e) => e.stopPropagation()}>
      <div class="modal-header">
        <div style="display:flex; align-items:center; gap:8px;">
          <i class="ti ti-chart-dots" style="color:var(--accent); font-size:1.25rem;"></i>
          <span style="font-weight:700;">Manuscript Reading Statistics & Analytics</span>
        </div>
        <div style="display:flex; align-items:center; gap:8px;">
          <button class="btn btn-secondary btn-xs" onclick={() => loadAnalytics()} disabled={loading}>
            <i class="ti ti-refresh {loading ? 'ti-spin' : ''}"></i> Refresh
          </button>
          <button class="btn-icon" onclick={() => uiStore.closeModal()}>✕</button>
        </div>
      </div>

      <div class="modal-body">
        {#if loading && !data}
          <div style="text-align:center; padding:50px 20px; color:var(--text-muted);">
            <i class="ti ti-loader-2 ti-spin" style="font-size:2.2rem; margin-bottom:12px; display:inline-block;"></i>
            <div>Analyzing manuscript prose, readability, vocabulary, and dialogue pacing...</div>
          </div>
        {:else if data}
          <!-- High-Level Metric Tiles -->
          <div class="analytics-grid">
            <div class="stat-card">
              <div class="stat-icon"><i class="ti ti-typography"></i></div>
              <div>
                <div class="stat-value">{data.total_words.toLocaleString()}</div>
                <div class="stat-label">Total Words</div>
                <div class="stat-sub">{data.total_paragraphs} paragraphs · {data.total_sentences} sentences</div>
              </div>
            </div>

            <div class="stat-card">
              <div class="stat-icon" style="color:var(--accent);"><i class="ti ti-clock"></i></div>
              <div>
                <div class="stat-value">{data.reading_time.formatted}</div>
                <div class="stat-label">Estimated Silent Read</div>
                <div class="stat-sub">Based on 225 wpm adult reading speed</div>
              </div>
            </div>

            <div class="stat-card">
              <div class="stat-icon" style="color:#f59e0b;"><i class="ti ti-headphones"></i></div>
              <div>
                <div class="stat-value">{data.reading_time.slow_audiobook_formatted}</div>
                <div class="stat-label">Audiobook Narration</div>
                <div class="stat-sub">Paced at 150 wpm spoken tempo</div>
              </div>
            </div>

            <div class="stat-card">
              <div class="stat-icon" style="color:var(--success);"><i class="ti ti-vocabulary"></i></div>
              <div>
                <div class="stat-value">{data.vocabulary.lexical_diversity_percent}%</div>
                <div class="stat-label">Vocabulary Richness</div>
                <div class="stat-sub">{data.vocabulary.unique_words.toLocaleString()} unique words (TTR: {data.vocabulary.type_token_ratio})</div>
              </div>
            </div>
          </div>

          <!-- Readability & Audience Dial -->
          <div class="readability-banner">
            <div class="readability-score-box">
              <div class="score-circle" style:border-color={getScoreColor(data.readability.flesch_reading_ease)}>
                <span class="score-num" style:color={getScoreColor(data.readability.flesch_reading_ease)}>
                  {data.readability.flesch_reading_ease}
                </span>
                <span class="score-caption">Ease</span>
              </div>
            </div>

            <div class="readability-details">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:4px;">
                <span class="ease-badge" style:background="{getScoreColor(data.readability.flesch_reading_ease)}22" style:color={getScoreColor(data.readability.flesch_reading_ease)}>
                  {data.readability.reading_level_label}
                </span>
                <span class="grade-badge">
                  US Grade Level: {data.readability.flesch_kincaid_grade}
                </span>
              </div>
              <h4 style="margin:0 0 4px; font-size:0.92rem; font-weight:700; color:var(--text-main);">
                Target Audience: {data.readability.target_audience}
              </h4>
              <p style="margin:0; font-size:0.75rem; color:var(--text-muted); line-height:1.4;">
                Flesch Reading Ease scores from 60 to 70 represent standard commercial and popular fiction readability.
              </p>
            </div>
          </div>

          <!-- Dialogue vs. Narrative Ratio Bar -->
          <div class="balance-card">
            <div class="balance-header">
              <div style="display:flex; align-items:center; gap:6px;">
                <i class="ti ti-messages" style="color:var(--accent);"></i>
                <span style="font-weight:700; font-size:0.82rem; text-transform:uppercase; letter-spacing:0.5px;">
                  Dialogue vs. Narrative Balance
                </span>
              </div>
              <div style="font-size:0.75rem; color:var(--text-muted);">
                {data.dialogue_narrative.dialogue_percent}% Dialogue · {data.dialogue_narrative.narrative_percent}% Narrative
              </div>
            </div>

            <div class="progress-track">
              <div
                class="progress-seg dialogue-seg"
                style:width="{data.dialogue_narrative.dialogue_percent}%"
                title="Dialogue: {data.dialogue_narrative.dialogue_words.toLocaleString()} words ({data.dialogue_narrative.dialogue_percent}%)"
              ></div>
              <div
                class="progress-seg narrative-seg"
                style:width="{data.dialogue_narrative.narrative_percent}%"
                title="Narrative: {data.dialogue_narrative.narrative_words.toLocaleString()} words ({data.dialogue_narrative.narrative_percent}%)"
              ></div>
            </div>

            <div class="balance-legend">
              <span class="legend-item"><span class="legend-dot dialogue-dot"></span> Dialogue: {data.dialogue_narrative.dialogue_words.toLocaleString()} words</span>
              <span class="legend-item"><span class="legend-dot narrative-dot"></span> Narrative Prose: {data.dialogue_narrative.narrative_words.toLocaleString()} words</span>
            </div>
          </div>

          <!-- Per-Chapter Word Progression Table -->
          <div class="chapters-table-wrap">
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:10px;">
              <span style="font-weight:700; font-size:0.82rem; text-transform:uppercase; letter-spacing:0.5px; color:var(--text-main);">
                Chapter Breakdown & Pacing Progression ({data.chapters.length} Chapters)
              </span>
            </div>

            <div class="table-container">
              <table class="analytics-table">
                <thead>
                  <tr>
                    <th>Chapter</th>
                    <th style="text-align:right;">Words</th>
                    <th style="text-align:right;">Est. Read</th>
                    <th style="text-align:center;">Ease Score</th>
                    <th style="text-align:center;">Grade</th>
                    <th style="text-align:right;">Dialogue %</th>
                    <th style="text-align:center;">Action</th>
                  </tr>
                </thead>
                <tbody>
                  {#each data.chapters as ch}
                    <tr>
                      <td class="ch-name-cell">
                        <strong>{ch.title}</strong>
                      </td>
                      <td style="text-align:right; font-variant-numeric:tabular-nums;">
                        {ch.word_count.toLocaleString()}
                      </td>
                      <td style="text-align:right; font-variant-numeric:tabular-nums; color:var(--text-muted);">
                        {ch.reading_time_minutes} min
                      </td>
                      <td style="text-align:center;">
                        <span class="table-pill" style:color={getScoreColor(ch.flesch_reading_ease)}>
                          {ch.flesch_reading_ease}
                        </span>
                      </td>
                      <td style="text-align:center; font-variant-numeric:tabular-nums; color:var(--text-muted);">
                        Gr. {ch.grade_level}
                      </td>
                      <td style="text-align:right; font-variant-numeric:tabular-nums;">
                        <span style="color:var(--accent); font-weight:600;">{ch.dialogue_percent}%</span>
                      </td>
                      <td style="text-align:center;">
                        <button
                          class="btn btn-secondary btn-xs"
                          onclick={() => {
                            astStore.activeChapterIndex = ch.chapter_index;
                            astStore.activeBlockIndex = null;
                            uiStore.closeModal();
                          }}
                          title="Open chapter in editor"
                        >
                          <i class="ti ti-arrow-right"></i> Jump
                        </button>
                      </td>
                    </tr>
                  {/each}
                </tbody>
              </table>
            </div>
          </div>
        {/if}
      </div>

      <div class="modal-footer">
        <span style="font-size:0.75rem; color:var(--text-muted);">
          <i class="ti ti-info-circle"></i> Metrics recompute live on each save or button refresh.
        </span>
        <button class="btn btn-secondary" onclick={() => uiStore.closeModal()}>Close</button>
      </div>
    </div>
  </div>
{/if}

<style>
  .analytics-modal {
    max-width: 860px;
    width: 94%;
    max-height: 88vh;
    display: flex;
    flex-direction: column;
  }

  .analytics-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 12px;
    margin-bottom: 16px;
  }

  .stat-card {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 14px;
    border-radius: 8px;
    background: var(--bg-surface-elevated, rgba(255, 255, 255, 0.02));
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
  }

  .stat-icon {
    font-size: 1.6rem;
    color: var(--text-main);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 2px;
  }

  .stat-value {
    font-size: 1.3rem;
    font-weight: 700;
    line-height: 1.1;
    color: var(--text-main);
  }

  .stat-label {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 2px;
  }

  .stat-sub {
    font-size: 0.68rem;
    color: var(--text-muted);
    margin-top: 4px;
  }

  .readability-banner {
    display: flex;
    align-items: center;
    gap: 20px;
    padding: 16px 20px;
    border-radius: 10px;
    background: var(--bg-surface-elevated, rgba(255, 255, 255, 0.03));
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
    margin-bottom: 16px;
  }

  .score-circle {
    width: 68px;
    height: 68px;
    border-radius: 50%;
    border: 3px solid var(--accent);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: rgba(0, 0, 0, 0.2);
  }

  .score-num {
    font-size: 1.25rem;
    font-weight: 800;
    line-height: 1;
  }

  .score-caption {
    font-size: 0.65rem;
    text-transform: uppercase;
    color: var(--text-muted);
    letter-spacing: 0.5px;
  }

  .ease-badge {
    font-size: 0.72rem;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }

  .grade-badge {
    font-size: 0.72rem;
    padding: 3px 8px;
    border-radius: 4px;
    background: rgba(255, 255, 255, 0.08);
    color: var(--text-main);
    font-weight: 600;
  }

  .balance-card {
    padding: 14px 16px;
    border-radius: 8px;
    background: var(--bg-surface-elevated, rgba(255, 255, 255, 0.02));
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
    margin-bottom: 16px;
  }

  .balance-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
  }

  .progress-track {
    height: 10px;
    border-radius: 5px;
    overflow: hidden;
    display: flex;
    background: rgba(255, 255, 255, 0.05);
    margin-bottom: 8px;
  }

  .dialogue-seg {
    background: var(--accent, #6366f1);
    transition: width 0.3s ease;
  }

  .narrative-seg {
    background: var(--success, #10b981);
    transition: width 0.3s ease;
  }

  .balance-legend {
    display: flex;
    gap: 16px;
    font-size: 0.72rem;
    color: var(--text-muted);
  }

  .legend-item {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .legend-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
  }

  .dialogue-dot {
    background: var(--accent, #6366f1);
  }

  .narrative-dot {
    background: var(--success, #10b981);
  }

  .chapters-table-wrap {
    margin-top: 10px;
  }

  .table-container {
    max-height: 280px;
    overflow-y: auto;
    border-radius: 6px;
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
  }

  .analytics-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.8rem;
  }

  .analytics-table th {
    position: sticky;
    top: 0;
    background: var(--bg-surface-elevated, #1e1e24);
    color: var(--text-muted);
    font-weight: 600;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding: 8px 12px;
    border-bottom: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
    z-index: 1;
  }

  .analytics-table td {
    padding: 8px 12px;
    border-bottom: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.04));
    color: var(--text-main);
  }

  .analytics-table tr:hover td {
    background: rgba(255, 255, 255, 0.02);
  }

  .ch-name-cell {
    max-width: 220px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .table-pill {
    font-weight: 700;
    font-variant-numeric: tabular-nums;
  }

  .modal-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 18px;
    border-top: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
  }
</style>
