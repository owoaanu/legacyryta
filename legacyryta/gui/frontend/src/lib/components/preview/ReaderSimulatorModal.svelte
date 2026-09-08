<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';

  type DeviceType = 'kindle' | 'ipad' | 'kobo' | 'phone';
  type ReaderTheme = 'eink' | 'sepia' | 'light' | 'dark';
  type ReaderFont = 'serif' | 'sans' | 'dyslexic' | 'publisher';

  let selectedDevice = $state<DeviceType>('kindle');
  let readerTheme = $state<ReaderTheme>('sepia');
  let readerFont = $state<ReaderFont>('serif');
  let fontSize = $state<number>(18);
  let lineHeight = $state<number>(1.7);
  let activeChapterIdx = $state<number>(0);
  let currentPage = $state<number>(1);
  let totalPages = $state<number>(1);
  let readerContentEl = $state<HTMLDivElement>();

  let activeChapter = $derived(
    astStore.ast.chapters[activeChapterIdx] || astStore.ast.chapters[0]
  );

  let isRTL = $derived(
    astStore.ast.styling.direction === 'rtl'
  );

  function prevPage() {
    if (currentPage > 1) {
      currentPage--;
      scrollToPage();
    } else if (activeChapterIdx > 0) {
      activeChapterIdx--;
      currentPage = 1;
      scrollToPage();
    }
  }

  function nextPage() {
    if (currentPage < totalPages) {
      currentPage++;
      scrollToPage();
    } else if (activeChapterIdx < astStore.ast.chapters.length - 1) {
      activeChapterIdx++;
      currentPage = 1;
      scrollToPage();
    }
  }

  function scrollToPage() {
    if (!readerContentEl) return;
    const pageWidth = readerContentEl.clientWidth;
    readerContentEl.scrollTo({
      left: (currentPage - 1) * pageWidth,
      behavior: 'smooth'
    });
  }

  function handleKeydown(e: KeyboardEvent) {
    if (uiStore.activeModal !== 'reader_simulator') return;
    if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') {
      e.preventDefault();
      nextPage();
    } else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
      e.preventDefault();
      prevPage();
    }
  }

  // Update total pages dynamically based on scrollWidth
  $effect(() => {
    if (readerContentEl) {
      const w = readerContentEl.clientWidth || 1;
      const sw = readerContentEl.scrollWidth || 1;
      totalPages = Math.max(1, Math.ceil(sw / w));
    }
  });

  $effect(() => {
    if (uiStore.activeModal === 'reader_simulator') {
      activeChapterIdx = astStore.activeChapterIndex;
      currentPage = 1;
    }
  });
</script>

<svelte:window onkeydown={handleKeydown} />

