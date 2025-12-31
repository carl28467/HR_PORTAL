class GoogleCalendarSyncService:
    """
    Service to handle one-way sync from System to Google Calendar.
    And read-only import from Google to System.
    """
    
    def sync_reminders_to_google(self, user):
        """
        Push CalendarReminders to Google Calendar.
        """
        # Logic to fetch user's OAuth token
        # Fetch reminders
        # For each reminder, create/update event in Google
        pass

    def sync_events_to_google(self, user):
        """
        Push CalendarEvents to Google Calendar.
        """
        pass
        
    def import_google_events(self, user):
        """
        Import events from Google to System as read-only.
        """
        pass
