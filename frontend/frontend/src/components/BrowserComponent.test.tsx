import React from 'react';
import { render, screen } from '../test-utils/test-utils';
import BrowserComponent from './BrowserComponent';

describe('BrowserComponent', () => {
  it('renders browser component title', () => {
    render(<BrowserComponent />);
    expect(screen.getByText(/Browser Component/i)).toBeInTheDocument();
  });
});
