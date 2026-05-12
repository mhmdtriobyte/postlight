/**
 * Main entry point for the Postlight frontend application.
 */

import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { Toaster } from 'react-hot-toast';
import App from './App';
import './index.css';

// Get root element
const rootElement = document.getElementById('root');

if (!rootElement) {
  throw new Error('Root element not found');
}

// Create root and render app
createRoot(rootElement).render(
  <StrictMode>
    <App />
    <Toaster
      position="bottom-right"
      toastOptions={{
        duration: 3000,
        style: {
          background: '#262626',
          color: '#e5e5e5',
          border: '1px solid #404040',
          borderRadius: '8px',
          fontSize: '14px',
        },
        success: {
          iconTheme: {
            primary: '#22c55e',
            secondary: '#262626',
          },
        },
        error: {
          iconTheme: {
            primary: '#ef4444',
            secondary: '#262626',
          },
        },
      }}
    />
  </StrictMode>
);
