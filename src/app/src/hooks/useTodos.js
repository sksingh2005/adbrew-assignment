import { useCallback, useEffect, useRef, useState } from 'react';

import { createTodo, fetchTodos } from '../api/todos';

// Owns the todo list state and keeps it in sync with the backend.
export function useTodos() {
  const [todos, setTodos] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  // Only the most recent load may update state, so a slow, older response
  // can never overwrite newer data (or update an unmounted component).
  const latestLoadId = useRef(0);

  const loadTodos = useCallback(async () => {
    const loadId = ++latestLoadId.current;
    setIsLoading(true);
    try {
      const fetched = await fetchTodos();
      if (loadId === latestLoadId.current) {
        setTodos(fetched);
        setError(null);
      }
    } catch (err) {
      if (loadId === latestLoadId.current) {
        setError(err.message);
      }
    } finally {
      if (loadId === latestLoadId.current) {
        setIsLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    loadTodos();
    return () => {
      latestLoadId.current += 1; // invalidate any in-flight load on unmount
    };
  }, [loadTodos]);

  // Rejects with the API error so the caller (the form) can display it.
  const addTodo = useCallback(
    async (description) => {
      await createTodo(description);
      await loadTodos();
    },
    [loadTodos],
  );

  return { todos, isLoading, error, addTodo };
}
