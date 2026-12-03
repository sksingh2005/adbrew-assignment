export function TodoList({ todos, isLoading, error }) {
  // On a failed refresh, keep showing the last known todos below the error.
  return (
    <>
      {error && <p role="alert">Could not load TODOs: {error}</p>}
      {renderItems(todos, isLoading, error)}
    </>
  );
}

function renderItems(todos, isLoading, error) {
  if (todos.length > 0) {
    return (
      <ul>
        {todos.map((todo) => (
          <li key={todo.id}>{todo.description}</li>
        ))}
      </ul>
    );
  }
  if (isLoading) {
    return <p>Loading…</p>;
  }
  return error ? null : <p>No TODOs yet.</p>;
}
