# Pronunciation Mirror (Telaffuz Aynası)

![Pronunciation Mirror](https://img.shields.io/badge/Status-Production%20Ready-green)
![Python](https://img.shields.io/badge/Python-3.10--3.12-blue)
![Flask](https://img.shields.io/badge/Flask-2.3.3-lightgrey)
![React](https://img.shields.io/badge/React-18-blue)
![Offline](https://img.shields.io/badge/Offline-100%25-success)

**Offline English Pronunciation Feedback Application for Turkish Learners**

A fully offline web application that provides real-time pronunciation feedback for English learners, specifically designed for Turkish speakers. Uses Vosk for speech recognition, Flask for the backend API, and React for an intuitive frontend interface.

---

## Features

### 🎯 Core Functionality
- **100% Offline Operation** - All speech recognition happens locally using Vosk
- **Real-time Feedback** - Get instant pronunciation analysis with detailed word-level scores
- **Turkish Learner Focused** - Specific tips for common pronunciation challenges faced by Turkish speakers
- **Word-by-Word Analysis** - Visual color-coded feedback for each word (Green: Excellent, Yellow: Good, Red: Needs Work)
- **Practice History** - Track your progress over time with session history
- **Statistics Dashboard** - View your average score, best score, and total practice sessions

### 🎤 Audio Features
- Browser-based audio recording (up to 8 seconds)
- Multiple audio format support (WebM, MP4, OGG)
- Audio playback before analysis
- Automatic microphone permission handling

### 📊 Analysis Features
- Word Error Rate (WER) calculation
- Confidence scores for each word
- Pronunciation accuracy percentage (0-100%)
- Pattern-based feedback for problematic sounds

### 🇹🇷 Turkish Learner Support
Specific feedback for common pronunciation challenges:
- **"th" sounds** (/θ/, /ð/) - Often pronounced as 't' or 'd'
- **"w" sound** (/w/) - Confused with 'v'
- **Short vs Long "i"** (/ɪ/ vs /iː/)
- **English "r"** - Not rolled like Turkish 'r'
- **"v" sound** - Proper upper teeth to lower lip placement

---

## Technology Stack

### Backend
- **Python 3.10-3.12** - Core language (3.13 not yet supported)
- **Flask 2.3.3** - Web framework
- **Vosk 0.3.45** - Offline speech recognition
- **JiWER 3.0.3** - Word Error Rate calculation
- **SQLite3** - Database for session tracking
- **SoundFile & NumPy** - Audio processing

### Frontend
- **React 18** - UI framework
- **Tailwind CSS** - Styling
- **Lucide Icons** - Icon library
- **MediaRecorder API** - Browser audio recording

---

## Project Structure

```
pronunciation-mirror/
├── app.py                      # Flask backend server
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── .gitignore                  # Git ignore file
├── src/
│   ├── __init__.py            # Package initialization
│   ├── speech_processor.py    # Vosk speech recognition
│   ├── feedback_generator.py  # Turkish learner feedback logic
│   └── database.py            # SQLite session tracking
├── static/
│   ├── index.html             # React app container
│   └── app.js                 # React frontend code
├── models/
│   └── vosk-en-us/            # Vosk English model (download separately)
├── data/                       # SQLite database (auto-created)
│   └── pronunciation.db
└── uploads/                    # Temporary audio files (auto-created)
```

---

## Installation

### Prerequisites
- **Python 3.10, 3.11, or 3.12** (Python 3.13 not yet supported due to package compatibility)
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Edge)
- Microphone

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/pronunciation-mirror.git
cd pronunciation-mirror
```

### Step 2: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Download Vosk Model

**Option 1: Small Model (Fast, ~40MB)**
```bash
wget https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip
unzip vosk-model-small-en-us-0.15.zip -d models/
mv models/vosk-model-small-en-us-0.15 models/vosk-en-us
rm vosk-model-small-en-us-0.15.zip
```

**Option 2: Large Model (More Accurate, ~1.8GB)**
```bash
wget https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip
unzip vosk-model-en-us-0.22.zip -d models/
mv models/vosk-model-en-us-0.22 models/vosk-en-us
rm vosk-model-en-us-0.22.zip
```

**Manual Download:**
1. Visit https://alphacephei.com/vosk/models
2. Download an English model (recommended: `vosk-model-small-en-us-0.15`)
3. Extract to `models/vosk-en-us/`

### Step 4: Run the Application

```bash
python app.py
```

### Step 5: Open in Browser

Navigate to: **http://localhost:5000**

---

## Usage Guide

### 1. Select or Enter a Target Sentence
- Choose from 5 sample sentences in the dropdown
- Or enter your own custom sentence

### 2. Record Your Pronunciation
- Click the blue microphone button
- Speak clearly into your microphone
- Recording automatically stops after 8 seconds
- Or click again to stop manually

### 3. Play Back Your Recording (Optional)
- Use the audio player to hear what you recorded
- Re-record if needed

### 4. Analyze Your Pronunciation
- Click the green "Analyze" button
- Wait a few seconds for analysis

### 5. Review Results
- **Score**: Overall pronunciation accuracy (0-100%)
- **Word Analysis**: Each word is color-coded:
  - 🟢 Green: Excellent (80%+ confidence)
  - 🟡 Yellow: Good (60-80% confidence)
  - 🔴 Red: Needs Work (<60% confidence)
- **Tips**: Specific pronunciation advice based on your performance

### 6. Track Progress
- View your recent sessions in the sidebar
- Check your average score and best score
- Practice regularly to improve!

---

## API Endpoints

### `POST /api/analyze`
Analyze pronunciation from audio file.

**Request:**
- Form data: `audio` (file), `target_sentence` (string)

**Response:**
```json
{
  "success": true,
  "analysis": {
    "recognized_text": "the weather is beautiful today",
    "recognized_words": [
      {"word": "the", "confidence": 0.95, "matched": true},
      ...
    ],
    "wer": 0.0,
    "score": 95.5
  },
  "feedback": [
    {"type": "success", "message": "Excellent! Your pronunciation is very good."},
    ...
  ]
}
```

### `GET /api/history?limit=10`
Get recent practice sessions.

**Response:**
```json
{
  "success": true,
  "history": [
    {
      "id": 1,
      "timestamp": "2025-10-29T12:34:56",
      "target_sentence": "The weather is beautiful today",
      "recognized_text": "the weather is beautiful today",
      "wer": 0.0,
      "score": 95.5,
      "word_count": 5
    },
    ...
  ]
}
```

### `GET /api/stats`
Get user statistics.

**Response:**
```json
{
  "success": true,
  "stats": {
    "total_sessions": 25,
    "average_score": 82.3,
    "best_score": 98.5,
    "total_words": 125,
    "average_wer": 0.15
  }
}
```

---

## Configuration

### Change Port
Edit `app.py`:
```python
app.run(host='0.0.0.0', port=5000)  # Change 5000 to your desired port
```

### Adjust Recording Length
Edit `static/app.js`:
```javascript
if (newTime >= 8) {  // Change 8 to desired seconds
    stopRecording();
}
```

### Modify Confidence Threshold
Edit `src/feedback_generator.py`:
```python
CONFIDENCE_THRESHOLD = 0.7  # Change to adjust sensitivity
```

---

## Troubleshooting

### Vosk Model Not Found
**Error:** `FileNotFoundError: Vosk model not found`

**Solution:**
1. Ensure the model is in `models/vosk-en-us/`
2. Check that the directory contains model files (am/, graph/, etc.)
3. Re-download the model if needed

### Microphone Permission Denied
**Error:** "Microphone permission denied"

**Solution:**
1. Click the lock icon in your browser's address bar
2. Allow microphone access
3. Refresh the page

### No Speech Detected
**Issue:** Analysis returns empty recognized text

**Solution:**
1. Speak louder and more clearly
2. Check microphone is working (test in system settings)
3. Ensure you're recording for at least 1-2 seconds
4. Try using a different browser

### Audio Format Not Supported
**Issue:** Browser can't record audio

**Solution:**
1. Try a different browser (Chrome recommended)
2. Update your browser to the latest version
3. Check browser compatibility with MediaRecorder API

### Database Errors
**Issue:** Sessions not saving

**Solution:**
1. Check write permissions for `data/` directory
2. Delete `data/pronunciation.db` and restart (data will be lost)
3. Check disk space

---

## Browser Compatibility

| Browser | Supported | Notes |
|---------|-----------|-------|
| Chrome 90+ | ✅ Yes | Recommended |
| Firefox 88+ | ✅ Yes | Good |
| Edge 90+ | ✅ Yes | Good |
| Safari 14+ | ⚠️ Partial | Some audio format issues |
| Opera 76+ | ✅ Yes | Good |

---

## Performance

- **Model Loading:** 2-5 seconds (one-time at startup)
- **Audio Processing:** 1-3 seconds for 8-second clips
- **Database Operations:** <100ms
- **Memory Usage:** ~500MB with small model, ~2GB with large model

---

## Privacy & Security

- ✅ **100% Offline** - No data sent to external servers
- ✅ **Local Storage** - All data stored locally in SQLite
- ✅ **No Tracking** - No analytics or tracking code
- ✅ **Open Source** - Full transparency of code

---

## Common Pronunciation Patterns

### For Turkish Learners

| Sound | Common Mistake | Correct Pronunciation | Tip |
|-------|----------------|----------------------|-----|
| "th" /θ/ | "t" or "d" | Tongue between teeth | Place tongue between teeth, blow air |
| "w" /w/ | "v" | Round lips | Round lips, don't touch teeth to lip |
| Short "i" /ɪ/ | Long "i" /iː/ | Relaxed, short | "bit" vs "beat" - keep it short |
| "r" /ɹ/ | Rolled "r" | Curled tongue | Curl tongue back, don't roll |
| "v" /v/ | "w" or "f" | Teeth to lip | Upper teeth touch lower lip |

---

## Development

### Running in Development Mode
```bash
export FLASK_ENV=development
python app.py
```

### Testing Backend Separately
```bash
# Test speech processor
python -c "from src.speech_processor import SpeechProcessor; sp = SpeechProcessor(); print('OK')"

# Test database
python -c "from src.database import Database; db = Database(); print('OK')"
```

### Logging
Check `app.py` for logging configuration. Logs are printed to console.

---

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## Future Enhancements

- [ ] Multiple language support (load different Vosk models)
- [ ] IPA (International Phonetic Alphabet) display
- [ ] Phoneme-level analysis
- [ ] Recording speed adjustment (slow/fast playback)
- [ ] Sentence difficulty levels (beginner/intermediate/advanced)
- [ ] Achievement badges and gamification
- [ ] Export session data as CSV
- [ ] Comparison with native speaker recordings
- [ ] Progress graphs and charts
- [ ] Custom vocabulary lists
- [ ] Mobile app version

---

## License

MIT License - See LICENSE file for details

---

## Credits

- **Vosk** - Speech recognition engine (https://alphacephei.com/vosk/)
- **Flask** - Python web framework
- **React** - JavaScript UI library
- **Tailwind CSS** - Utility-first CSS framework
- **Lucide** - Icon library

---

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Email: support@pronunciationmirror.com (if applicable)

---

## Acknowledgments

This project was created to help Turkish learners improve their English pronunciation through practice and immediate feedback. Special thanks to the Vosk team for providing an excellent offline speech recognition engine.

---

**Happy Practicing! İyi Çalışmalar! 🎤**
