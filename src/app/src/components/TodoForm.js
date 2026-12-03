import { useState } from 'react';

// Mirrors the backend limit for immediate feedback; the API remains the
// source of truth and its validation errors are shown below the input.
const DESCRIPTION_MAX_LENGTH = 500;

export function TodoForm({ onSubmit }) {
  const [description, setDescription] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (event) => {
    event.preventDefault();
    const trimmed = description.trim();
    if (!trimmed) {
      setError('Please enter a TODO.');
      return;
    }

    setIsSubmitting(true);
    setError(null);
    try {
      await onSubmit(trimmed);
      setDescription('');
    } catch (err) {
      setError(err.message);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <div>
        <label htmlFor="todo">ToDo: </label>
        <input
          id="todo"
          type="text"
          value={description}
          onChange={(event) => setDescription(event.target.value)}
          maxLength={DESCRIPTION_MAX_LENGTH}
          disabled={isSubmitting}
        />
      </div>
      {error && <p role="alert">{error}</p>}
      <div style={{ marginTop: '5px' }}>
        <button type="submit" disabled={isSubmitting}>
          {isSubmitting ? 'Adding…' : 'Add ToDo!'}
        </button>
      </div>
    </form>
  );
}
