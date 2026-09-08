"""legacyryta.collaboration.session_hub
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
Real-time collaborative editing and presence hub for LegacyRyta Studio.

Manages active project sessions, connected peer presence, advisory chapter locking,
live activity feeds, and co-author chat over WebSockets.
"""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional
from starlette.websockets import WebSocket, WebSocketState

logger = logging.getLogger(__name__)


class Peer:
    """Represents a connected collaborator in a project session."""

    def __init__(
        self,
        peer_id: str,
        name: str,
        role: str,
        color: str,
        websocket: WebSocket,
    ) -> None:
        self.peer_id = peer_id
        self.name = name
        self.role = role
        self.color = color
        self.websocket = websocket
        self.active_chapter_id: Optional[str] = None
        self.joined_at = time.time()
        self.last_seen = time.time()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "peer_id": self.peer_id,
            "name": self.name,
            "role": self.role,
            "color": self.color,
            "active_chapter_id": self.active_chapter_id,
            "joined_at": self.joined_at,
        }


class ProjectSession:
    """Tracks state and peers for a single project session."""

    def __init__(self, project_id: str) -> None:
        self.project_id = project_id
        self.peers: Dict[str, Peer] = {}
        # chapter_id -> {peer_id, name, color, acquired_at}
        self.chapter_locks: Dict[str, Dict[str, Any]] = {}
        self.activity_log: List[Dict[str, Any]] = []
        self.chat_history: List[Dict[str, Any]] = []

    def get_peer_list(self) -> List[Dict[str, Any]]:
        return [peer.to_dict() for peer in self.peers.values()]


