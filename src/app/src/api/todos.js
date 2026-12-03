// HTTP client for the todos API. The only module that knows endpoint URLs
// and the backend's error format: {"error": {"code", "message"}}.

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const TODOS_URL = `${API_BASE_URL}/todos`;

export class ApiError extends Error {
  constructor(message, { status, code } = {}) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
  }
}

async function request(url, options = {}) {
  let response;
  try {
    response = await fetch(url, {
      ...options,
      headers: { 'Content-Type': 'application/json', ...options.headers },
    });
  } catch {
    // fetch only rejects on network failures (server down, CORS, offline).
    throw new ApiError('Could not reach the server. Please try again.');
  }

  const body = await response.json().catch(() => null);
  if (!response.ok) {
    const error = body && body.error;
    throw new ApiError(
      (error && error.message) || `Request failed (HTTP ${response.status}).`,
      { status: response.status, code: error && error.code },
    );
  }
  return body;
}

export async function fetchTodos() {
  const { todos } = await request(TODOS_URL);
  return todos;
}

export function createTodo(description) {
  return request(TODOS_URL, {
    method: 'POST',
    body: JSON.stringify({ description }),
  });
}
