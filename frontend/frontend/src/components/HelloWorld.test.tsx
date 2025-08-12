import React from 'react';
import { render, screen, waitFor } from '../test-utils/test-utils';
import HelloWorld from './HelloWorld';

// Mock the API service
jest.mock('../services/api', () => ({
  apiService: {
    getHelloWorld: jest.fn().mockResolvedValue({ message: 'Hello from backend!' }),
  },
}));

describe('HelloWorld', () => {
  it('renders retry button', () => {
    render(<HelloWorld />);
    expect(screen.getByText(/Retry/i)).toBeInTheDocument();
  });

  it('renders loading state initially', () => {
    render(<HelloWorld />);
    expect(screen.getByText(/Loading message from backend/i)).toBeInTheDocument();
  });
});
