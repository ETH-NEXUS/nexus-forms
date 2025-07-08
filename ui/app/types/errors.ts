export interface ApiError {
  detail?: string;
  message?: string;
  code?: number;
  status?: number;
}

export interface FetchError {
  data?: ApiError;
  status?: number;
  statusCode?: number;
  statusMessage?: string;
}

export enum ErrorType {
  FORM_NOT_FOUND = 'FORM_NOT_FOUND',
  ACCESS_DENIED = 'ACCESS_DENIED',
  NOT_AUTHENTICATED = 'NOT_AUTHENTICATED',
  NETWORK_ERROR = 'NETWORK_ERROR',
  SUBMISSION_ERROR = 'SUBMISSION_ERROR',
  UNKNOWN_ERROR = 'UNKNOWN_ERROR'
}

export interface AppError {
  type: ErrorType;
  message: string;
  details?: string;
  code?: number;
}

export class ErrorHandler {
  static parseApiError(error: any): AppError {
    // Handle different error structures from Nuxt/fetch
    let detail = '';
    let code = 0;
    let type = ErrorType.UNKNOWN_ERROR;

    // Try to extract error details from various possible structures
    if (error?.data?.detail) {
      detail = error.data.detail;
      code = error.data.code || error.status || error.statusCode || 0;
    } else if (error?.value?.data?.detail) {
      detail = error.value.data.detail;
      code = error.value.data.code || error.value.status || error.value.statusCode || 0;
    } else if (error?.detail) {
      detail = error.detail;
      code = error.code || error.status || 0;
    } else if (error?.message) {
      detail = error.message;
    } else if (typeof error === 'string') {
      detail = error;
    } else {
      detail = 'An unexpected error occurred';
    }

    // Determine error type based on status code and message content
    if (code === 404 || detail.includes('not found') || detail.includes('Not found')) {
      if (detail.includes('invitation') || detail.includes('access')) {
        type = ErrorType.ACCESS_DENIED;
      } else {
        type = ErrorType.FORM_NOT_FOUND;
      }
    } else if (code === 401 || code === 403 || detail.includes('not authenticated') || detail.includes('permission')) {
      type = ErrorType.NOT_AUTHENTICATED;
    } else if (code >= 500 || detail.includes('network') || detail.includes('fetch')) {
      type = ErrorType.NETWORK_ERROR;
    } else if (detail.includes('submission') || detail.includes('submit')) {
      type = ErrorType.SUBMISSION_ERROR;
    }

    return {
      type,
      message: this.getErrorMessage(type, detail),
      details: detail,
      code
    };
  }

  static getErrorMessage(type: ErrorType, originalMessage?: string): string {
    switch (type) {
      case ErrorType.FORM_NOT_FOUND:
        return 'The requested form could not be found. Please check the URL or contact support.';
      case ErrorType.ACCESS_DENIED:
        return 'You do not have permission to access this form. Please use your invitation link or contact the form administrator.';
      case ErrorType.NOT_AUTHENTICATED:
        return 'Please log in to access this form. Use your invitation link to authenticate.';
      case ErrorType.NETWORK_ERROR:
        return 'Connection error. Please check your internet connection and try again.';
      case ErrorType.SUBMISSION_ERROR:
        return 'Failed to submit the form. Please try again or contact support.';
      default:
        return originalMessage || 'An unexpected error occurred. Please try again or contact support.';
    }
  }

  static getUserFriendlyMessage(error: AppError): string {
    return error.message;
  }

  static shouldShowRetry(error: AppError): boolean {
    return error.type === ErrorType.NETWORK_ERROR || error.type === ErrorType.UNKNOWN_ERROR;
  }

  static shouldShowSupport(error: AppError): boolean {
    return error.type === ErrorType.ACCESS_DENIED || error.type === ErrorType.FORM_NOT_FOUND;
  }
}
