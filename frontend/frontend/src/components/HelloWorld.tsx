import React, { useState, useEffect } from 'react';
import { apiService, HelloWorldResponse } from '../services/api';

const HelloWorld: React.FC = () => {
  const [message, setMessage] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string>('');

  const fetchHelloWorld = async () => {
    try {
      setLoading(true);
      setError('');
      console.log('Fetching hello world from backend...');
      const response: HelloWorldResponse = await apiService.getHelloWorld();
      console.log('Response received:', response);
      setMessage(response.message);
    } catch (err: any) {
      console.error('Error fetching hello world:', err);
      setError(`Failed to fetch message from backend: ${err.message || 'Network error'}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHelloWorld();
  }, []);

  if (loading) {
    return (
      <div className="hello-world loading">
        <p>Loading message from backend...</p>
        <button onClick={fetchHelloWorld}>Retry</button>
      </div>
    );
  }

  if (error) {
    return (
      <div className="hello-world error">
        <h3>Error: {error}</h3>
        <p>Make sure the backend server is running on http://localhost:8000</p>
        <button onClick={fetchHelloWorld}>Retry</button>
      </div>
    );
  }

  return (
    <div className="hello-world">
      <h2>{message}</h2>
      <p>Successfully connected to backend!</p>
      <button onClick={fetchHelloWorld}>Refresh</button>
    </div>
  );
};

export default HelloWorld;
