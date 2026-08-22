<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';

  let imgElement: HTMLImageElement;
  let viewportContainer: HTMLDivElement;

  let zoomLevel = $state(1.0);
  let panX = $state(0);
  let panY = $state(0);
  let isDragging = $state(false);
  let dragStartX = 0;
  let dragStartY = 0;

  let cropBoxW = $state(240);
  let cropBoxH = $state(360);
  let baseScale = $state(1.0);
  let selectedAspect = $state<'trim' | '1:1' | 'free' | '4:3' | '16:9'>('trim');

  let styling = $derived(astStore.ast.styling);
  let isFreeformMode = $derived(uiStore.cropper.isFreeform);

  function getTrimAspect(paperSize: string): number {
    const s = (paperSize || '6x9').toLowerCase();
    if (s === 'a4') return 210 / 297;
    if (s === 'a5') return 148 / 210;
    if (s === '5.5x8.5') return 5.5 / 8.5;
    if (s === 'letter') return 8.5 / 11;
    return 6 / 9;
  }

  function recalculateCropBox() {
    if (!viewportContainer || !imgElement) return;

    const contW = viewportContainer.clientWidth || 480;
    const contH = viewportContainer.clientHeight || 340;

    let aspect = 1.0;
    if (isFreeformMode) {
      if (selectedAspect === '1:1') aspect = 1.0;
      else if (selectedAspect === '4:3') aspect = 4 / 3;
      else if (selectedAspect === '16:9') aspect = 16 / 9;
      else if (selectedAspect === 'free' && imgElement.naturalWidth) aspect = imgElement.naturalWidth / imgElement.naturalHeight;
      else aspect = 1.0;
    } else {
      if (selectedAspect === 'trim') aspect = getTrimAspect(styling.paper_size || '6x9');
      else if (selectedAspect === '1:1') aspect = 1.0;
      else if (selectedAspect === 'free' && imgElement.naturalWidth) aspect = imgElement.naturalWidth / imgElement.naturalHeight;
      else aspect = getTrimAspect(styling.paper_size || '6x9');
    }

    const maxBoxW = contW - 48;
    const maxBoxH = contH - 48;

    if (maxBoxW / maxBoxH > aspect) {
      cropBoxH = maxBoxH;
      cropBoxW = Math.round(maxBoxH * aspect);
    } else {
      cropBoxW = maxBoxW;
      cropBoxH = Math.round(maxBoxW / aspect);
    }

    const imgNatW = imgElement.naturalWidth || 100;
    const imgNatH = imgElement.naturalHeight || 100;

    const scaleX = cropBoxW / imgNatW;
    const scaleY = cropBoxH / imgNatH;
    baseScale = Math.max(scaleX, scaleY);

    panX = 0;
    panY = 0;
    zoomLevel = 1.0;
  }

  function handleImageLoad() {
    if (isFreeformMode) {
      selectedAspect = '1:1';
    } else {
      selectedAspect = 'trim';
    }
    recalculateCropBox();
  }

  function handleMouseDown(e: MouseEvent) {
    isDragging = true;
    dragStartX = e.clientX - panX;
    dragStartY = e.clientY - panY;
    e.preventDefault();
  }

  function handleMouseMove(e: MouseEvent) {
    if (!isDragging) return;
    panX = e.clientX - dragStartX;
    panY = e.clientY - dragStartY;
  }

  function handleMouseUp() {
    isDragging = false;
  }

  function handleWheel(e: WheelEvent) {
    e.preventDefault();
    const delta = e.deltaY > 0 ? -0.05 : 0.05;
    zoomLevel = Math.max(0.2, Math.min(4.0, Number((zoomLevel + delta).toFixed(2))));
  }

  function handleSaveCrop() {
    if (!imgElement || !viewportContainer) return;

    const targetW = isFreeformMode ? 800 : 1200;
    const targetH = Math.round(targetW / (cropBoxW / cropBoxH));

    const canvas = document.createElement('canvas');
    canvas.width = targetW;
    canvas.height = targetH;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const scale = baseScale * zoomLevel;
    const currentImgW = imgElement.naturalWidth * scale;
    const currentImgH = imgElement.naturalHeight * scale;

    const viewportCenterW = viewportContainer.clientWidth / 2;
    const viewportCenterH = viewportContainer.clientHeight / 2;

    const imgLeft = viewportCenterW + panX - currentImgW / 2;
    const imgTop = viewportCenterH + panY - currentImgH / 2;

    const cropBoxLeft = viewportCenterW - cropBoxW / 2;
    const cropBoxTop = viewportCenterH - cropBoxH / 2;

    const sx = (cropBoxLeft - imgLeft) / scale;
    const sy = (cropBoxTop - imgTop) / scale;
    const sw = cropBoxW / scale;
    const sh = cropBoxH / scale;

    ctx.drawImage(imgElement, sx, sy, sw, sh, 0, 0, targetW, targetH);

    const isLogo = uiStore.cropper.targetKey === 'publisher_logo';
    const outputFormat = isLogo ? 'image/png' : 'image/jpeg';
    const quality = isLogo ? 1.0 : 0.90;
    const croppedDataUrl = canvas.toDataURL(outputFormat, quality);

    astStore.updateMetadata(uiStore.cropper.targetKey, croppedDataUrl);
    uiStore.showToast(`${uiStore.cropper.title} updated and applied!`, 'success');
    uiStore.closeModal();
  }
