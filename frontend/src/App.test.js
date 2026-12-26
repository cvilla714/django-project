import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import App from './App';

beforeEach(() => {
  localStorage.clear();
  window.history.pushState({}, '', '/');
});

test('opens the sign-up page from the login page', async () => {
  render(<App />);
  expect(screen.getByRole('heading', { name: 'Login' })).toBeInTheDocument();
  userEvent.click(screen.getByRole('link', { name: 'Create an account' }));
  expect(await screen.findByLabelText('Email')).toBeInTheDocument();
});

test('sends visitors who are not signed in to the login page', () => {
  window.history.pushState({}, '', '/upload');
  render(<App />);
  expect(screen.getByRole('heading', { name: 'Login' })).toBeInTheDocument();
});

test('shows an error when the server cannot be reached', async () => {
  global.fetch = jest.fn(() => Promise.reject(new Error('offline')));
  render(<App />);
  userEvent.type(screen.getByLabelText('Username'), 'ada');
  userEvent.type(screen.getByLabelText('Password'), 'a-long-test-password');
  userEvent.click(screen.getByRole('button', { name: 'Login' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('could not be reached');
});
