# Acharya Frontend

A modern, responsive web interface for Acharya AI Career Mentor built with pure HTML, CSS, and JavaScript.

## Features

### 🎤 Voice & Text Chat
- Real-time conversation with AI mentor
- Voice recording with push-to-talk interface
- Text-to-speech responses
- Clean, intuitive chat interface

### 👤 Student Profile
- Create and manage your profile
- Track interests and skills
- Set career goals
- View conversation statistics

### 💼 Career Simulation
- Interactive job interview practice
- Multiple scenario types (interview, project, presentation, problem-solving)
- Difficulty levels (beginner, intermediate, advanced)
- Real-time feedback and performance scoring

### 🗺️ Career Roadmap
- Generate personalized career roadmaps
- Timeline-based milestone planning
- Skill progression tracking
- Download as PDF or email

### 📊 Job Market Trends
- Real-time job market data
- Salary insights
- Top skills required
- Hiring companies information

## Getting Started

### Prerequisites
- Acharya backend running on `http://localhost:8000`
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Installation

1. The frontend files are already in the `frontend/` directory:
   - `index.html` - Main application
   - `styles.css` - Styling
   - `app.js` - Application logic

2. **Option 1: Open directly in browser**
   ```bash
   # Windows
   start frontend/index.html
   
   # macOS
   open frontend/index.html
   
   # Linux
   xdg-open frontend/index.html
   ```

3. **Option 2: Use a local web server (recommended)**
   ```bash
   # Using Python
   cd frontend
   python -m http.server 8080
   
   # Then open http://localhost:8080 in your browser
   ```

   ```bash
   # Using Node.js http-server
   npx http-server frontend -p 8080
   
   # Then open http://localhost:8080 in your browser
   ```

4. **Option 3: Use VS Code Live Server**
   - Install "Live Server" extension in VS Code
   - Right-click on `index.html`
   - Select "Open with Live Server"

## Usage

### Chat Interface
1. Navigate to the **Chat** tab
2. Type a message or hold the microphone button to record
3. Acharya will respond with career guidance
4. Voice responses will play automatically (if TTS is enabled)

### Profile Setup
1. Click the **Profile** tab
2. Fill in your information:
   - Name and email
   - Age and education level
   - Interests and skills
   - Career goals
3. Click "Save Profile"
4. Your profile is stored locally and synced with the backend

### Career Simulation
1. Go to the **Simulation** tab
2. Enter your target role (e.g., "Software Engineer")
3. Select scenario type and difficulty
4. Click "Start Simulation"
5. Respond to questions and receive feedback
6. Click "End" to see final evaluation

### Generate Roadmap
1. Navigate to **Roadmap** tab
2. Enter your career goal
3. Set timeline in months
4. Click "Generate Roadmap"
5. Review milestones and skills
6. Download as PDF or email to yourself

### View Job Trends
1. Go to **Trends** tab
2. Enter job title (e.g., "Data Scientist")
3. Select location (default: India)
4. Click "Search Trends"
5. View job count, salary data, and required skills

## API Configuration

The frontend connects to the backend API at `http://localhost:8000/api` by default.

To change the API URL, edit `app.js`:
```javascript
const API_BASE_URL = 'http://your-backend-url:8000/api';
```

## Browser Compatibility

- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Edge 90+

**Note:** Voice recording requires HTTPS or localhost for security reasons.

## Features Overview

### Voice Recording
- Uses Web Audio API
- Push-to-talk interface (hold button to record)
- Automatic transcription via Whisper API
- Visual recording indicator

### Responsive Design
- Mobile-friendly interface
- Adaptive layouts
- Touch-optimized controls
- Dark mode theme

### State Management
- Session persistence
- Local storage for profiles
- Automatic reconnection
- Error handling with toast notifications

## Troubleshooting

### "Disconnected" Status
- Ensure the backend is running on `http://localhost:8000`
- Check browser console for errors
- Verify CORS settings in backend

### Microphone Not Working
- Grant microphone permissions in browser
- Use HTTPS or localhost
- Check browser compatibility

### API Errors
- Verify backend is running: `curl http://localhost:8000/health`
- Check network tab in developer tools
- Ensure API keys are configured in backend `.env`

### Styling Issues
- Clear browser cache (Ctrl+Shift+R or Cmd+Shift+R)
- Ensure `styles.css` is loading
- Check browser console for CSS errors

## Development

### File Structure
```
frontend/
├── index.html      # Main HTML structure
├── styles.css      # All styling and animations
├── app.js          # Application logic and API calls
└── README.md       # This file
```

### Making Changes

1. **HTML Changes**: Edit `index.html`
   - Add new sections or modify structure
   - Ensure IDs match JavaScript selectors

2. **Style Changes**: Edit `styles.css`
   - Use CSS variables for colors
   - Follow existing naming conventions
   - Test responsive breakpoints

3. **Logic Changes**: Edit `app.js`
   - Update API endpoints as needed
   - Add error handling for new features
   - Maintain state management patterns

### Testing
- Test all features in different browsers
- Verify responsive design on mobile
- Check console for errors
- Test with backend API

## Security Notes

- API calls use CORS-enabled endpoints
- No sensitive data stored in browser (except profile in localStorage)
- Voice recordings are temporary and not stored
- Use HTTPS in production for secure communication

## Performance

- Lazy loading of content
- Efficient DOM manipulation
- Debounced API calls
- Optimized animations
- Minimal dependencies (no frameworks)

## Accessibility

- Semantic HTML structure
- ARIA labels for screen readers
- Keyboard navigation support
- High contrast color scheme
- Readable font sizes

## Future Enhancements

- [ ] Multi-language support
- [ ] Dark/Light theme toggle
- [ ] Offline mode with service workers
- [ ] WebRTC for real-time voice chat
- [ ] Advanced analytics dashboard
- [ ] Export conversation history
- [ ] Calendar integration for roadmap
- [ ] Social sharing features

## Support

For issues or questions:
1. Check the backend logs
2. Review browser console errors
3. Verify API endpoints are accessible
4. Ensure all dependencies are installed

## License

Part of the Acharya AI Career Mentor project.
