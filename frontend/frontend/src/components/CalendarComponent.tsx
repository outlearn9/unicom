import React, { useState, useEffect } from 'react';
import { apiService, CalendarResponse, CalendarEvent } from '../services/api';

const CalendarComponent: React.FC = () => {
  const [events, setEvents] = useState<CalendarEvent[]>([]);
  const [newEvent, setNewEvent] = useState({
    title: '',
    start: '',
    end: '',
    attendees: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const loadEvents = async () => {
    try {
      const eventsData: CalendarResponse = await apiService.getCalendarEvents();
      setEvents(eventsData.events);
    } catch (err: any) {
      setError(`Failed to load events: ${err.message}`);
    }
  };

  const createEvent = async () => {
    if (!newEvent.title || !newEvent.start || !newEvent.end) {
      setError('Title, start, and end times are required');
      return;
    }

    try {
      setLoading(true);
      setError('');
      const attendees = newEvent.attendees.split(',').map(email => email.trim()).filter(email => email);
      
      await apiService.createCalendarEvent({
        title: newEvent.title,
        start: newEvent.start,
        end: newEvent.end,
        attendees: attendees.length > 0 ? attendees : undefined
      });
      
      setNewEvent({ title: '', start: '', end: '', attendees: '' });
      loadEvents(); // Refresh events list
    } catch (err: any) {
      setError(`Failed to create event: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadEvents();
  }, []);

  const formatDateTime = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  return (
    <div className="component-section">
      <h3>📅 Calendar Component</h3>
      
      <div className="event-form">
        <h4>Create New Event:</h4>
        <input
          type="text"
          value={newEvent.title}
          onChange={(e) => setNewEvent({ ...newEvent, title: e.target.value })}
          placeholder="Event title"
          className="input-field"
        />
        <input
          type="datetime-local"
          value={newEvent.start}
          onChange={(e) => setNewEvent({ ...newEvent, start: e.target.value })}
          className="input-field"
        />
        <input
          type="datetime-local"
          value={newEvent.end}
          onChange={(e) => setNewEvent({ ...newEvent, end: e.target.value })}
          className="input-field"
        />
        <input
          type="text"
          value={newEvent.attendees}
          onChange={(e) => setNewEvent({ ...newEvent, attendees: e.target.value })}
          placeholder="Attendees (comma-separated emails)"
          className="input-field"
        />
        <button onClick={createEvent} disabled={loading}>
          {loading ? 'Creating...' : 'Create Event'}
        </button>
      </div>

      <div className="events-list">
        <h4>Calendar Events ({events.length}):</h4>
        <button onClick={loadEvents}>Refresh</button>
        {events.map((event: CalendarEvent) => (
          <div key={event.id} className="event-item">
            <strong>{event.title}</strong>
            <br />
            <strong>Start:</strong> {formatDateTime(event.start)}
            <br />
            <strong>End:</strong> {formatDateTime(event.end)}
            <br />
            {event.attendees && (
              <>
                <strong>Attendees:</strong> {event.attendees.join(', ')}
                <br />
              </>
            )}
          </div>
        ))}
      </div>

      {error && <div className="error-message">{error}</div>}
    </div>
  );
};

export default CalendarComponent;
