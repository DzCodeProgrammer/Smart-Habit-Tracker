# Smart Habit Tracker 📋

A modern, native Python desktop application for tracking daily habits with an intuitive calendar-based interface. Built with Tkinter and SQLite.

## Features ✨

- 📅 **Interactive Calendar View** - Visualize your habit completions on a monthly calendar
- ✅ **Easy Completion Tracking** - Click to mark habits as complete/incomplete
- 📊 **Detailed Statistics** - Track streaks, total completions, and completion rates
- 💾 **Persistent Storage** - SQLite database for reliable data persistence
- 📤 **Export to CSV** - Export your habit data for analysis or backup
- 🎨 **Modern UI** - Clean, professional interface with color-coded themes
- ⚡ **Fast & Lightweight** - No external dependencies beyond Python stdlib

## Statistics Tracked 📈

For each habit, the app automatically calculates:
- **Total Completions** - How many times you've completed the habit
- **Current Streak** - How many consecutive days you've maintained the habit
- **Longest Streak** - Your personal best streak
- **30-Day Completion Rate** - Percentage of days completed in the last 30 days

## System Requirements 🖥️

- Python 3.8 or higher
- Tkinter (usually included with Python)
- SQLite3 (included with Python)
- Windows, macOS, or Linux

## Installation 🚀

1. Clone or download this project
2. No additional dependencies needed - uses only Python standard library

## Usage 🎯

### Running the Application

```bash
python main.py
```

### Creating a New Habit

1. Click the **✚ Add Habit** button
2. Enter the habit name (e.g., "Read Quran", "Exercise", "Meditate")
3. Specify the frequency (e.g., "daily", "weekly")

### Tracking Completions

1. Select a habit from the left panel
2. Click on dates in the calendar to mark them as complete (✓) or incomplete (○)
3. Statistics update automatically

### Viewing Statistics

- Select any habit to see detailed stats
- Stats include current streak, longest streak, and completion rates
- Highlighted today's date in light blue for quick reference

### Exporting Data

1. Click **⬇ Export CSV** button
2. Choose a location to save the file
3. Exported file includes:
   - Habit ID and name
   - Frequency and creation date
   - Total completions
   - Current and longest streaks
   - All completion dates

### Deleting a Habit

1. Select the habit from the list
2. Click **🗑 Delete** button
3. Confirm the deletion (removes habit and all its history)

## Keyboard Shortcuts ⌨️

- Use arrow keys in the habit list to navigate
- Enter the desired month in format `YYYY-MM` and click "Go" to jump to a specific month

## File Structure 📁

```
Smart Habit Tracker/
├── main.py           # Main application file
├── habits.db         # SQLite database (created on first run)
└── README.md         # This file
```

## Database Schema 🗄️

The application uses two main tables:

### habits
- `id` - Primary key
- `name` - Habit name
- `frequency` - Daily/Weekly/etc
- `created` - Creation timestamp

### completions
- `id` - Primary key
- `habit_id` - Foreign key to habits
- `date` - Completion date (ISO format)

## Color Scheme 🎨

- **Primary**: Professional Blue (#2E86AB)
- **Secondary**: Elegant Purple (#A23B72)
- **Success**: Vibrant Green (#06A77D)
- **Background**: Light Gray (#F5F5F5)
- **Text**: Dark Charcoal (#2C3E50)

## Tips for Success 💡

1. **Start Small** - Begin with 1-3 habits to build consistency
2. **Set Realistic Goals** - Choose habits you can realistically complete daily
3. **Check Regularly** - Review your stats weekly to stay motivated
4. **Use Streaks** - Try to maintain your current streak for motivation
5. **Export & Analyze** - Periodically export your data to see long-term trends

## Troubleshooting 🔧

**Issue**: Application doesn't start
- **Solution**: Make sure you have Python 3.8+ installed and Tkinter is available

**Issue**: Database errors
- **Solution**: Delete `habits.db` and restart the application to create a fresh database

**Issue**: UI looks pixelated or scaling issues
- **Solution**: This is a known Tkinter limitation on some systems; restart the application

## Future Enhancements 🚀

Potential features for future versions:
- Habit notifications/reminders
- Multiple user profiles
- Data visualization charts
- Habit templates/presets
- Dark mode theme
- Mobile app sync

## License 📝

This project is open source and available for personal and educational use.

## Author ✍️

Created as a practical habit tracking solution with a focus on simplicity and effectiveness.

---

**Happy Habit Tracking!** 🎉