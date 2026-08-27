import { useEffect, useState } from "react";
import { Bell, X } from "lucide-react";
import { getAlerts, getWebSocketUrl } from "../../services/api";

export default function Notification() {

    const [notifications, setNotifications] = useState([]);
    const [open, setOpen] = useState(false);

    const [organizationId, setOrganizationId] =
        useState(null);

    // --------------------------------------------------
    // GET ORGANIZATION ID
    // --------------------------------------------------

    useEffect(() => {

        const storedUser =
            localStorage.getItem("user");

        if (!storedUser) {
            return;
        }

        try {

            const user =
                JSON.parse(storedUser);

            if (user?.organization_id) {

                setOrganizationId(
                    user.organization_id
                );

            }

        } catch (error) {

            console.error(
                "Unable to read user:",
                error
            );

        }

    }, []);

    // --------------------------------------------------
    // LOAD EXISTING ALERTS
    // --------------------------------------------------

    useEffect(() => {

        async function loadAlerts() {

            try {

                const data =
                    await getAlerts();

                if (Array.isArray(data)) {

                    setNotifications(data);

                } else if (Array.isArray(data?.alerts)) {

                    setNotifications(data.alerts);

                }

            } catch (error) {

                console.error(
                    "Unable to load alerts:",
                    error
                );

            }

        }

        loadAlerts();

    }, []);

    // --------------------------------------------------
    // WEBSOCKET
    // --------------------------------------------------

    useEffect(() => {

        if (!organizationId) {
            return;
        }

        const websocketUrl =
            getWebSocketUrl(organizationId);

        console.log(
            "Connecting notification WebSocket:",
            websocketUrl
        );

        const socket =
            new WebSocket(websocketUrl);

        socket.onopen = () => {

            console.log(
                "Notification WebSocket connected."
            );

        };

        socket.onmessage = (event) => {

            try {

                const message =
                    JSON.parse(event.data);

                console.log(
                    "WebSocket message:",
                    message
                );

                if (
                    message.event ===
                    "operational_alert"
                ) {

                    const alert =
                        message.data;

                    setNotifications(
                        (previous) => [
                            alert,
                            ...previous,
                        ]
                    );

                    // Optional browser notification
                    if (
                        "Notification" in window &&
                        Notification.permission === "granted"
                    ) {

                        new Notification(
                            `${alert.severity || "Alert"} Alert`,
                            {
                                body:
                                    alert.message ||
                                    "Operational anomaly detected.",
                            }
                        );

                    }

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

            console.log(
                "Notification WebSocket disconnected.",
                event.code,
                event.reason
            );

        };

        return () => {

            socket.close();

        };

    }, [organizationId]);

    // --------------------------------------------------
    // REQUEST BROWSER NOTIFICATION PERMISSION
    // --------------------------------------------------

    useEffect(() => {

        if (
            "Notification" in window &&
            Notification.permission === "default"
        ) {

            Notification.requestPermission();

        }

    }, []);

    // --------------------------------------------------
    // CLEAR NOTIFICATIONS
    // --------------------------------------------------

    function clearNotifications() {

        setNotifications([]);

    }

    return (
        <div className="notification-container">

            <button
                className="icon-button notification-button"
                title="Notifications"
                onClick={() =>
                    setOpen(!open)
                }
            >

                <Bell size={19} />

                {notifications.length > 0 && (
                    <span className="notification-badge">
                        {notifications.length > 99
                            ? "99+"
                            : notifications.length}
                    </span>
                )}

            </button>


            {open && (

                <div className="notification-dropdown">

                    <div className="notification-header">

                        <strong>
                            Notifications
                        </strong>

                        {notifications.length > 0 && (

                            <button
                                onClick={
                                    clearNotifications
                                }
                                className="clear-button"
                            >
                                Clear
                            </button>

                        )}

                    </div>


                    {notifications.length === 0 ? (

                        <div className="no-notifications">

                            No new notifications.

                        </div>

                    ) : (

                        <div className="notification-list">

                            {notifications.map(
                                (notification, index) => (

                                    <div
                                        key={
                                            notification.id ||
                                            index
                                        }
                                        className="notification-item"
                                    >

                                        <div
                                            className={
                                                `notification-severity ${String(
                                                    notification.severity ||
                                                    "LOW"
                                                ).toLowerCase()}`
                                            }
                                        >
                                            {notification.severity ||
                                                "ALERT"}
                                        </div>

                                        <div className="notification-content">

                                            <strong>
                                                {
                                                    notification.alert_type ||
                                                    "Operational Alert"
                                                }
                                            </strong>

                                            <p>
                                                {
                                                    notification.message ||
                                                    "Operational anomaly detected."
                                                }
                                            </p>

                                            {notification.created_at && (

                                                <small>
                                                    {
                                                        new Date(
                                                            notification.created_at
                                                        ).toLocaleString()
                                                    }
                                                </small>

                                            )}

                                        </div>

                                    </div>

                                )
                            )}

                        </div>

                    )}

                </div>

            )}

        </div>
    );
}