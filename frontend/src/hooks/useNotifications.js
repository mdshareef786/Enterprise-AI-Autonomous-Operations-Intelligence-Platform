import { useCallback, useEffect, useRef, useState } from "react";
import { getAlerts, getWebSocketUrl } from "../services/api";

export default function useNotifications() {
    const [notifications, setNotifications] = useState([]);
    const [unreadCount, setUnreadCount] = useState(0);
    const [connected, setConnected] = useState(false);

    const socketRef = useRef(null);
    const reconnectTimerRef = useRef(null);

    const loadAlerts = useCallback(async () => {
        try {
            const data = await getAlerts();

            const alerts = Array.isArray(data)
                ? data
                : data?.items || data?.alerts || [];

            setNotifications(alerts);
            setUnreadCount(
                alerts.filter(
                    (alert) =>
                        alert.status !== "acknowledged" &&
                        alert.status !== "resolved"
                ).length
            );
        } catch (error) {
            console.error(
                "Failed to load notifications:",
                error
            );
        }
    }, []);

    useEffect(() => {
        loadAlerts();

        const user = JSON.parse(
            localStorage.getItem("user") || "null"
        );

        const organizationId =
            user?.organization_id;

        const token =
            localStorage.getItem("access_token");

        if (!organizationId || !token) {
            console.warn(
                "Notification WebSocket cannot start: missing authentication."
            );
            return;
        }

        const connect = () => {
            try {
                const wsUrl =
                    getWebSocketUrl(organizationId);

                console.log(
                    "Connecting notification WebSocket:",
                    wsUrl.replace(
                        /token=[^&]+/,
                        "token=***"
                    )
                );

                const socket =
                    new WebSocket(wsUrl);

                socketRef.current = socket;

                socket.onopen = () => {
                    console.log(
                        "Notification WebSocket connected."
                    );

                    setConnected(true);
                };

                socket.onmessage = (event) => {
                    try {
                        const message =
                            JSON.parse(event.data);

                        console.log(
                            "WebSocket notification:",
                            message
                        );

                        if (
                            message.event ===
                            "operational_alert"
                        ) {
                            const alert =
                                message.data;

                            setNotifications(
                                (previous) => {
                                    const exists =
                                        previous.some(
                                            (item) =>
                                                item.id ===
                                                alert.id
                                        );

                                    if (exists) {
                                        return previous;
                                    }

                                    return [
                                        alert,
                                        ...previous,
                                    ];
                                }
                            );

                            setUnreadCount(
                                (count) => count + 1
                            );

                            return;
                        }

                        if (
                            message.event ===
                            "operational_event"
                        ) {
                            console.log(
                                "Operational event received:",
                                message.data
                            );
                        }

                    } catch (error) {
                        console.error(
                            "Invalid WebSocket message:",
                            error
                        );
                    }
                };

                socket.onerror = (error) => {
                    console.error(
                        "Notification WebSocket error:",
                        error
                    );
                };

                socket.onclose = (event) => {
                    console.warn(
                        "Notification WebSocket closed:",
                        event.code,
                        event.reason
                    );

                    setConnected(false);

                    if (
                        event.code !== 1000
                    ) {
                        reconnectTimerRef.current =
                            setTimeout(() => {
                                connect();
                            }, 3000);
                    }
                };

            } catch (error) {
                console.error(
                    "Unable to create WebSocket:",
                    error
                );
            }
        };

        connect();

        return () => {
            if (
                reconnectTimerRef.current
            ) {
                clearTimeout(
                    reconnectTimerRef.current
                );
            }

            if (socketRef.current) {
                socketRef.current.close(1000);
            }
        };
    }, [loadAlerts]);

    const markAllAsRead = () => {
        setUnreadCount(0);
    };

    const clearNotifications = () => {
        setNotifications([]);
        setUnreadCount(0);
    };

    return {
        notifications,
        unreadCount,
        connected,
        markAllAsRead,
        clearNotifications,
        reload: loadAlerts,
    };
}