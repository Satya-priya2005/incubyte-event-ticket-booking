
import { useEffect, useState } from 'react'
import API from './api'

function App() {
  const [activeTab, setActiveTab] = useState('events')
  const [events, setEvents] = useState([])
  const [bookings, setBookings] = useState([])
  const [searchTerm, setSearchTerm] = useState('')

  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [minPrice, setMinPrice] = useState('')
  const [maxPrice, setMaxPrice] = useState('')

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [bookingError, setBookingError] = useState('')

  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  const [message, setMessage] = useState('')
  const [bookingMessage, setBookingMessage] = useState('')

  const [loggedIn, setLoggedIn] = useState(
    Boolean(localStorage.getItem('access'))
  )

  const [ticketCounts, setTicketCounts] = useState({})
  const [actionLoading, setActionLoading] = useState(false)

  const emptyEvent = {
    event_code: '',
    name: '',
    venue: '',
    category: '',
    date_time: '',
    ticket_price: '',
    available_seats: '',
  }

  const [eventForm, setEventForm] = useState(emptyEvent)
  const [editingEventId, setEditingEventId] = useState(null)
  const [adminMessage, setAdminMessage] = useState('')
  const [adminError, setAdminError] = useState('')
  const [seatInputs, setSeatInputs] = useState({})

  // Load events and apply filters
  const fetchEvents = async () => {
    try {
      const params = {}

      if (startDate) params.start_date = startDate
      if (endDate) params.end_date = endDate
      if (minPrice !== '') params.min_price = minPrice
      if (maxPrice !== '') params.max_price = maxPrice

      const hasFilters = Object.keys(params).length > 0

      const response = await API.get(
        hasFilters ? 'events/search' : 'events',
        { params }
      )

      setEvents(response.data)
      setError('')
    } catch (error) {
      setError(
        JSON.stringify(error.response?.data || 'Unable to load events.')
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchEvents()
  }, [startDate, endDate, minPrice, maxPrice])

  // Search by name, venue or category
  const filteredEvents = events.filter((event) => {
    const search = searchTerm.trim().toLowerCase()

    const details = [
      event.name,
      event.venue,
      event.category,
    ].join(' ').toLowerCase()

    return details.includes(search)
  })

  // Load bookings
  const fetchBookings = async () => {
    try {
      const response = await API.get('bookings/me')
      setBookings(response.data)
      setBookingError('')
    } catch {
      setBookingError('Unable to load bookings. Please log in again.')
    }
  }

  const openBookings = () => {
    setActiveTab('bookings')
    setBookingMessage('')
    setBookingError('')

    if (loggedIn) {
      fetchBookings()
    }
  }

  // Register
  const handleRegister = async (e) => {
    e.preventDefault()
    setMessage('')

    try {
      await API.post('auth/register', { username, email, password })

      setMessage('Registration successful! You can now log in.')
      setUsername('')
      setEmail('')
      setPassword('')
    } catch (error) {
      setMessage(JSON.stringify(error.response?.data || 'Registration failed.'))
    }
  }

  // Login
  const handleLogin = async (e) => {
    e.preventDefault()
    setMessage('')

    try {
      const response = await API.post('auth/login', {
        username,
        password,
      })

      localStorage.setItem('access', response.data.access)
      localStorage.setItem('refresh', response.data.refresh)

      API.defaults.headers.common['Authorization'] =
        `Bearer ${response.data.access}`

      setLoggedIn(true)
      setMessage('Login successful! Welcome to EventHub.')

      setUsername('')
      setPassword('')
    } catch (error) {
      setMessage(JSON.stringify(error.response?.data || 'Login failed.'))
    }
  }

  // Book tickets
  const handleBook = async (eventId) => {
    if (!loggedIn) {
      setMessage('Please log in before booking tickets.')
      setActiveTab('login')
      return
    }

    const tickets = Number(ticketCounts[eventId] || 1)

    if (!Number.isInteger(tickets) || tickets < 1) {
      setBookingMessage('Please enter at least 1 ticket.')
      return
    }

    setActionLoading(true)
    setBookingMessage('')

    try {
      await API.post(`events/${eventId}/book`, { tickets })

      setBookingMessage('Tickets booked successfully!')
      await fetchEvents()
      await fetchBookings()
    } catch (error) {
      setBookingMessage(JSON.stringify(error.response?.data || 'Booking failed.'))
    } finally {
      setActionLoading(false)
    }
  }

  // Cancel booking
  const handleCancel = async (bookingId) => {
    if (!window.confirm('Are you sure you want to cancel this booking?')) {
      return
    }

    setActionLoading(true)
    setBookingMessage('')

    try {
      await API.post(`bookings/${bookingId}/cancel`)

      setBookingMessage('Booking cancelled successfully!')
      await fetchBookings()
      await fetchEvents()
    } catch (error) {
      setBookingMessage(
        JSON.stringify(error.response?.data || 'Cancellation failed.')
      )
    } finally {
      setActionLoading(false)
    }
  }

  // Logout
  const handleLogout = () => {
    localStorage.removeItem('access')
    localStorage.removeItem('refresh')

    delete API.defaults.headers.common['Authorization']

    setLoggedIn(false)
    setBookings([])
    setMessage('You have logged out successfully.')
    setActiveTab('events')
  }

  // Update admin form fields
  const handleEventInput = (e) => {
    setEventForm({
      ...eventForm,
      [e.target.name]: e.target.value,
    })
  }

  // Reset admin form
  const resetEventForm = () => {
    setEventForm(emptyEvent)
    setEditingEventId(null)
  }

  // Add or update event
  const handleSaveEvent = async (e) => {
    e.preventDefault()
    setAdminMessage('')
    setAdminError('')
    setActionLoading(true)

    try {
      const data = {
        ...eventForm,
        date_time: new Date(eventForm.date_time).toISOString(),
        ticket_price: Number(eventForm.ticket_price),
        available_seats: Number(eventForm.available_seats),
      }

      if (editingEventId) {
        await API.put(`events/${editingEventId}`, data)
        setAdminMessage('Event updated successfully!')
      } else {
        await API.post('events', data)
        setAdminMessage('Event added successfully!')
      }

      resetEventForm()
      await fetchEvents()
    } catch (error) {
      setAdminError(
        JSON.stringify(error.response?.data || 'Unable to save event. Check admin permissions.')
      )
    } finally {
      setActionLoading(false)
    }
  }

  // Edit event
  const handleEditEvent = (event) => {
    setEditingEventId(event.id)

    setEventForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      date_time: new Date(event.date_time).toISOString().slice(0, 16),
      ticket_price: event.ticket_price,
      available_seats: event.available_seats,
    })

    setAdminMessage('')
    setAdminError('')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  // Delete event
  const handleDeleteEvent = async (eventId) => {
    if (!window.confirm('Are you sure you want to delete this event?')) {
      return
    }

    setAdminMessage('')
    setAdminError('')
    setActionLoading(true)

    try {
      await API.delete(`events/${eventId}`)
      setAdminMessage('Event deleted successfully!')
      await fetchEvents()
    } catch (error) {
      setAdminError(
        JSON.stringify(error.response?.data || 'Unable to delete event. Check admin permissions.')
      )
    } finally {
      setActionLoading(false)
    }
  }

  // Add seats
  const handleAddSeats = async (eventId) => {
    const seats = Number(seatInputs[eventId])

    if (!Number.isInteger(seats) || seats < 1) {
      setAdminError('Please enter a valid number of seats.')
      return
    }

    setAdminMessage('')
    setAdminError('')
    setActionLoading(true)

    try {
      await API.post(`events/${eventId}/add-seats`, { seats })
      setAdminMessage('Seats added successfully!')
      setSeatInputs({
        ...seatInputs,
        [eventId]: '',
      })
      await fetchEvents()
    } catch (error) {
      setAdminError(
        JSON.stringify(error.response?.data || 'Unable to add seats. Check admin permissions.')
      )
    } finally {
      setActionLoading(false)
    }
  }

  // Clear all filters
  const clearFilters = () => {
    setSearchTerm('')
    setStartDate('')
    setEndDate('')
    setMinPrice('')
    setMaxPrice('')
  }

  return (
    <div className="min-h-screen bg-slate-50">

      {/* Header */}
      <header className="bg-indigo-700 text-white px-8 py-5">
        <h1 className="text-2xl font-bold">EventHub</h1>
        <p className="text-indigo-200">Discover. Book. Experience.</p>
      </header>

      {/* Navigation */}
      <nav className="bg-white border-b px-8 py-4 flex gap-6 flex-wrap">
        <button onClick={() => setActiveTab('events')}>
          Upcoming Events
        </button>

        <button onClick={openBookings}>
          My Bookings
        </button>

        {loggedIn && (
          <button onClick={() => {
            setActiveTab('admin')
            setAdminMessage('')
            setAdminError('')
          }}>
            Admin Management
          </button>
        )}

        {!loggedIn && (
          <>
            <button onClick={() => {
              setMessage('')
              setActiveTab('login')
            }}>
              Login
            </button>

            <button onClick={() => {
              setMessage('')
              setActiveTab('register')
            }}>
              Register
            </button>
          </>
        )}

        {loggedIn && (
          <button onClick={handleLogout}>
            Logout
          </button>
        )}
      </nav>

      <main className="max-w-6xl mx-auto p-4 sm:p-8">

        {/* Upcoming Events */}
        {activeTab === 'events' && (
          <section>
            <h2 className="text-3xl font-bold mb-3">Upcoming Events</h2>

            <p className="text-slate-600">
              Discover exciting events and book your tickets.
            </p>

            {/* Search and Filters */}
            <div className="mt-6 space-y-3">

              <input
                type="text"
                placeholder="Search by event name, venue or category..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full border border-slate-300 rounded-lg p-3 bg-white"
              />

              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">

                <div>
                  <label className="block mb-1">Start date</label>
                  <input
                    type="date"
                    value={startDate}
                    onChange={(e) => setStartDate(e.target.value)}
                    className="w-full border rounded-lg p-3 bg-white"
                  />
                </div>

                <div>
                  <label className="block mb-1">End date</label>
                  <input
                    type="date"
                    min={startDate || undefined}
                    value={endDate}
                    onChange={(e) => setEndDate(e.target.value)}
                    className="w-full border rounded-lg p-3 bg-white"
                  />
                </div>

                <div>
                  <label className="block mb-1">Minimum price (₹)</label>
                  <input
                    type="number"
                    min="0"
                    placeholder="Minimum price"
                    value={minPrice}
                    onChange={(e) => setMinPrice(e.target.value)}
                    className="w-full border rounded-lg p-3 bg-white"
                  />
                </div>

                <div>
                  <label className="block mb-1">Maximum price (₹)</label>
                  <input
                    type="number"
                    min="0"
                    placeholder="Maximum price"
                    value={maxPrice}
                    onChange={(e) => setMaxPrice(e.target.value)}
                    className="w-full border rounded-lg p-3 bg-white"
                  />
                </div>

              </div>

              <button
                onClick={clearFilters}
                className="text-indigo-700 underline"
              >
                Clear all filters
              </button>

            </div>

            {loading && <p className="mt-6">Loading events...</p>}

            {error && <p className="mt-6 text-red-600">{error}</p>}

            {!loading && !error && filteredEvents.length === 0 && (
              <div className="mt-8 bg-white rounded-xl shadow-sm p-8 text-center">
                <h3 className="text-xl font-semibold">
                  No matching events found
                </h3>
                <p className="text-slate-500 mt-2">
                  Try changing your filters.
                </p>
              </div>
            )}

            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3 mt-8">
              {filteredEvents.map((event) => (
                <div key={event.id} className="bg-white rounded-xl shadow-sm p-6">
                  <h3 className="text-xl font-bold">{event.name}</h3>
                  <p className="text-slate-600 mt-2">{event.venue}</p>
                  <p className="text-slate-600">{event.category}</p>

                  <p className="mt-3">
                    Date: {new Date(event.date_time).toLocaleString('en-IN')}
                  </p>

                  <p>Ticket price: ₹{event.ticket_price}</p>
                  <p>Available seats: {event.available_seats}</p>

                  <div className="mt-4">
                    <label className="block mb-2">Number of tickets</label>
                    <input
                      type="number"
                      min="1"
                      max={event.available_seats}
                      value={ticketCounts[event.id] || 1}
                      onChange={(e) =>
                        setTicketCounts({
                          ...ticketCounts,
                          [event.id]: e.target.value,
                        })
                      }
                      className="w-full border rounded-lg p-2"
                    />
                  </div>

                  <button
                    onClick={() => handleBook(event.id)}
                    disabled={
                      actionLoading ||
                      event.available_seats < 1 ||
                      new Date(event.date_time) <= new Date()
                    }
                    className="w-full mt-4 bg-indigo-700 text-white rounded-lg p-3 disabled:bg-gray-400"
                  >
                    {event.available_seats < 1
                      ? 'Sold Out'
                      : new Date(event.date_time) <= new Date()
                        ? 'Event Started'
                        : 'Book Tickets'}
                  </button>
                </div>
              ))}
            </div>

            {bookingMessage && (
              <p className="mt-6 break-words">{bookingMessage}</p>
            )}
          </section>
        )}

        {/* Registration */}
        {activeTab === 'register' && (
          <section className="max-w-md mx-auto bg-white p-8 rounded-xl shadow-sm">
            <h2 className="text-3xl font-bold mb-6">Create Account</h2>

            <form onSubmit={handleRegister} className="space-y-4">
              <input
                type="text"
                placeholder="Enter username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                className="w-full border rounded-lg p-3"
              />

              <input
                type="email"
                placeholder="Enter email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="w-full border rounded-lg p-3"
              />

              <input
                type="password"
                placeholder="Enter password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full border rounded-lg p-3"
              />

              <button
                type="submit"
                className="w-full bg-indigo-700 text-white rounded-lg p-3"
              >
                Register
              </button>
            </form>

            {message && <p className="mt-4 break-words">{message}</p>}
          </section>
        )}

        {/* Login */}
        {activeTab === 'login' && (
          <section className="max-w-md mx-auto bg-white p-8 rounded-xl shadow-sm">
            <h2 className="text-3xl font-bold mb-6">Login</h2>

            <form onSubmit={handleLogin} className="space-y-4">
              <input
                type="text"
                placeholder="Enter username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                className="w-full border rounded-lg p-3"
              />

              <input
                type="password"
                placeholder="Enter password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full border rounded-lg p-3"
              />

              <button
                type="submit"
                className="w-full bg-indigo-700 text-white rounded-lg p-3"
              >
                Login
              </button>
            </form>

            {message && <p className="mt-4 break-words">{message}</p>}
          </section>
        )}

        {/* My Bookings */}
        {activeTab === 'bookings' && (
          <section>
            <h2 className="text-3xl font-bold">My Bookings</h2>

            {!loggedIn && (
              <p className="mt-4 text-red-600">
                Please log in to view your bookings.
              </p>
            )}

            {loggedIn && bookingError && (
              <p className="mt-4 text-red-600">{bookingError}</p>
            )}

            {loggedIn && bookings.length === 0 && !bookingError && (
              <div className="mt-6 bg-white rounded-xl shadow-sm p-8 text-center">
                <h3 className="text-xl font-semibold">No bookings yet</h3>
                <p className="text-slate-500 mt-2">
                  Book an event to see it here.
                </p>
              </div>
            )}

            {loggedIn && bookings.length > 0 && (
              <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3 mt-8">
                {bookings.map((booking) => (
                  <div key={booking.id} className="bg-white rounded-xl shadow-sm p-6">
                    <h3 className="text-xl font-bold">{booking.event.name}</h3>
                    <p className="mt-2">Venue: {booking.event.venue}</p>
                    <p>Tickets: {booking.tickets}</p>
                    <p>Total price: ₹{booking.total_price}</p>

                    <p>
                      Booking date:{' '}
                      {new Date(booking.booking_date).toLocaleString('en-IN')}
                    </p>

                    <p className="mt-2">
                      Status:{' '}
                      <span className={
                        booking.status === 'confirmed'
                          ? 'text-green-600 font-semibold'
                          : 'text-red-600 font-semibold'
                      }>
                        {booking.status}
                      </span>
                    </p>

                    {booking.status === 'confirmed' && (
                      <button
                        onClick={() => handleCancel(booking.id)}
                        disabled={actionLoading}
                        className="w-full mt-4 bg-red-600 text-white rounded-lg p-3 disabled:bg-gray-400"
                      >
                        Cancel Booking
                      </button>
                    )}
                  </div>
                ))}
              </div>
            )}

            {bookingMessage && (
              <p className="mt-6 break-words">{bookingMessage}</p>
            )}
          </section>
        )}

        {/* Admin Management */}
        {activeTab === 'admin' && loggedIn && (
          <section>
            <h2 className="text-3xl font-bold mb-2">Admin Management</h2>

            <p className="text-slate-600 mb-6">
              Add, update, delete events and manage available seats.
              Admin account required.
            </p>

            {adminMessage && (
              <p className="mb-4 text-green-700 break-words">{adminMessage}</p>
            )}

            {adminError && (
              <p className="mb-4 text-red-600 break-words">{adminError}</p>
            )}

            {/* Add or Edit Event Form */}
            <div className="bg-white rounded-xl shadow-sm p-6 mb-8">
              <h3 className="text-xl font-bold mb-5">
                {editingEventId ? 'Edit Event' : 'Add New Event'}
              </h3>

              <form onSubmit={handleSaveEvent} className="grid gap-4 sm:grid-cols-2">
                <input
                  name="event_code"
                  placeholder="Event code (example: EVT002)"
                  value={eventForm.event_code}
                  onChange={handleEventInput}
                  required
                  className="border rounded-lg p-3"
                />

                <input
                  name="name"
                  placeholder="Event name"
                  value={eventForm.name}
                  onChange={handleEventInput}
                  required
                  className="border rounded-lg p-3"
                />

                <input
                  name="venue"
                  placeholder="Venue"
                  value={eventForm.venue}
                  onChange={handleEventInput}
                  required
                  className="border rounded-lg p-3"
                />

                <input
                  name="category"
                  placeholder="Category"
                  value={eventForm.category}
                  onChange={handleEventInput}
                  required
                  className="border rounded-lg p-3"
                />

                <div>
                  <label className="block mb-2">Event date and time</label>
                  <input
                    type="datetime-local"
                    name="date_time"
                    value={eventForm.date_time}
                    onChange={handleEventInput}
                    required
                    className="w-full border rounded-lg p-3"
                  />
                </div>

                <input
                  type="number"
                  name="ticket_price"
                  placeholder="Ticket price"
                  min="0"
                  step="0.01"
                  value={eventForm.ticket_price}
                  onChange={handleEventInput}
                  required
                  className="border rounded-lg p-3"
                />

                <input
                  type="number"
                  name="available_seats"
                  placeholder="Available seats"
                  min="0"
                  value={eventForm.available_seats}
                  onChange={handleEventInput}
                  required
                  className="border rounded-lg p-3"
                />

                <div className="flex flex-wrap gap-3 sm:col-span-2">
                  <button
                    type="submit"
                    disabled={actionLoading}
                    className="bg-indigo-700 text-white rounded-lg p-3 disabled:bg-gray-400"
                  >
                    {editingEventId ? 'Update Event' : 'Add Event'}
                  </button>

                  {editingEventId && (
                    <button
                      type="button"
                      onClick={resetEventForm}
                      className="bg-gray-200 rounded-lg p-3"
                    >
                      Cancel Edit
                    </button>
                  )}
                </div>
              </form>
            </div>

            {/* Manage Existing Events */}
            <h3 className="text-xl font-bold mb-4">Manage Existing Events</h3>

            {events.length === 0 && (
              <p>No upcoming events available.</p>
            )}

            <div className="grid gap-6 sm:grid-cols-2">
              {events.map((event) => (
                <div key={event.id} className="bg-white rounded-xl shadow-sm p-6">
                  <h4 className="text-lg font-bold">{event.name}</h4>
                  <p className="text-slate-600">{event.venue}</p>
                  <p>Event code: {event.event_code}</p>
                  <p>Available seats: {event.available_seats}</p>

                  <div className="flex flex-wrap gap-2 mt-4">
                    <button
                      onClick={() => handleEditEvent(event)}
                      className="bg-amber-500 text-white rounded-lg px-4 py-2"
                    >
                      Edit
                    </button>

                    <button
                      onClick={() => handleDeleteEvent(event.id)}
                      disabled={actionLoading}
                      className="bg-red-600 text-white rounded-lg px-4 py-2 disabled:bg-gray-400"
                    >
                      Delete
                    </button>
                  </div>

                  <div className="mt-5 border-t pt-4">
                    <label className="block mb-2 font-semibold">
                      Add more seats
                    </label>

                    <div className="flex flex-wrap gap-2">
                      <input
                        type="number"
                        min="1"
                        placeholder="Number of seats"
                        value={seatInputs[event.id] || ''}
                        onChange={(e) =>
                          setSeatInputs({
                            ...seatInputs,
                            [event.id]: e.target.value,
                          })
                        }
                        className="w-full sm:flex-1 border rounded-lg p-2"
                      />

                      <button
                        onClick={() => handleAddSeats(event.id)}
                        disabled={actionLoading}
                        className="bg-indigo-700 text-white rounded-lg px-4 py-2 disabled:bg-gray-400"
                      >
                        Add Seats
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

      </main>
    </div>
  )
}

export default App
