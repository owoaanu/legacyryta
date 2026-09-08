<script lang="ts">
  import { onMount } from 'svelte';
  import { calculatePrintCost } from '../../stores/api';

  let { initialPages = 200 } = $props<{ initialPages?: number }>();

  let pageCount = $state(initialPages || 200);
  let paperType = $state('white');
  let binding = $state('paperback');
  let interiorType = $state('black_white');
  let currency = $state('USD');
  let retailPrice = $state(14.99);

  let loading = $state(false);
  let costData = $state<any>(null);

  const currencySymbols: Record<string, string> = {
    USD: '$',
    GBP: '£',
    EUR: '€',
  };

  async function updateEconomics() {
    loading = true;
    try {
      costData = await calculatePrintCost({
        pageCount: Math.max(24, pageCount || 24),
        retailPrice: Number(retailPrice) || 0,
        paperType,
        binding,
        interiorType,
        currency,
      });
    } catch (err) {
      console.error('Failed to calculate print cost:', err);
    } finally {
      loading = false;
    }
  }

  $effect(() => {
    // Reactively recalculate when user changes inputs
    if (pageCount && retailPrice !== undefined) {
      updateEconomics();
    }
  });

  onMount(() => {
    updateEconomics();
  });
</script>

<div class="print-economics-widget">
  <div class="widget-header">
    <div style="display:flex; align-items:center; gap:8px;">
      <i class="ti ti-calculator" style="color:var(--accent); font-size:1.15rem;"></i>
      <span style="font-weight:700; font-size:0.95rem; color:var(--text-main);">Print Economics & POD Unit Cost</span>
    </div>
    <span class="currency-badge">{currencySymbols[currency] || '$'} {currency}</span>
  </div>

  <!-- Controls Grid -->
  <div class="controls-grid">
    <div class="control-group">
      <label for="cost-pages" class="control-label">Page Count</label>
      <input
        id="cost-pages"
        type="number"
        min="24"
        max="1200"
        class="input-pill"
        bind:value={pageCount}
        onchange={updateEconomics}
      />
    </div>

    <div class="control-group">
      <label for="cost-retail" class="control-label">List Price ({currencySymbols[currency]})</label>
      <input
        id="cost-retail"
        type="number"
        step="0.50"
        min="1"
        class="input-pill"
        bind:value={retailPrice}
        onchange={updateEconomics}
      />
    </div>

    <div class="control-group">
      <label class="control-label">Paper Stock</label>
      <select class="select-pill" bind:value={paperType} onchange={updateEconomics}>
        <option value="white">White 50# (444 PPI)</option>
        <option value="cream">Cream 55# (400 PPI)</option>
        <option value="color">Coated Color (476 PPI)</option>
      </select>
    </div>

    <div class="control-group">
      <label class="control-label">Binding & Format</label>
      <select class="select-pill" bind:value={binding} onchange={updateEconomics}>
        <option value="paperback">Paperback (Softcover)</option>
        <option value="hardcover">Case Laminate Hardcover</option>
      </select>
    </div>

    <div class="control-group">
      <label class="control-label">Ink & Interior</label>
      <select class="select-pill" bind:value={interiorType} onchange={updateEconomics}>
        <option value="black_white">Black & White</option>
        <option value="standard_color">Standard Color</option>
        <option value="premium_color">Premium Color</option>
      </select>
    </div>

    <div class="control-group">
      <label class="control-label">Market Currency</label>
      <select class="select-pill" bind:value={currency} onchange={updateEconomics}>
        <option value="USD">USD ($)</option>
        <option value="GBP">GBP (£)</option>
        <option value="EUR">EUR (€)</option>
      </select>
    </div>
  </div>

  <!-- Real-time Cost & Spine Metrics -->
  {#if costData}
    <div class="metrics-row">
      <!-- Spine Width Badge -->
      <div class="metric-card">
        <div class="metric-title"><i class="ti ti-layout-sidebar"></i> Spine Thickness</div>
        <div class="metric-big-val">{costData.spine.spine_inches}"</div>
        <div class="metric-sub">{costData.spine.spine_mm} mm ({costData.paper_type} paper)</div>
      </div>

      <!-- KDP Breakdown -->
      <div class="metric-card metric-kdp">
        <div class="metric-title"><i class="ti ti-brand-amazon"></i> Amazon KDP POD</div>
        <div class="metric-big-val">{currencySymbols[currency]}{costData.kdp.unit_printing_cost.toFixed(2)}</div>
        <div class="metric-sub">
          Royalty: <strong style="color:var(--success); font-size:0.85rem;">{currencySymbols[currency]}{(costData.kdp_estimated_royalty ?? 0).toFixed(2)}</strong> / copy
        </div>
        <div class="metric-detail">Min List: {currencySymbols[currency]}{costData.kdp.min_list_price_for_profit.toFixed(2)}</div>
      </div>

      <!-- IngramSpark Breakdown -->
      <div class="metric-card metric-ingram">
        <div class="metric-title"><i class="ti ti-book"></i> IngramSpark POD</div>
        <div class="metric-big-val">{currencySymbols[currency]}{costData.ingramspark.unit_printing_cost.toFixed(2)}</div>
        <div class="metric-sub">
          Royalty: <strong style="color:var(--success); font-size:0.85rem;">{currencySymbols[currency]}{(costData.ingram_estimated_royalty ?? 0).toFixed(2)}</strong> (55% wholesale)
        </div>
        <div class="metric-detail">Distribution unit cost</div>
      </div>
    </div>
  {:else if loading}
    <div style="text-align:center; padding:16px; color:var(--text-muted); font-size:0.82rem;">
      Calculating print manufacturing economics...
    </div>
  {/if}
</div>

<style>
  .print-economics-widget {
    background: var(--bg-surface-elevated, rgba(255, 255, 255, 0.02));
    border: 1px solid var(--border-color);
    border-radius: 8px;
    padding: 14px 16px;
    margin-top: 14px;
  }

  .widget-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
  }

  .currency-badge {
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--accent);
    background: rgba(197, 160, 89, 0.12);
    border: 1px solid rgba(197, 160, 89, 0.25);
    padding: 2px 8px;
    border-radius: 4px;
  }

  .controls-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin-bottom: 14px;
  }

  .control-group {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .control-label {
    font-size: 0.68rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: var(--text-muted);
  }

  .input-pill, .select-pill {
    background: var(--bg-surface, rgba(0, 0, 0, 0.25));
    border: 1px solid var(--border-color);
    border-radius: 4px;
    color: var(--text-main);
    padding: 5px 8px;
    font-size: 0.8rem;
    outline: none;
    transition: border-color 0.15s;
  }

  .input-pill:focus, .select-pill:focus {
    border-color: var(--accent);
  }

  .metrics-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }

  .metric-card {
    background: rgba(0, 0, 0, 0.2);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 10px 12px;
  }

  .metric-kdp {
    border-color: rgba(245, 158, 11, 0.25);
    background: rgba(245, 158, 11, 0.04);
  }

  .metric-ingram {
    border-color: rgba(59, 130, 246, 0.25);
    background: rgba(59, 130, 246, 0.04);
  }

  .metric-title {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--text-muted);
    display: flex;
    align-items: center;
    gap: 5px;
    margin-bottom: 4px;
  }

  .metric-big-val {
    font-size: 1.25rem;
    font-weight: 800;
    color: var(--text-main);
  }

  .metric-sub {
    font-size: 0.75rem;
    color: var(--text-muted);
    margin-top: 2px;
  }

  .metric-detail {
    font-size: 0.68rem;
    color: var(--text-muted);
    margin-top: 4px;
    opacity: 0.8;
  }
</style>