class SessionHub:
    """Global manager for multi-user project collaboration sessions."""

    def __init__(self) -> None:
        self._sessions: Dict[str, ProjectSession] = {}
        self._lock = asyncio.Lock()

    def _get_or_create_session(self, project_id: str) -> ProjectSession:
        if project_id not in self._sessions:
            self._sessions[project_id] = ProjectSession(project_id)
        return self._sessions[project_id]

    async def connect(
        self,
        websocket: WebSocket,
        project_id: str,
        peer_id: str,
        name: str = "Anonymous Author",
        role: str = "Author",
        color: str = "#6366f1",
    ) -> Peer:
        """Accepts a WebSocket connection and registers the peer."""
        await websocket.accept()
        peer = Peer(
            peer_id=peer_id,
            name=name,
            role=role,
            color=color,
            websocket=websocket,
        )

        async with self._lock:
            session = self._get_or_create_session(project_id)
            session.peers[peer_id] = peer

        # Send initial sync payload to the newly connected peer
        await self._send_to_peer(
            peer,
            {
                "type": "init_session",
                "project_id": project_id,
                "your_peer_id": peer_id,
                "peers": session.get_peer_list(),
                "chapter_locks": session.chapter_locks,
                "activity_log": session.activity_log[-50:],
                "chat_history": session.chat_history[-50:],
            },
        )

        # Broadcast peer joined
        await self.broadcast(
            project_id,
            {
                "type": "peer_joined",
                "peer": peer.to_dict(),
                "timestamp": time.time(),
            },
            exclude_peer_id=peer_id,
        )

        # Add to activity log
        await self.record_activity(
            project_id,
            actor_name=name,
            actor_color=color,
            action="joined the studio session",
        )

        logger.info("Peer %s (%s) connected to project %s", peer_id, name, project_id)
        return peer

    async def disconnect(self, project_id: str, peer_id: str) -> None:
        """Removes a peer, releases their chapter locks, and broadcasts departure."""
        released_locks = []
        peer_name = "A collaborator"
        peer_color = "#6b7280"

        async with self._lock:
            session = self._sessions.get(project_id)
            if not session or peer_id not in session.peers:
                return

            peer = session.peers.pop(peer_id)
            peer_name = peer.name
            peer_color = peer.color

            # Release all locks held by this peer
            for chapter_id, lock_info in list(session.chapter_locks.items()):
                if lock_info.get("peer_id") == peer_id:
                    del session.chapter_locks[chapter_id]
                    released_locks.append(chapter_id)

            # Cleanup empty session if no peers remain
            if not session.peers:
                # keep session for history/locks or clean up
                pass

        # Broadcast released locks
        for chap_id in released_locks:
            await self.broadcast(
                project_id,
                {
                    "type": "lock_released",
                    "chapter_id": chap_id,
                    "peer_id": peer_id,
                    "reason": "collaborator_disconnected",
                    "timestamp": time.time(),
                },
            )

        # Broadcast peer left
        await self.broadcast(
            project_id,
            {
                "type": "peer_left",
                "peer_id": peer_id,
                "name": peer_name,
                "timestamp": time.time(),
            },
        )

        await self.record_activity(
            project_id,
            actor_name=peer_name,
            actor_color=peer_color,
            action="left the studio session",
        )
        logger.info("Peer %s (%s) left project %s", peer_id, peer_name, project_id)

    async def handle_message(
        self,
        project_id: str,
        peer_id: str,
        message: Dict[str, Any],
    ) -> None:
        """Dispatches an incoming WebSocket message from a peer."""
        session = self._sessions.get(project_id)
        if not session or peer_id not in session.peers:
            return

        peer = session.peers[peer_id]
        msg_type = message.get("type")

        if msg_type == "update_presence":
            chapter_id = message.get("active_chapter_id")
            peer.active_chapter_id = chapter_id
            peer.last_seen = time.time()
            await self.broadcast(
                project_id,
                {
                    "type": "presence_updated",
                    "peer_id": peer_id,
                    "active_chapter_id": chapter_id,
                    "timestamp": time.time(),
                },
            )

        elif msg_type == "acquire_lock":
            chapter_id = message.get("chapter_id")
            if not chapter_id:
                return

            existing = session.chapter_locks.get(chapter_id)
            if existing and existing["peer_id"] != peer_id:
                # Locked by another collaborator
                await self._send_to_peer(
                    peer,
                    {
                        "type": "lock_denied",
                        "chapter_id": chapter_id,
                        "held_by": existing,
                        "timestamp": time.time(),
                    },
                )
            else:
                # Grant lock
                lock_data = {
                    "peer_id": peer_id,
                    "name": peer.name,
                    "color": peer.color,
                    "acquired_at": time.time(),
                }
                session.chapter_locks[chapter_id] = lock_data
                await self.broadcast(
                    project_id,
                    {
                        "type": "lock_granted",
                        "chapter_id": chapter_id,
                        "lock": lock_data,
                        "timestamp": time.time(),
                    },
                )
                await self.record_activity(
                    project_id,
                    actor_name=peer.name,
                    actor_color=peer.color,
                    action=f"acquired editing focus on {message.get('chapter_title', 'a chapter')}",
                )

        elif msg_type == "release_lock":
            chapter_id = message.get("chapter_id")
            if chapter_id and chapter_id in session.chapter_locks:
                current_holder = session.chapter_locks[chapter_id].get("peer_id")
                if current_holder == peer_id:
                    del session.chapter_locks[chapter_id]
                    await self.broadcast(
                        project_id,
                        {
                            "type": "lock_released",
                            "chapter_id": chapter_id,
                            "peer_id": peer_id,
                            "timestamp": time.time(),
                        },
                    )

        elif msg_type == "chat":
            text = (message.get("text") or "").strip()
            if text:
                chat_entry = {
                    "id": f"chat_{int(time.time()*1000)}_{peer_id[:6]}",
                    "peer_id": peer_id,
                    "name": peer.name,
                    "role": peer.role,
                    "color": peer.color,
                    "text": text,
                    "timestamp": time.time(),
                }
                session.chat_history.append(chat_entry)
                if len(session.chat_history) > 100:
                    session.chat_history.pop(0)

                await self.broadcast(
                    project_id,
                    {
                        "type": "chat_message",
                        "message": chat_entry,
                    },
                )

        elif msg_type == "content_synced":
            # Notification that peer saved changes to a chapter
            chap_title = message.get("chapter_title", "a chapter")
            await self.broadcast(
                project_id,
                {
                    "type": "remote_save",
                    "peer_id": peer_id,
                    "name": peer.name,
                    "chapter_id": message.get("chapter_id"),
                    "chapter_title": chap_title,
                    "timestamp": time.time(),
                },
                exclude_peer_id=peer_id,
            )
            await self.record_activity(
                project_id,
                actor_name=peer.name,
                actor_color=peer.color,
                action=f"synced revisions to {chap_title}",
            )

    async def record_activity(
        self,
        project_id: str,
        actor_name: str,
        actor_color: str,
        action: str,
    ) -> None:
        """Appends an item to the activity log and broadcasts it."""
        session = self._get_or_create_session(project_id)
        event = {
            "id": f"act_{int(time.time()*1000)}",
            "actor_name": actor_name,
            "actor_color": actor_color,
            "action": action,
            "timestamp": time.time(),
        }
        session.activity_log.append(event)
        if len(session.activity_log) > 100:
            session.activity_log.pop(0)

        await self.broadcast(
            project_id,
            {
                "type": "activity_event",
                "event": event,
            },
        )

    async def broadcast(
        self,
        project_id: str,
        payload: Dict[str, Any],
        exclude_peer_id: Optional[str] = None,
    ) -> None:
        """Sends a JSON payload to all active peers in a project session."""
        session = self._sessions.get(project_id)
        if not session:
            return

        dead_peers: List[str] = []
        for pid, peer in list(session.peers.items()):
            if exclude_peer_id and pid == exclude_peer_id:
                continue
            success = await self._send_to_peer(peer, payload)
            if not success:
                dead_peers.append(pid)

        for pid in dead_peers:
            await self.disconnect(project_id, pid)

    async def _send_to_peer(self, peer: Peer, payload: Dict[str, Any]) -> bool:
        """Sends a payload to a single peer; returns False if connection is broken."""
        client_state = getattr(peer.websocket, "client_state", None)
        if client_state is not None and client_state not in (WebSocketState.CONNECTED, 1):
            return False
        try:
            await peer.websocket.send_json(payload)
            return True
        except Exception as exc:
            logger.debug("Failed to send to peer %s: %s", peer.peer_id, exc)
            return False


# Singleton instance shared across the application
session_hub = SessionHub()
