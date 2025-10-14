import { useEffect } from 'react';
import { useNotification, type Notification } from '../context/NotificationContext';

const ICONS = {
  success: '✅',
  error: '❌',
  warning: '⚠️',
  info: 'ℹ️',
};

function Toast({ notification }: { notification: Notification }) {
  const { removeNotification } = useNotification();

  useEffect(() => {
    // Animation: slide in from right
    const element = document.getElementById(`toast-${notification.id}`);
    if (element) {
      element.style.transform = 'translateX(400px)';
      element.style.opacity = '0';
      setTimeout(() => {
        element.style.transition = 'all 0.3s ease-out';
        element.style.transform = 'translateX(0)';
        element.style.opacity = '1';
      }, 10);
    }
  }, [notification.id]);

  const handleClose = () => {
    const element = document.getElementById(`toast-${notification.id}`);
    if (element) {
      element.style.transform = 'translateX(400px)';
      element.style.opacity = '0';
      setTimeout(() => {
        removeNotification(notification.id);
      }, 300);
    } else {
      removeNotification(notification.id);
    }
  };

  const getNotificationStyle = (type: string) => {
    switch (type) {
      case 'success':
        return 'notification-success';
      case 'error':
        return 'notification-error';
      case 'warning':
        return 'notification-info'; // Using info style for warning
      case 'info':
        return 'notification-info';
      default:
        return 'notification-info';
    }
  };

  return (
    <div
      id={`toast-${notification.id}`}
      className={`notification ${getNotificationStyle(notification.type)}`}
      style={{
        position: 'relative',
        display: 'flex',
        alignItems: 'center',
        width: '100%',
        maxWidth: '24rem',
        padding: '1rem',
        marginBottom: '1rem',
        borderRadius: '0.5rem',
        boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1)',
        transform: 'translateX(400px)',
        opacity: '0',
        transition: 'all 0.3s ease-out',
      }}
    >
      <div style={{ marginRight: '0.75rem', fontSize: '1.25rem' }}>
        {ICONS[notification.type as keyof typeof ICONS]}
      </div>
      <div style={{ flex: 1, fontSize: '0.875rem', fontWeight: '500' }}>
        {notification.message}
      </div>
      <button
        onClick={handleClose}
        style={{
          marginLeft: '0.75rem',
          background: 'none',
          border: 'none',
          cursor: 'pointer',
          fontSize: '1.25rem',
          opacity: '0.7',
        }}
        aria-label="Close"
      >
        ×
      </button>
    </div>
  );
}

export default function NotificationToast() {
  const { notifications } = useNotification();

  return (
    <div
      style={{
        position: 'fixed',
        top: '1rem',
        right: '1rem',
        zIndex: 50,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'flex-end',
        pointerEvents: 'none',
      }}
    >
      <div style={{ pointerEvents: 'auto' }}>
        {notifications.map((notification) => (
          <Toast key={notification.id} notification={notification} />
        ))}
      </div>
    </div>
  );
}