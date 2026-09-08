<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import type {
    CollaborationPeer,
    ChapterLockInfo,
    CollaborationActivityEvent,
    CollaborationChatMessage,
  } from '../../types';

  let isOpen = $derived(uiStore.collaborationOpen);

  // Connection & identity state
  let isConnected = $state(false);
  let myPeerId = $state<string>('');
  let myName = $state<string>('Author');
  let myRole = $state<string>('Author');
  let myColor = $state<string>('#6366f1');

  // Hub data state
  let peers = $state<CollaborationPeer[]>([]);
  let chapterLocks = $state<Record<string, ChapterLockInfo>>({});
  let activityLog = $state<CollaborationActivityEvent[]>([]);
  let chatMessages = $state<CollaborationChatMessage[]>([]);
  let chatDraft = $state('');

  // Active tab in drawer
  let activeTab = $state<'peers' | 'chat' | 'activity'>('peers');

  let ws: WebSocket | null = null;
  let reconnectTimer: any = null;

  function getWsUrl(): string {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const host = window.location.host;
    const projectId = 'default_project';
    return `${protocol}//${host}/ws/session/${projectId}?peer_id=${myPeerId}&name=${encodeURIComponent(myName)}&role=${encodeURIComponent(myRole)}&color=${encodeURIComponent(myColor)}`;
  }

  function connectWs() {
    if (typeof window === 'undefined') return;
    if (ws && (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING)) {
      return;
    }

    try {
      ws = new WebSocket(getWsUrl());

      ws.onopen = () => {
        isConnected = true;
        uiStore.showToast('Connected to collaboration hub', 'info');
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          handleHubMessage(data);
        } catch (e) {
          console.error('Error parsing WS message:', e);
        }
      };

      ws.onclose = () => {
        isConnected = false;
        // Attempt reconnect after 4 seconds
        clearTimeout(reconnectTimer);
        reconnectTimer = setTimeout(() => {
          if (uiStore.collaborationOpen) {
            connectWs();
          }
        }, 4000);
      };

      ws.onerror = (err) => {
        console.warn('Collaboration WS error:', err);
      };
    } catch (err) {
      console.warn('Failed to establish WS:', err);
    }
  }

  function handleHubMessage(data: any) {
    const type = data.type;

    if (type === 'init_session') {
      myPeerId = data.your_peer_id;
      peers = data.peers || [];
      chapterLocks = data.chapter_locks || {};
      activityLog = data.activity_log || [];
      chatMessages = data.chat_history || [];
    } else if (type === 'peer_joined') {
      if (data.peer && !peers.some((p) => p.peer_id === data.peer.peer_id)) {
        peers = [...peers, data.peer];
      }
    } else if (type === 'peer_left') {
      peers = peers.filter((p) => p.peer_id !== data.peer_id);
    } else if (type === 'presence_updated') {
      peers = peers.map((p) =>
        p.peer_id === data.peer_id ? { ...p, active_chapter_id: data.active_chapter_id } : p
      );
    } else if (type === 'lock_granted') {
      chapterLocks = {
        ...chapterLocks,
        [data.chapter_id]: data.lock,
      };
    } else if (type === 'lock_released') {
      const updated = { ...chapterLocks };
      delete updated[data.chapter_id];
      chapterLocks = updated;
    } else if (type === 'chat_message') {
      chatMessages = [...chatMessages, data.message];
    } else if (type === 'activity_event') {
      activityLog = [data.event, ...activityLog.slice(0, 49)];
    }
  }

  function sendWs(payload: any) {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(payload));
    }
  }

  // Synchronize presence whenever active chapter changes
  $effect(() => {
    if (isConnected && astStore.activeChapterId) {
      sendWs({
        type: 'update_presence',
        active_chapter_id: astStore.activeChapterId,
      });
    }
  });

  // Acquire or release chapter lock
  function toggleChapterLock(chapterId: string, chapterTitle: string) {
    const isLockedByMe = chapterLocks[chapterId]?.peer_id === myPeerId;

    if (isLockedByMe) {
      sendWs({
        type: 'release_lock',
        chapter_id: chapterId,
      });
      uiStore.showToast(`Released editing lock on ${chapterTitle}`, 'info');
    } else {
      sendWs({
        type: 'acquire_lock',
        chapter_id: chapterId,
        chapter_title: chapterTitle,
      });
      uiStore.showToast(`Acquired editing focus on ${chapterTitle}`, 'success');
    }
  }

  function sendChatMessage() {
    if (!chatDraft.trim()) return;
    sendWs({
      type: 'chat',
      text: chatDraft.trim(),
    });
    chatDraft = '';
  }

  function handleKeydown(e: KeyboardEvent) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendChatMessage();
    }
  }

  onMount(() => {
    // Generate random avatar color & peer id
    const colors = ['#6366f1', '#ec4899', '#10b981', '#f59e0b', '#8b5cf6', '#06b6d4'];
    myColor = colors[Math.floor(Math.random() * colors.length)];
    myPeerId = `peer_${Math.random().toString(36).substring(2, 9)}`;

    if (typeof localStorage !== 'undefined') {
      const savedName = localStorage.getItem('lr_collab_name');
      if (savedName) myName = savedName;
    }

    connectWs();
  });

  onDestroy(() => {
    clearTimeout(reconnectTimer);
    if (ws) {
      ws.close();
    }
  });