{#if uiStore.activeModal === 'reader_simulator'}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content simulator-modal-wrapper" onclick={(e) => e.stopPropagation()}>
      <!-- Simulator Controls Header -->
      <div class="sim-controls-bar">
        <!-- Device Selectors -->
        <div class="btn-group-pill">
          <button
            class="sim-tab-btn {selectedDevice === 'kindle' ? 'active' : ''}"
            onclick={() => selectedDevice = 'kindle'}
            title="Kindle Paperwhite (6.8-inch E-Ink)"
          >
            <i class="ti ti-device-tablet"></i> Kindle
          </button>
          <button
            class="sim-tab-btn {selectedDevice === 'ipad' ? 'active' : ''}"
            onclick={() => selectedDevice = 'ipad'}
            title="Apple iPad (10.2-inch Retina)"
          >
            <i class="ti ti-device-ipad"></i> iPad
          </button>
          <button
            class="sim-tab-btn {selectedDevice === 'kobo' ? 'active' : ''}"
            onclick={() => selectedDevice = 'kobo'}
            title="Kobo Clara (6-inch ComfortLight)"
          >
            <i class="ti ti-book-2"></i> Kobo
          </button>
          <button
            class="sim-tab-btn {selectedDevice === 'phone' ? 'active' : ''}"
            onclick={() => selectedDevice = 'phone'}
            title="Smartphone Portrait"
          >
            <i class="ti ti-device-mobile"></i> Phone
          </button>
        </div>

        <!-- Middle: Reader Typography & Theme Customization -->
        <div class="reader-settings-group">
          <!-- Theme Pills -->
          <div class="theme-picker-group">
            <button
              class="theme-dot eink-dot {readerTheme === 'eink' ? 'active' : ''}"
              onclick={() => readerTheme = 'eink'}
              title="E-Ink Paper (High Contrast Monochrome)"
            ></button>
            <button
              class="theme-dot sepia-dot {readerTheme === 'sepia' ? 'active' : ''}"
              onclick={() => readerTheme = 'sepia'}
              title="Sepia Parchment"
            ></button>
            <button
              class="theme-dot light-dot {readerTheme === 'light' ? 'active' : ''}"
              onclick={() => readerTheme = 'light'}
              title="Daylight Clean"
            ></button>
            <button
              class="theme-dot dark-dot {readerTheme === 'dark' ? 'active' : ''}"
              onclick={() => readerTheme = 'dark'}
              title="Night Dark"
            ></button>
          </div>

          <!-- Font Select -->
          <select
            class="select sim-select"
            value={readerFont}
            onchange={(e) => readerFont = (e.target as HTMLSelectElement).value as ReaderFont}
          >
            <option value="publisher">Publisher Font</option>
            <option value="serif">Georgia (Serif)</option>
            <option value="sans">Inter (Sans)</option>
            <option value="dyslexic">OpenDyslexic</option>
          </select>

          <!-- Font Size Buttons -->
          <div class="font-size-adjusters">
            <button
              class="btn-icon btn-xs"
              onclick={() => fontSize = Math.max(12, fontSize - 1)}
              title="Decrease Font Size"
            >
              <i class="ti ti-letter-case-toggle" style="font-size:0.8rem;"></i> A-
            </button>
            <span style="font-size:0.75rem; font-variant-numeric:tabular-nums; color:var(--text-muted); min-width:28px; text-align:center;">
              {fontSize}px
            </span>
            <button
              class="btn-icon btn-xs"
              onclick={() => fontSize = Math.min(32, fontSize + 1)}
              title="Increase Font Size"
            >
              <i class="ti ti-letter-case" style="font-size:1.05rem;"></i> A+
            </button>
          </div>

          <!-- Chapter Jump Dropdown -->
          <select
            class="select sim-select"
            style="max-width:160px;"
            value={activeChapterIdx}
            onchange={(e) => {
              activeChapterIdx = parseInt((e.target as HTMLSelectElement).value);
              currentPage = 1;
            }}
          >
            {#each astStore.ast.chapters as ch, idx}
              <option value={idx}>{ch.title || `Chapter ${idx + 1}`}</option>
            {/each}
          </select>
        </div>

        <button class="btn-icon" onclick={() => uiStore.closeModal()}>✕</button>
      </div>

      <!-- Stage & Device Frame Container -->
      <div class="simulator-stage">
        <!-- THE HARDWARE DEVICE BEZEL -->
        <div class="device-bezel device-{selectedDevice}">
          <!-- Device Specific Header Bars -->
          {#if selectedDevice === 'kindle'}
            <div class="kindle-status-bar">
              <span>{new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
              <span class="sim-book-title">{astStore.ast.metadata.title || 'Untitled'}</span>
              <span><i class="ti ti-battery-3"></i> 94%</span>
            </div>
          {:else if selectedDevice === 'ipad'}
            <div class="ipad-notch-bar">
              <span>{new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
              <div class="camera-lens"></div>
              <span><i class="ti ti-wifi"></i> <i class="ti ti-battery-charging"></i></span>
            </div>
          {:else if selectedDevice === 'phone'}
            <div class="phone-dynamic-island">
              <div class="island-pill"></div>
            </div>
          {/if}

          <!-- Screen Viewport with Reader Styles Applied -->
          <div
            class="device-screen theme-{readerTheme} font-{readerFont}"
            style:--reader-font-size="{fontSize}px"
            style:--reader-line-height="{lineHeight}"
            dir={isRTL ? 'rtl' : 'ltr'}
          >
            <!-- Scrollable / Column Paged Container -->
            <div class="reader-viewport" bind:this={readerContentEl}>
              {#if activeChapter}
                <article class="reader-chapter-flow">
                  <!-- Chapter Header Art if present -->
                  {#if activeChapter.heading_image}
                    <div class="sim-chapter-art">
                      <img src={activeChapter.heading_image} alt="Chapter Header" />
                    </div>
                  {/if}

                  <!-- Chapter Title -->
                  <h1 class="sim-chapter-title">
                    {activeChapter.title || 'Chapter'}
                  </h1>

                  {#if activeChapter.subtitle}
                    <div class="sim-chapter-subtitle">
                      {activeChapter.subtitle}
                    </div>
                  {/if}

                  <!-- Chapter Blocks -->
                  {#each activeChapter.blocks as block, bIdx}
                    {#if block.type === 'paragraph'}
                      <p class="sim-paragraph {bIdx === 0 && activeChapter.use_dropcap ? 'has-sim-dropcap' : ''}">
                        {block.text}
                      </p>
                    {:else if block.type === 'heading'}
                      <h2 class="sim-heading level-{block.level || 2}">
                        {block.text}
                      </h2>
                    {:else if block.type === 'quote'}
                      <blockquote class="sim-quote">
                        <p>{block.text}</p>
                        {#if (block as any).author}
                          <cite>— {(block as any).author}</cite>
                        {/if}
                      </blockquote>
                    {:else if block.type === 'scene_break'}
                      <div class="sim-scene-break">
                        {(block as any).ornament || '⁂'}
                      </div>
                    {:else if block.type === 'image'}
                      <div class="sim-inline-img">
                        <img src={(block as any).src} alt={(block as any).caption || 'Figure'} />
                        {#if (block as any).caption}
                          <div class="sim-caption">{(block as any).caption}</div>
                        {/if}
                      </div>
                    {/if}
                  {/each}
                </article>
              {/if}
            </div>

            <!-- Interactive Page Turn Click Zones -->
            <div class="turn-zone zone-left" onclick={prevPage} title="Previous Page (Left Arrow)">
              <i class="ti ti-chevron-left"></i>
            </div>
            <div class="turn-zone zone-right" onclick={nextPage} title="Next Page (Right Arrow / Space)">
              <i class="ti ti-chevron-right"></i>
            </div>
          </div>

          <!-- Device Footer / Chin -->
          {#if selectedDevice === 'kindle'}
            <div class="kindle-chin">
              <span class="kindle-logo">kindle</span>
            </div>
          {:else if selectedDevice === 'kobo'}
            <div class="kobo-chin">
              <span class="kobo-logo">kobo</span>
            </div>
          {:else if selectedDevice === 'ipad'}
            <div class="ipad-home-bar">
              <div class="home-indicator"></div>
            </div>
          {:else if selectedDevice === 'phone'}
            <div class="phone-home-bar">
              <div class="home-indicator"></div>
            </div>
          {/if}
        </div>
      </div>

      <!-- Bottom Paging & Reading Progress Bar -->
      <div class="sim-footer-bar">
        <div style="display:flex; align-items:center; gap:8px;">
          <button class="btn btn-secondary btn-xs" onclick={prevPage} disabled={activeChapterIdx === 0 && currentPage <= 1}>
            <i class="ti ti-chevron-left"></i> Prev
          </button>
          <span style="font-size:0.75rem; color:var(--text-muted);">
            Page {currentPage} of {totalPages} in Chapter {activeChapterIdx + 1}
          </span>
          <button class="btn btn-secondary btn-xs" onclick={nextPage} disabled={activeChapterIdx === astStore.ast.chapters.length - 1 && currentPage >= totalPages}>
            Next <i class="ti ti-chevron-right"></i>
          </button>
        </div>

        <div class="sim-progress-indicator">
          <div
            class="sim-progress-fill"
            style:width="{Math.round(((activeChapterIdx + (currentPage / totalPages)) / astStore.ast.chapters.length) * 100)}%"
          ></div>
        </div>

        <div style="font-size:0.72rem; color:var(--text-muted);">
          {Math.round(((activeChapterIdx + (currentPage / totalPages)) / astStore.ast.chapters.length) * 100)}% Completed
        </div>
      </div>
    </div>
  </div>
{/if}

<style>
  .simulator-modal-wrapper {
    max-width: 1040px;
    width: 96%;
    height: 92vh;
    display: flex;
    flex-direction: column;
    padding: 0;
    overflow: hidden;
    background: #0f1117;
  }

  .sim-controls-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 18px;
    background: var(--bg-surface-elevated, #1a1c24);
    border-bottom: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
    z-index: 10;
  }

  .btn-group-pill {
    display: flex;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 6px;
    padding: 2px;
    gap: 2px;
  }

  .sim-tab-btn {
    border: none;
    background: transparent;
    color: var(--text-muted);
    font-size: 0.75rem;
    padding: 5px 10px;
    border-radius: 4px;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 5px;
    transition: all 0.15s ease;
  }

  .sim-tab-btn.active {
    background: var(--accent, #6366f1);
    color: #ffffff;
    font-weight: 600;
  }

  .reader-settings-group {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .theme-picker-group {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .theme-dot {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    border: 2px solid transparent;
    cursor: pointer;
    transition: transform 0.15s ease;
  }

  .theme-dot.active {
    transform: scale(1.2);
    border-color: var(--accent, #6366f1);
  }

  .eink-dot { background: #e3e6e1; border: 1px solid #999; }
  .sepia-dot { background: #fbf0d9; border: 1px solid #d4c19c; }
  .light-dot { background: #ffffff; border: 1px solid #bbb; }
  .dark-dot { background: #181818; border: 1px solid #444; }

  .sim-select {
    padding: 3px 8px;
    font-size: 0.75rem;
    height: 28px;
  }

  .font-size-adjusters {
    display: flex;
    align-items: center;
    gap: 4px;
    background: rgba(255, 255, 255, 0.04);
    padding: 2px 6px;
    border-radius: 6px;
  }

  /* Stage and Bezels */
  .simulator-stage {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    background: radial-gradient(circle at center, #1b1e2a 0%, #0d0f15 100%);
    overflow: hidden;
  }

  .device-bezel {
    position: relative;
    box-shadow: 0 25px 60px -15px rgba(0, 0, 0, 0.8), 0 0 0 1px rgba(255, 255, 255, 0.08);
    display: flex;
    flex-direction: column;
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
  }

  /* Device 1: Kindle Paperwhite */
  .device-kindle {
    width: 480px;
    height: 640px;
    border-radius: 20px;
    background: #18191c;
    border: 12px solid #141518;
    padding-bottom: 24px;
  }

  .kindle-status-bar {
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 14px;
    font-size: 0.65rem;
    color: #666;
    background: inherit;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
  }

  .kindle-chin {
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .kindle-logo {
    font-family: serif;
    font-size: 0.85rem;
    letter-spacing: 1px;
    color: #444;
  }

  /* Device 2: iPad */
  .device-ipad {
    width: 620px;
    height: 640px;
    border-radius: 28px;
    background: #121316;
    border: 14px solid #1c1e24;
  }

  .ipad-notch-bar {
    height: 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 20px;
    font-size: 0.65rem;
    color: #777;
  }

  .camera-lens {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #252830;
  }

  .ipad-home-bar, .phone-home-bar {
    height: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .home-indicator {
    width: 90px;
    height: 4px;
    border-radius: 2px;
    background: #444;
  }

  /* Device 3: Kobo */
  .device-kobo {
    width: 440px;
    height: 620px;
    border-radius: 16px;
    background: #151619;
    border: 10px solid #111214;
    padding-bottom: 28px;
  }

  .kobo-chin {
    height: 28px;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    padding-right: 20px;
  }

  .kobo-logo {
    font-weight: 800;
    font-size: 0.75rem;
    letter-spacing: 1px;
    color: #444;
    font-style: italic;
  }

  /* Device 4: Phone */
  .device-phone {
    width: 340px;
    height: 640px;
    border-radius: 36px;
    background: #000;
    border: 10px solid #222;
  }

  .phone-dynamic-island {
    height: 28px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .island-pill {
    width: 70px;
    height: 14px;
    background: #111;
    border-radius: 10px;
  }

  /* Screen Viewport & Themes */
  .device-screen {
    flex: 1;
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: inset 0 0 8px rgba(0, 0, 0, 0.2);
  }

  /* Theme Palettes */
  .theme-eink {
    background-color: #e5e8e3;
    color: #111111;
  }

  .theme-sepia {
    background-color: #fcf4e2;
    color: #3b2c1a;
  }

  .theme-light {
    background-color: #ffffff;
    color: #1a1a1a;
  }

  .theme-dark {
    background-color: #18191c;
    color: #d1d5db;
  }

  /* Fonts */
  .font-serif { font-family: 'Georgia', 'EB Garamond', serif; }
  .font-sans { font-family: 'Inter', system-ui, sans-serif; }
  .font-dyslexic { font-family: 'OpenDyslexic', 'Comic Sans MS', sans-serif; }
  .font-publisher { font-family: var(--font-body, 'EB Garamond'), serif; }

  .reader-viewport {
    flex: 1;
    overflow-y: auto;
    padding: 30px 36px;
    font-size: var(--reader-font-size, 18px);
    line-height: var(--reader-line-height, 1.7);
    scroll-behavior: smooth;
  }

  .reader-chapter-flow {
    max-width: 100%;
  }

  .sim-chapter-title {
    font-size: 1.5em;
    font-weight: 700;
    margin: 0 0 0.5em 0;
    text-align: center;
  }

  .sim-chapter-subtitle {
    font-size: 0.9em;
    font-style: italic;
    opacity: 0.8;
    text-align: center;
    margin-bottom: 1.4em;
  }

  .sim-chapter-art {
    text-align: center;
    margin-bottom: 1.2em;
  }

  .sim-chapter-art img {
    max-width: 50%;
    max-height: 120px;
    object-fit: contain;
  }

  .sim-paragraph {
    margin-bottom: 0.9em;
    text-indent: 1.4em;
    text-align: justify;
    word-break: break-word;
  }

  .sim-paragraph.has-sim-dropcap::first-letter {
    font-size: 3.2em;
    float: left;
    line-height: 0.8;
    margin-right: 0.12em;
    font-weight: 700;
  }

  .sim-heading {
    margin-top: 1.4em;
    margin-bottom: 0.5em;
    font-weight: 700;
  }

  .sim-quote {
    margin: 1.2em 1.5em;
    padding-left: 1em;
    border-left: 3px solid currentColor;
    opacity: 0.9;
    font-style: italic;
  }

  .sim-scene-break {
    text-align: center;
    margin: 1.4em 0;
    font-size: 1.2em;
    letter-spacing: 0.5em;
  }

  .sim-inline-img {
    text-align: center;
    margin: 1.2em 0;
  }

  .sim-inline-img img {
    max-width: 80%;
    border-radius: 4px;
  }

  /* Clickable Tap Zones */
  .turn-zone {
    position: absolute;
    top: 0;
    bottom: 0;
    width: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    transition: opacity 0.2s ease;
    cursor: pointer;
    font-size: 1.5rem;
    color: currentColor;
  }

  .turn-zone:hover {
    opacity: 0.5;
    background: rgba(0, 0, 0, 0.05);
  }

  .zone-left { left: 0; }
  .zone-right { right: 0; }

  /* Bottom Progress Footer */
  .sim-footer-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 20px;
    background: var(--bg-surface-elevated, #1a1c24);
    border-top: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
  }

  .sim-progress-indicator {
    flex: 0.4;
    height: 5px;
    border-radius: 3px;
    background: rgba(255, 255, 255, 0.1);
    overflow: hidden;
  }

  .sim-progress-fill {
    height: 100%;
    background: var(--accent, #6366f1);
    transition: width 0.2s ease;
  }
</style>
