import { useState } from "react";
import {
  Bell,
  LogOut,
} from "lucide-react";

import { useAuth } from "../../context/AuthContext";
import useNotifications from "../../hooks/useNotifications";
import NotificationPanel from "./NotificationPanel";

export default function Navbar() {

  const { user, logout } = useAuth();

  const [
    showNotifications,
    setShowNotifications,
  ] = useState(false);

  const {
    notifications,
    unreadCount,
    connected,
    markAllAsRead,
  } = useNotifications();

  const toggleNotifications = () => {

    setShowNotifications(
      (previous) => !previous
    );

    if (!showNotifications) {
      markAllAsRead();
    }
  };

  return (

    <header className="navbar">

      {/* LEFT */}

      <div>

        <h1>
          Operations Intelligence
        </h1>

        <p>
          Enterprise AI Autonomous Operations Platform
        </p>

      </div>


      {/* RIGHT */}

      <div className="navbar-actions">

        <div className="user-info">

          <div className="avatar">

            {(
              user?.full_name ||
              "U"
            )
              .slice(0, 2)
              .toUpperCase()}

          </div>

          <div>

            <strong>
              {user?.full_name ||
                "User"}
            </strong>

            <span>
              {user?.role
                ?.replaceAll(
                  "_",
                  " "
                ) ||
                "User"}
            </span>

          </div>

        </div>


        {/* NOTIFICATION BUTTON */}

        <div className="notification-wrapper">

          <button
            className="icon-button notification-button"
            title="Notifications"
            onClick={
              toggleNotifications
            }
          >

            <Bell size={19} />

            {unreadCount > 0 && (
              <span className="notification-badge">
                {unreadCount >
                  99
                  ? "99+"
                  : unreadCount}
              </span>
            )}

          </button>


          {showNotifications && (

            <NotificationPanel
              notifications={
                notifications
              }
              connected={
                connected
              }
              onClose={() =>
                setShowNotifications(
                  false
                )
              }
              onMarkAllRead={
                markAllAsRead
              }
            />

          )}

        </div>


        {/* LOGOUT */}

        <button
          className="logout-button"
          onClick={logout}
          title="Logout"
        >

          <LogOut size={18} />

        </button>

      </div>

    </header>
  );
}