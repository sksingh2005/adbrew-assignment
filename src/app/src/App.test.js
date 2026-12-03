import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

import { ApiError, createTodo, fetchTodos } from './api/todos';
import App from './App';

jest.mock('./api/todos', () => ({
  ...jest.requireActual('./api/todos'),
  fetchTodos: jest.fn(),
  createTodo: jest.fn(),
}));

const todo = (id, description) => ({ id, description, created_at: '2026-12-04T10:30:00+00:00' });

afterEach(() => jest.resetAllMocks());

test('lists todos from the backend', async () => {
  fetchTodos.mockResolvedValue([todo('1', 'Learn Docker'), todo('2', 'Learn React')]);

  render(<App />);

  expect(await screen.findByText('Learn Docker')).toBeInTheDocument();
  expect(screen.getByText('Learn React')).toBeInTheDocument();
});

test('shows an empty state when there are no todos', async () => {
  fetchTodos.mockResolvedValue([]);

  render(<App />);

  expect(await screen.findByText('No TODOs yet.')).toBeInTheDocument();
});

test('creates a todo, clears the input and refreshes the list', async () => {
  fetchTodos.mockResolvedValueOnce([]).mockResolvedValueOnce([todo('1', 'Learn Mongo')]);
  createTodo.mockResolvedValue(todo('1', 'Learn Mongo'));
  render(<App />);
  await screen.findByText('No TODOs yet.');

  userEvent.type(screen.getByLabelText(/todo/i), '  Learn Mongo ');
  userEvent.click(screen.getByRole('button', { name: /add todo/i }));

  expect(await screen.findByText('Learn Mongo')).toBeInTheDocument();
  expect(createTodo).toHaveBeenCalledWith('Learn Mongo');
  expect(fetchTodos).toHaveBeenCalledTimes(2);
  expect(screen.getByLabelText(/todo/i)).toHaveValue('');
});

test('does not submit a blank todo', async () => {
  fetchTodos.mockResolvedValue([]);
  render(<App />);
  await screen.findByText('No TODOs yet.');

  userEvent.type(screen.getByLabelText(/todo/i), '   ');
  userEvent.click(screen.getByRole('button', { name: /add todo/i }));

  expect(screen.getByRole('alert')).toHaveTextContent('Please enter a TODO.');
  expect(createTodo).not.toHaveBeenCalled();
});

test('shows the API error and keeps the input when creating fails', async () => {
  fetchTodos.mockResolvedValue([]);
  createTodo.mockRejectedValue(new ApiError('Could not save the todo.', { status: 503 }));
  render(<App />);
  await screen.findByText('No TODOs yet.');

  userEvent.type(screen.getByLabelText(/todo/i), 'Learn Mongo');
  userEvent.click(screen.getByRole('button', { name: /add todo/i }));

  expect(await screen.findByRole('alert')).toHaveTextContent('Could not save the todo.');
  await waitFor(() => expect(screen.getByLabelText(/todo/i)).toHaveValue('Learn Mongo'));
});

test('shows an error when todos cannot be loaded', async () => {
  fetchTodos.mockRejectedValue(new ApiError('Could not reach the server. Please try again.'));

  render(<App />);

  expect(await screen.findByRole('alert')).toHaveTextContent('Could not reach the server');
});
