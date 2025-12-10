import React from 'react';

interface ErrorMessageProps {
  message: string;
  type?: 'error' | 'warning' | 'info';
  onDismiss?: () => void;
  showIcon?: boolean;
}

const ErrorMessage: React.FC<ErrorMessageProps> = ({
  message,
  type = 'error',
  onDismiss,
  showIcon = true
}) => {
  const getStyle = () => {
    switch (type) {
      case 'warning':
        return 'bg-yellow-100 border-yellow-400 text-yellow-700';
      case 'info':
        return 'bg-blue-100 border-blue-400 text-blue-700';
      case 'error':
      default:
        return 'bg-red-100 border-red-400 text-red-700';
    }
  };

  const getIcon = () => {
    if (!showIcon) return null;

    switch (type) {
      case 'warning':
        return '⚠️';
      case 'info':
        return 'ℹ️';
      case 'error':
      default:
        return '❌';
    }
  };

  return (
    <div
      className={`border-l-4 p-4 mb-4 rounded ${getStyle()} flex items-start`}
      role="alert"
    >
      <span className="mr-2">{getIcon()}</span>
      <div className="flex-1">
        <p>{message}</p>
      </div>
      {onDismiss && (
        <button
          onClick={onDismiss}
          className="ml-2 text-current hover:opacity-75 focus:outline-none"
          aria-label="Dismiss message"
        >
          ✕
        </button>
      )}
    </div>
  );
};

export default ErrorMessage;