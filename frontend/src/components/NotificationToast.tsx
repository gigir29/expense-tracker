import { useEffect } from 'react';
import { useNotification, Notification } from '../context/NotificationContext';

const ICONS = {
  success: (
    <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
      />
    </svg>
  ),
  error: (
    <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z"
      />
    </svg>
  ),
  warning: (
    <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
      />
    </svg>
  ),
  info: (
    <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
      />
    </svg>
  ),
};

const STYLES = {
  success: 'bg-green-50 border-green-200 text-green-800',
  error: 'bg-red-50 border-red-200 text-red-800',
  warning: 'bg-yellow-50 border-yellow-200 text-yellow-800',
  info: 'bg-blue-50 border-blue-200 text-blue-800',
};

const ICON_STYLES = {
  success: 'text-green-400',
  error: 'text-red-400',
  warning: 'text-yellow-400',
  info: 'text-blue-400',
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

  return (
    <div
      id={`toast-${notification.id}`}
      className={`flex items-center w-full max-w-sm p-4 mb-4 border rounded-lg shadow-lg ${
        STYLES[notification.type]
      }`}
    >
      <div className={`inline-flex items-center justify-center flex-shrink-0 ${ICON_STYLES[notification.type]}`}>
        {ICONS[notification.type]}
      </div>
      <div className="ml-3 text-sm font-medium flex-1">{notification.message}</div>
      <button
        onClick={handleClose}
        className="ml-auto -mx-1.5 -my-1.5 rounded-lg p-1.5 inline-flex h-8 w-8 hover:bg-white/50 focus:ring-2 focus:ring-gray-300"
        aria-label="Close"
      >
        <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
          <path
            fillRule="evenodd"
            d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
            clipRule="evenodd"
          />
        </svg>
      </button>
    </div>
  );
}

export default function NotificationToast() {
  const { notifications } = useNotification();

  return (
    <div className="fixed top-4 right-4 z-50 flex flex-col items-end pointer-events-none">
      <div className="pointer-events-auto">
        {notifications.map((notification) => (
          <Toast key={notification.id} notification={notification} />
        ))}
      </div>
    </div>
  );
}

