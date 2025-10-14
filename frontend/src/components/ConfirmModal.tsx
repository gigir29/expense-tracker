import React from 'react';

interface ConfirmModalProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => void;
  title: string;
  message: string;
  confirmText?: string;
  cancelText?: string;
  type?: 'danger' | 'warning' | 'info';
  isLoading?: boolean;
}

export default function ConfirmModal({
  isOpen,
  onClose,
  onConfirm,
  title,
  message,
  confirmText = 'Confirm',
  cancelText = 'Cancel',
  type = 'danger',
  isLoading = false,
}: ConfirmModalProps) {
  if (!isOpen) return null;

  const handleConfirm = () => {
    onConfirm();
  };

  const handleOverlayClick = (e: React.MouseEvent) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  const getTypeStyles = () => {
    switch (type) {
      case 'danger':
        return {
          icon: '⚠️',
          confirmButtonClass: 'btn-danger',
          iconBg: '#fee2e2',
          iconColor: '#991b1b',
        };
      case 'warning':
        return {
          icon: '⚠️',
          confirmButtonClass: 'btn-secondary',
          iconBg: '#fef3c7',
          iconColor: '#92400e',
        };
      case 'info':
        return {
          icon: 'ℹ️',
          confirmButtonClass: 'btn-primary',
          iconBg: '#dbeafe',
          iconColor: '#1e40af',
        };
      default:
        return {
          icon: '⚠️',
          confirmButtonClass: 'btn-danger',
          iconBg: '#fee2e2',
          iconColor: '#991b1b',
        };
    }
  };

  const typeStyles = getTypeStyles();

  return (
    <div className="modal-overlay" onClick={handleOverlayClick}>
      <div className="modal-content confirm-modal">
        <div className="modal-header">
          <div className="modal-icon" style={{ backgroundColor: typeStyles.iconBg }}>
            <span style={{ color: typeStyles.iconColor }}>{typeStyles.icon}</span>
          </div>
          <h2>{title}</h2>
          <button onClick={onClose} className="modal-close">×</button>
        </div>
        
        <div className="modal-body">
          <p>{message}</p>
        </div>

        <div className="modal-actions">
          <button
            onClick={onClose}
            className="btn-secondary"
            disabled={isLoading}
          >
            {cancelText}
          </button>
          <button
            onClick={handleConfirm}
            className={typeStyles.confirmButtonClass}
            disabled={isLoading}
          >
            {isLoading ? 'Processing...' : confirmText}
          </button>
        </div>
      </div>
    </div>
  );
}
