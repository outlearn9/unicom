import React from 'react';
import { render, screen } from './test-utils/test-utils';
import App from './App';

describe('App', () => {
  it('renders UniComm Hub title', () => {
    render(<App />);
    const titleElement = screen.getByText(/UniComm Hub/i);
    expect(titleElement).toBeInTheDocument();
  });
});