</script>

{#if isOpen}
  <!-- Backdrop click to close -->
  <div class="drawer-backdrop" onclick={() => uiStore.setCollaborationOpen(false)}></div>

  <aside class="collab-drawer" role="complementary" aria-label="Collaboration Hub">
    <!-- Drawer Header -->
    <div class="drawer-header">
      <div class="header-title">
        <div class="presence-dot" class:online={isConnected}></div>
        <h3>Studio Presence Hub</h3>
      </div>
      <button
        class="close-btn"
        onclick={() => uiStore.setCollaborationOpen(false)}
        aria-label="Close Collaboration Drawer"
      >
        ✕
      </button>
    </div>

    <!-- Navigation Tabs -->
    <div class="tab-bar">
      <button
        class="tab-item"
        class:active={activeTab === 'peers'}
        onclick={() => (activeTab = 'peers')}
      >
        Authors ({peers.length})
      </button>
      <button
        class="tab-item"
        class:active={activeTab === 'chat'}
        onclick={() => (activeTab = 'chat')}
      >
        Co-Author Chat
      </button>
      <button
        class="tab-item"
        class:active={activeTab === 'activity'}
        onclick={() => (activeTab = 'activity')}
      >
        Activity Feed
      </button>
    </div>

    <!-- Tab 1: Peers & Advisory Locks -->
    {#if activeTab === 'peers'}
      <div class="tab-content peers-view">
        <div class="section-label">Active Collaborators</div>

        <div class="peer-list">
          <!-- My own identity card -->
          <div class="peer-card self-card">
            <div class="peer-avatar" style="background-color: {myColor};">
              {myName.substring(0, 2).toUpperCase()}
            </div>
            <div class="peer-info">
              <div class="peer-header-row">
                <span class="peer-name">{myName} (You)</span>
                <span class="peer-role-tag">{myRole}</span>
              </div>
              <span class="peer-status">Active in workspace</span>
            </div>
          </div>

          <!-- Connected Peers -->
          {#each peers.filter((p) => p.peer_id !== myPeerId) as peer}
            <div class="peer-card">
              <div class="peer-avatar" style="background-color: {peer.color};">
                {peer.name.substring(0, 2).toUpperCase()}
              </div>
              <div class="peer-info">
                <div class="peer-header-row">
                  <span class="peer-name">{peer.name}</span>
                  <span class="peer-role-tag">{peer.role}</span>
                </div>
                <span class="peer-status">
                  {#if peer.active_chapter_id}
                    Viewing {astStore.ast?.chapters.find((c) => c.id === peer.active_chapter_id)?.title || 'a chapter'}
                  {:else}
                    Active in studio
                  {/if}
                </span>
              </div>
            </div>
          {/each}
        </div>

        <!-- Advisory Chapter Locks Section -->
        <div class="section-label mt-4">Advisory Chapter Locks</div>
        <div class="locks-container">
          <p class="locks-desc">
            Lock a chapter to signal active editing focus to co-authors and prevent collision.
          </p>

          {#if astStore.ast?.chapters}
            <div class="chapter-lock-list">
              {#each astStore.ast.chapters as chap}
                {@const lock = chapterLocks[chap.id]}
                {@const isLockedByMe = lock?.peer_id === myPeerId}
                {@const isLockedByOther = lock && !isLockedByMe}

                <div class="chapter-lock-item" class:is-locked={!!lock}>
                  <div class="chap-info">
                    <span class="chap-title">{chap.title || 'Untitled Chapter'}</span>
                    {#if lock}
                      <span class="lock-holder" style="color: {lock.color};">
                        🔒 Held by {isLockedByMe ? 'You' : lock.name}
                      </span>
                    {/if}
                  </div>

                  <button
                    class="lock-action-btn"
                    class:release-btn={isLockedByMe}
                    disabled={isLockedByOther}
                    onclick={() => toggleChapterLock(chap.id, chap.title)}
                  >
                    {#if isLockedByMe}
                      Release Lock
                    {:else if isLockedByOther}
                      Locked
                    {:else}
                      Lock Focus
                    {/if}
                  </button>
                </div>
              {/each}
            </div>
          {/if}
        </div>
      </div>

    <!-- Tab 2: Co-Author Chat -->
    {:else if activeTab === 'chat'}
      <div class="tab-content chat-view">
        <div class="messages-container">
          {#if chatMessages.length === 0}
            <div class="empty-chat">
              <span>💬 No messages yet. Say hello to your collaborators!</span>
            </div>
          {:else}
            {#each chatMessages as msg}
              {@const isMe = msg.peer_id === myPeerId}
              <div class="chat-bubble-row" class:is-me={isMe}>
                <div class="chat-bubble" class:bubble-self={isMe}>
                  <div class="chat-meta">
                    <span class="chat-author" style="color: {msg.color};">{msg.name}</span>
                    <span class="chat-time">
                      {new Date(msg.timestamp * 1000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </span>
                  </div>
                  <div class="chat-text">{msg.text}</div>
                </div>
              </div>
            {/each}
          {/if}
        </div>

        <div class="chat-input-bar">
          <input
            type="text"
            placeholder="Type a message to co-authors..."
            bind:value={chatDraft}
            onkeydown={handleKeydown}
          />
          <button class="send-btn" onclick={sendChatMessage} disabled={!chatDraft.trim()}>
            Send
          </button>
        </div>
      </div>

    <!-- Tab 3: Activity Feed -->
    {:else if activeTab === 'activity'}
      <div class="tab-content activity-view">
        <div class="section-label">Studio Audit Log</div>
        <div class="activity-timeline">
          {#each activityLog as event}
            <div class="timeline-event">
              <div class="event-dot" style="background-color: {event.actor_color};"></div>
              <div class="event-body">
                <span class="event-actor" style="color: {event.actor_color};">{event.actor_name}</span>
                <span class="event-action">{event.action}</span>
                <span class="event-time">
                  {new Date(event.timestamp * 1000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                </span>
              </div>
            </div>
          {/each}
        </div>
      </div>
    {/if}
  </aside>
{/if}

<style>
  .drawer-backdrop {
    position: fixed;
    inset: 0;
    z-index: 800;
    background: rgba(3, 7, 18, 0.4);
    backdrop-filter: blur(2px);
  }

  .collab-drawer {
    position: fixed;
    top: 0;
    right: 0;
    bottom: 0;
    width: 380px;
    z-index: 850;
    background: #0f172a;
    border-left: 1px solid #1e293b;
    box-shadow: -10px 0 30px rgba(0, 0, 0, 0.5);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .drawer-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 20px;
    background: #1e293b;
    border-bottom: 1px solid #334155;
  }

  .header-title {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .presence-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #ef4444;
    transition: background 0.3s;
  }

  .presence-dot.online {
    background: #22c55e;
    box-shadow: 0 0 8px #22c55e;
  }

  .drawer-header h3 {
    margin: 0;
    font-size: 0.95rem;
    font-weight: 700;
    color: #f8fafc;
  }

  .close-btn {
    background: none;
    border: none;
    color: #94a3b8;
    font-size: 1.1rem;
    cursor: pointer;
    padding: 4px;
  }

  .close-btn:hover {
    color: #f8fafc;
  }

  .tab-bar {
    display: flex;
    background: #131c2d;
    border-bottom: 1px solid #1e293b;
  }

  .tab-item {
    flex: 1;
    padding: 10px 4px;
    background: none;
    border: none;
    border-bottom: 2px solid transparent;
    color: #94a3b8;
    font-size: 0.78rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
    text-align: center;
  }

  .tab-item:hover {
    color: #cbd5e1;
  }

  .tab-item.active {
    color: #60a5fa;
    border-bottom-color: #3b82f6;
    background: rgba(59, 130, 246, 0.05);
  }

  .tab-content {
    flex: 1;
    overflow-y: auto;
    padding: 16px;
    display: flex;
    flex-direction: column;
    background: #090d16;
  }

  .section-label {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #64748b;
    margin-bottom: 10px;
  }

  .mt-4 {
    margin-top: 20px;
  }

  /* Peer List */
  .peer-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .peer-card {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 12px;
    background: #111827;
    border: 1px solid #1e293b;
    border-radius: 8px;
  }

  .self-card {
    border-color: rgba(99, 102, 241, 0.4);
    background: rgba(99, 102, 241, 0.05);
  }

  .peer-avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    color: white;
    font-size: 0.75rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .peer-info {
    flex: 1;
  }

  .peer-header-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .peer-name {
    font-size: 0.825rem;
    font-weight: 600;
    color: #f1f5f9;
  }

  .peer-role-tag {
    font-size: 0.65rem;
    padding: 1px 6px;
    border-radius: 4px;
    background: #1e293b;
    color: #94a3b8;
  }

  .peer-status {
    font-size: 0.72rem;
    color: #94a3b8;
  }

  /* Locks */
  .locks-desc {
    font-size: 0.75rem;
    color: #94a3b8;
    margin: 0 0 10px 0;
    line-height: 1.4;
  }

  .chapter-lock-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .chapter-lock-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 10px;
    background: #111827;
    border: 1px solid #1e293b;
    border-radius: 6px;
  }

  .chapter-lock-item.is-locked {
    border-color: rgba(245, 158, 11, 0.3);
  }

  .chap-info {
    display: flex;
    flex-direction: column;
  }

  .chap-title {
    font-size: 0.8rem;
    font-weight: 600;
    color: #e2e8f0;
  }

  .lock-holder {
    font-size: 0.68rem;
    font-weight: 600;
  }

  .lock-action-btn {
    padding: 4px 10px;
    border-radius: 4px;
    font-size: 0.72rem;
    font-weight: 600;
    border: 1px solid #334155;
    background: #1e293b;
    color: #cbd5e1;
    cursor: pointer;
    transition: all 0.2s;
  }

  .lock-action-btn:hover:not(:disabled) {
    background: #334155;
    color: white;
  }

  .lock-action-btn.release-btn {
    background: rgba(239, 68, 68, 0.2);
    border-color: #ef4444;
    color: #f87171;
  }

  .lock-action-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  /* Chat */
  .chat-view {
    display: flex;
    flex-direction: column;
    padding: 12px;
  }

  .messages-container {
    flex: 1;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding-bottom: 12px;
  }

  .empty-chat {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #64748b;
    font-size: 0.78rem;
    text-align: center;
    padding: 20px;
  }

  .chat-bubble-row {
    display: flex;
  }

  .chat-bubble-row.is-me {
    justify-content: flex-end;
  }

  .chat-bubble {
    max-width: 82%;
    background: #182234;
    border: 1px solid #283548;
    border-radius: 10px;
    padding: 8px 12px;
  }

  .chat-bubble.bubble-self {
    background: #1e293b;
    border-color: #3b82f6;
  }

  .chat-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 2px;
  }

  .chat-author {
    font-size: 0.72rem;
    font-weight: 700;
  }

  .chat-time {
    font-size: 0.65rem;
    color: #64748b;
  }

  .chat-text {
    font-size: 0.8rem;
    color: #e2e8f0;
    line-height: 1.4;
    word-break: break-word;
  }

  .chat-input-bar {
    display: flex;
    gap: 8px;
    background: #111827;
    border: 1px solid #1e293b;
    border-radius: 8px;
    padding: 6px 8px;
  }

  .chat-input-bar input {
    flex: 1;
    background: none;
    border: none;
    color: #f1f5f9;
    font-size: 0.825rem;
  }

  .chat-input-bar input:focus {
    outline: none;
  }

  .send-btn {
    background: #3b82f6;
    border: none;
    color: white;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 0.75rem;
    font-weight: 600;
    cursor: pointer;
  }

  .send-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  /* Timeline */
  .activity-timeline {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .timeline-event {
    display: flex;
    gap: 10px;
    align-items: flex-start;
  }

  .event-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-top: 5px;
    flex-shrink: 0;
  }

  .event-body {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .event-actor {
    font-size: 0.75rem;
    font-weight: 700;
  }

  .event-action {
    font-size: 0.75rem;
    color: #cbd5e1;
  }

  .event-time {
    font-size: 0.65rem;
    color: #64748b;
  }
</style>
