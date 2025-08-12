import React from 'react';
import { render, screen } from '../test-utils/test-utils';
import HealthComponent from './HealthComponent';

// Mock the API service
jest.mock('../services/api', () => ({
  getHealth: jest.fn(),
}));

describe('HealthComponent', () => {
  it('renders health check title', () => {
    render(<HealthComponent />);
    expect(screen.getByText(/Health Check/i)).toBeInTheDocument();
  });

  it('renders check health button', () => {
    render(<HealthComponent />);
    expect(screen.getByText(/Check Health/i)).toBeInTheDocument();
  });
});
