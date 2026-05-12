/**
 * MethodBadge component for displaying colored HTTP method badges.
 */

import React from 'react';
import type { HttpMethod } from '../types';

interface MethodBadgeProps {
  method: HttpMethod;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

/**
 * Get CSS classes for method badge based on HTTP method.
 */
const getMethodClasses = (method: HttpMethod): string => {
  const baseClasses = 'font-bold uppercase font-mono';

  switch (method) {
    case 'GET':
      return `${baseClasses} text-method-get bg-method-get/15`;
    case 'POST':
      return `${baseClasses} text-method-post bg-method-post/15`;
    case 'PUT':
      return `${baseClasses} text-method-put bg-method-put/15`;
    case 'DELETE':
      return `${baseClasses} text-method-delete bg-method-delete/15`;
    case 'PATCH':
      return `${baseClasses} text-method-patch bg-method-patch/15`;
    case 'HEAD':
      return `${baseClasses} text-method-head bg-method-head/15`;
    case 'OPTIONS':
      return `${baseClasses} text-method-options bg-method-options/15`;
    default:
      return `${baseClasses} text-dark-300 bg-dark-500/15`;
  }
};

/**
 * Get size classes for the badge.
 */
const getSizeClasses = (size: 'sm' | 'md' | 'lg'): string => {
  switch (size) {
    case 'sm':
      return 'text-[10px] px-1.5 py-0.5 rounded';
    case 'md':
      return 'text-xs px-2 py-0.5 rounded-md';
    case 'lg':
      return 'text-sm px-2.5 py-1 rounded-md';
    default:
      return 'text-xs px-2 py-0.5 rounded-md';
  }
};

/**
 * MethodBadge - Displays a colored badge for HTTP methods.
 */
const MethodBadge: React.FC<MethodBadgeProps> = ({
  method,
  size = 'sm',
  className = '',
}) => {
  return (
    <span
      className={`inline-flex items-center justify-center ${getMethodClasses(method)} ${getSizeClasses(size)} ${className}`}
    >
      {method}
    </span>
  );
};

export default MethodBadge;

/**
 * Get text color class for a method (without background).
 */
export const getMethodTextColor = (method: HttpMethod): string => {
  switch (method) {
    case 'GET':
      return 'text-method-get';
    case 'POST':
      return 'text-method-post';
    case 'PUT':
      return 'text-method-put';
    case 'DELETE':
      return 'text-method-delete';
    case 'PATCH':
      return 'text-method-patch';
    case 'HEAD':
      return 'text-method-head';
    case 'OPTIONS':
      return 'text-method-options';
    default:
      return 'text-dark-300';
  }
};
