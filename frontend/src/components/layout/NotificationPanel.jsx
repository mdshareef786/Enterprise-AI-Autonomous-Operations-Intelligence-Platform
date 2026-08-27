import {
    Bell,
    CheckCircle,
    AlertTriangle,
    X,
} from "lucide-react";

export default function NotificationPanel({
    notifications,
    connected,
    onClose,
    onMarkAllRead,
}) {
    return (
        <div className="notification-panel">

            <div className="notification-header">

                <div className="notification-title">

                    <h3>
                        Notifications
                    </h3>

                    <span
                        className={
                            connected
                                ? "live-status"
                                : "offline-status"
                        }
                    >
                        {connected
                            ? "LIVE"
                            : "OFFLINE"}
                    </span>

                </div>

                <button
                    className="notification-close"
                    onClick={onClose}
                >
                    <X size={18} />
                </button>

            </div>

            <div className="notification-body">

                {notifications.length === 0 ? (

                    <div className="no-notifications">

                        <Bell size={32} />

                        <h4>
                            No notifications
                        </h4>

                        <p>
                            You're all caught up.
                        </p>

                    </div>

                ) : (

                    <div className="notification-list">

                        {notifications.map(
                            (notification) => (

                                <div
                                    key={
                                        notification.id
                                    }
                                    className="notification-item"
                                >

                                    <div className="notification-icon">

                                        {notification.severity ===
                                            "CRITICAL" ||
                                            notification.severity ===
                                            "HIGH" ? (
                                            <AlertTriangle
                                                size={20}
                                            />
                                        ) : (
                                            <CheckCircle
                                                size={20}
                                            />
                                        )}

                                    </div>

                                    <div className="notification-content">

                                        <div className="notification-item-header">

                                            <strong>
                                                {notification.alert_type ||
                                                    "Operational Alert"}
                                            </strong>

                                            <span
                                                className={`severity ${String(
                                                    notification.severity ||
                                                    ""
                                                ).toLowerCase()}`}
                                            >
                                                {notification.severity ||
                                                    "INFO"}
                                            </span>

                                        </div>

                                        <p>
                                            {notification.message}
                                        </p>

                                        <small>
                                            {notification.created_at
                                                ? new Date(
                                                    notification.created_at
                                                ).toLocaleString()
                                                : ""}
                                        </small>

                                    </div>

                                </div>

                            )
                        )}

                    </div>

                )}

            </div>

            {notifications.length > 0 && (
                <div className="notification-footer">

                    <button
                        onClick={onMarkAllRead}
                    >
                        Mark all as read
                    </button>

                </div>
            )}

        </div>
    );
}