</script>

<svelte:window onmousemove={handleMouseMove} onmouseup={handleMouseUp} />

{#if uiStore.activeModal === 'cropper'}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content cropper-modal" onclick={(e) => e.stopPropagation()}>
      <!-- Header -->
      <div class="modal-header">
        <div style="display:flex; align-items:center; gap:8px;">
          <i class="ti ti-crop" style="color:var(--accent); font-size:1.3rem;"></i>
          <h3 style="font-size:1.05rem; font-weight:700;">{uiStore.cropper.title}</h3>
        </div>
        <button class="btn-icon" onclick={() => uiStore.closeModal()} title="Close">
          <i class="ti ti-x"></i>
        </button>
      </div>

      <!-- Aspect Ratio Switcher Bar -->
      <div class="cropper-aspect-bar">
        <span style="font-size:0.75rem; color:var(--text-muted); font-weight:600; text-transform:uppercase;">
          Crop Ratio:
        </span>
        {#if !isFreeformMode}
          <button
            class="aspect-btn {selectedAspect === 'trim' ? 'active' : ''}"
            onclick={() => { selectedAspect = 'trim'; recalculateCropBox(); }}
          >
            Project Trim ({styling.paper_size || '6x9'})
          </button>
          <button
            class="aspect-btn {selectedAspect === '1:1' ? 'active' : ''}"
            onclick={() => { selectedAspect = '1:1'; recalculateCropBox(); }}
          >
            1:1 Square
          </button>
          <button
            class="aspect-btn {selectedAspect === 'free' ? 'active' : ''}"
            onclick={() => { selectedAspect = 'free'; recalculateCropBox(); }}
          >
            Original
          </button>
        {:else}
          <button
            class="aspect-btn {selectedAspect === '1:1' ? 'active' : ''}"
            onclick={() => { selectedAspect = '1:1'; recalculateCropBox(); }}
          >
            1:1 Square
          </button>
          <button
            class="aspect-btn {selectedAspect === '4:3' ? 'active' : ''}"
            onclick={() => { selectedAspect = '4:3'; recalculateCropBox(); }}
          >
            4:3 Standard
          </button>
          <button
            class="aspect-btn {selectedAspect === '16:9' ? 'active' : ''}"
            onclick={() => { selectedAspect = '16:9'; recalculateCropBox(); }}
          >
            16:9 Wide Banner
          </button>
          <button
            class="aspect-btn {selectedAspect === 'free' ? 'active' : ''}"
            onclick={() => { selectedAspect = 'free'; recalculateCropBox(); }}
          >
            Freeform
          </button>
        {/if}
      </div>

      <!-- Interactive Viewport Container -->
      <div
        class="cropper-viewport-container"
        bind:this={viewportContainer}
        onwheel={handleWheel}
      >
        <!-- Crop Frame (Positioned Center) -->
        <div
          class="cropper-frame"
          style:width="{cropBoxW}px"
          style:height="{cropBoxH}px"
          style:left="calc(50% - {cropBoxW / 2}px)"
          style:top="calc(50% - {cropBoxH / 2}px)"
        >
          <!-- Grid lines for rule of thirds -->
          <div class="crop-grid-h"></div>
          <div class="crop-grid-v"></div>
        </div>

        <!-- Panning & Scaling Image -->
        <img
          bind:this={imgElement}
          src={uiStore.cropper.imageSrc}
          alt="Crop Target"
          class="cropper-image"
          style:transform="translate({panX}px, {panY}px) scale({baseScale * zoomLevel})"
          onmousedown={handleMouseDown}
          onload={handleImageLoad}
          draggable="false"
        />
      </div>

      <!-- Controls Bar: Zoom Slider & Reset -->
      <div class="cropper-controls">
        <div style="display:flex; align-items:center; gap:8px; flex:1;">
          <i class="ti ti-zoom-out" style="color:var(--text-muted); font-size:1rem;"></i>
          <input
            type="range"
            min="0.3"
            max="3.0"
            step="0.05"
            bind:value={zoomLevel}
            class="zoom-slider"
          />
          <i class="ti ti-zoom-in" style="color:var(--text-muted); font-size:1rem;"></i>
          <span style="font-family:monospace; font-size:0.75rem; color:var(--text-muted); min-width:38px;">
            {Math.round(zoomLevel * 100)}%
          </span>
        </div>

        <button
          class="btn-icon"
          style="width:28px; height:28px;"
          onclick={() => { panX = 0; panY = 0; zoomLevel = 1.0; }}
          title="Center Image"
        >
          <i class="ti ti-rotate-clockwise"></i>
        </button>
      </div>

      <!-- Footer Actions -->
      <div class="modal-footer" style="display:flex; justify-content:space-between; align-items:center; margin-top:8px; padding-top:12px; border-top:1px solid var(--border-color);">
        <span style="font-size:0.75rem; color:var(--text-muted);">
          Drag image to pan • Scroll to zoom
        </span>
        <div style="display:flex; gap:8px;">
          <button class="btn btn-secondary" onclick={() => uiStore.closeModal()}>
            Cancel
          </button>
          <button class="btn btn-success" onclick={handleSaveCrop}>
            <i class="ti ti-check"></i>
            <span>Apply Crop</span>
          </button>
        </div>
      </div>
    </div>
  </div>
{/if}

<style>
  .cropper-modal {
    max-width: 580px;
    width: 92%;
    display: flex;
    flex-direction: column;
    gap: 10px;
    background: var(--panel-bg);
  }

  .cropper-aspect-bar {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
    padding: 4px 0;
  }

  .aspect-btn {
    padding: 3px 8px;
    border-radius: 4px;
    border: 1px solid var(--border-color);
    background: var(--card-bg);
    color: var(--text-muted);
    font-size: 0.72rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.12s ease;
  }

  .aspect-btn:hover {
    color: var(--text-main);
    border-color: rgba(197, 160, 89, 0.3);
  }

  .aspect-btn.active {
    background: rgba(197, 160, 89, 0.2);
    color: var(--accent);
    border-color: var(--accent);
    font-weight: 600;
  }

  .cropper-viewport-container {
    width: 100%;
    height: 360px;
    background: #111512;
    position: relative;
    overflow: hidden;
    border-radius: 6px;
    border: 1px solid var(--border-color);
    display: flex;
    align-items: center;
    justify-content: center;
    user-select: none;
    cursor: grab;
  }

  .cropper-viewport-container:active {
    cursor: grabbing;
  }

  .cropper-frame {
    position: absolute;
    border: 2px solid var(--accent);
    box-shadow: 0 0 0 9999px rgba(0, 0, 0, 0.72);
    pointer-events: none;
    z-index: 10;
    box-sizing: border-box;
  }

  .crop-grid-h,
  .crop-grid-v {
    position: absolute;
    inset: 0;
    pointer-events: none;
  }

  .crop-grid-h {
    border-top: 1px dashed rgba(197, 160, 89, 0.35);
    border-bottom: 1px dashed rgba(197, 160, 89, 0.35);
    top: 33.33%;
    height: 33.33%;
  }

  .crop-grid-v {
    border-left: 1px dashed rgba(197, 160, 89, 0.35);
    border-right: 1px dashed rgba(197, 160, 89, 0.35);
    left: 33.33%;
    width: 33.33%;
  }

  .cropper-image {
    position: absolute;
    max-width: none;
    max-height: none;
    transform-origin: center center;
    transition: none;
    cursor: grab;
  }

  .cropper-controls {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 6px 4px;
  }

  .zoom-slider {
    flex: 1;
    accent-color: var(--accent);
    cursor: pointer;
  }
</style>
