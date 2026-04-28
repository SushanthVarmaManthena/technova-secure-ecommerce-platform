"""
WebSocket consumer for real-time notifications.

This module provides a WebSocket consumer for delivering real-time
notifications to authenticated users with heartbeat support.
"""

import json
import logging
import asyncio
from channels.generic.websocket import AsyncWebsocketConsumer

logger = logging.getLogger(__name__)


class NotificationConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time notifications.

    Handles WebSocket connections for authenticated users, manages
    user-specific groups, and implements heartbeat/ping-pong mechanism
    to detect stale connections.

    Attributes:
        HEARTBEAT_INTERVAL (int): Seconds between heartbeat pings (30s)
        HEARTBEAT_TIMEOUT (int): Seconds to wait for pong response (10s)
    """

    HEARTBEAT_INTERVAL = 30  # seconds
    HEARTBEAT_TIMEOUT = 10  # seconds

    async def connect(self):
        """
        Handle WebSocket connection.

        Authenticates the user, adds them to their notification group,
        starts the heartbeat task, and logs the connection.
        """
        if self.scope["user"].is_anonymous:
            logger.warning(
                "WebSocket connection rejected: anonymous user",
                extra={"event_type": "websocket_connect", "success": False},
            )
            await self.close()
        else:
            user = self.scope["user"]
            self.group_name = f"user_{user.id}"
            self.last_pong = asyncio.get_event_loop().time()

            # Add to user's notification group
            await self.channel_layer.group_add(self.group_name, self.channel_name)

            await self.accept()

            # Log connection
            client_ip = self.get_client_ip()
            logger.info(
                f"WebSocket connected: user={user.id}, ip={client_ip}",
                extra={
                    "event_type": "websocket_connect",
                    "user_id": str(user.id),
                    "ip_address": client_ip,
                    "success": True,
                },
            )

            # Start heartbeat task
            self.heartbeat_task = asyncio.create_task(self.heartbeat())

    async def disconnect(self, close_code):
        """
        Handle WebSocket disconnection.

        Removes user from their notification group, cancels heartbeat task,
        and logs the disconnection.

        Args:
            close_code (int): WebSocket close code
        """
        if hasattr(self, "heartbeat_task"):
            self.heartbeat_task.cancel()

        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

            # Log disconnection
            user = self.scope.get("user")
            if user and not user.is_anonymous:
                client_ip = self.get_client_ip()
                logger.info(
                    f"WebSocket disconnected: user={user.id}, ip={client_ip}, code={close_code}",
                    extra={
                        "event_type": "websocket_disconnect",
                        "user_id": str(user.id),
                        "ip_address": client_ip,
                        "close_code": close_code,
                    },
                )

    async def receive(self, text_data):
        """
        Handle incoming WebSocket messages.

        Processes pong responses for heartbeat mechanism.

        Args:
            text_data (str): JSON-encoded message from client
        """
        try:
            data = json.loads(text_data)

            # Handle pong response
            if data.get("type") == "pong":
                self.last_pong = asyncio.get_event_loop().time()
                logger.debug(f"Received pong from user {self.scope['user'].id}")

        except json.JSONDecodeError:
            logger.warning(f"Invalid JSON received from user {self.scope['user'].id}")

    async def send_notification(self, event):
        """
        Send notification to client.

        Args:
            event (dict): Event dictionary with 'message' key
        """
        await self.send(text_data=json.dumps(event["message"]))

    async def heartbeat(self):
        """
        Heartbeat/ping-pong mechanism to detect stale connections.

        Sends periodic ping messages to the client and expects pong responses.
        Closes the connection if no pong is received within the timeout period.
        """
        try:
            while True:
                await asyncio.sleep(self.HEARTBEAT_INTERVAL)

                # Send ping
                await self.send(text_data=json.dumps({"type": "ping"}))

                # Wait for pong
                await asyncio.sleep(self.HEARTBEAT_TIMEOUT)

                # Check if pong was received
                current_time = asyncio.get_event_loop().time()
                if current_time - self.last_pong > (
                    self.HEARTBEAT_INTERVAL + self.HEARTBEAT_TIMEOUT
                ):
                    logger.warning(
                        f"Heartbeat timeout for user {self.scope['user'].id}, closing connection"
                    )
                    await self.close()
                    break

        except asyncio.CancelledError:
            # Task was cancelled (normal during disconnect)
            pass
        except Exception as e:
            logger.error(f"Heartbeat error for user {self.scope['user'].id}: {e}")

    def get_client_ip(self):
        """
        Extract client IP address from scope.

        Returns:
            str: Client IP address
        """
        headers = dict(self.scope.get("headers", []))

        # Check X-Forwarded-For header
        forwarded_for = headers.get(b"x-forwarded-for")
        if forwarded_for:
            return forwarded_for.decode().split(",")[0].strip()

        # Check X-Real-IP header
        real_ip = headers.get(b"x-real-ip")
        if real_ip:
            return real_ip.decode()

        # Fall back to client address
        client = self.scope.get("client")
        if client:
            return client[0]

        return "unknown"
