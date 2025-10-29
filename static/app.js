/**
 * Pronunciation Mirror - React Frontend
 * Offline English pronunciation feedback for Turkish learners
 */

const { useState, useRef, useEffect } = React;

// Sample sentences for practice
const SAMPLE_SENTENCES = [
    "The weather is beautiful today",
    "I think this is the right answer",
    "She went to the market with her friend",
    "They will arrive at three o'clock",
    "We can work together on this project"
];

// Main App Component
function App() {
    // State management
    const [targetSentence, setTargetSentence] = useState(SAMPLE_SENTENCES[0]);
    const [customSentence, setCustomSentence] = useState('');
    const [isRecording, setIsRecording] = useState(false);
    const [recordingTime, setRecordingTime] = useState(0);
    const [audioBlob, setAudioBlob] = useState(null);
    const [audioUrl, setAudioUrl] = useState(null);
    const [isAnalyzing, setIsAnalyzing] = useState(false);
    const [results, setResults] = useState(null);
    const [error, setError] = useState(null);
    const [history, setHistory] = useState([]);
    const [stats, setStats] = useState(null);
    const [status, setStatus] = useState('Ready to record');

    // Refs
    const mediaRecorderRef = useRef(null);
    const audioChunksRef = useRef([]);
    const timerRef = useRef(null);
    const streamRef = useRef(null);

    // Load history and stats on mount
    useEffect(() => {
        loadHistory();
        loadStats();
    }, []);

    // Update Lucide icons when results change
    useEffect(() => {
        if (window.lucide) {
            lucide.createIcons();
        }
    }, [results, history, stats]);

    // Load practice history
    const loadHistory = async () => {
        try {
            const response = await fetch('/api/history?limit=10');
            const data = await response.json();
            if (data.success) {
                setHistory(data.history);
            }
        } catch (err) {
            console.error('Failed to load history:', err);
        }
    };

    // Load statistics
    const loadStats = async () => {
        try {
            const response = await fetch('/api/stats');
            const data = await response.json();
            if (data.success) {
                setStats(data.stats);
            }
        } catch (err) {
            console.error('Failed to load stats:', err);
        }
    };

    // Start recording
    const startRecording = async () => {
        try {
            setError(null);
            setResults(null);
            setAudioBlob(null);
            setAudioUrl(null);

            // Request microphone access
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            streamRef.current = stream;

            // Create MediaRecorder
            const options = { mimeType: 'audio/webm' };

            // Try different mime types if webm not supported
            if (!MediaRecorder.isTypeSupported(options.mimeType)) {
                options.mimeType = 'audio/mp4';
                if (!MediaRecorder.isTypeSupported(options.mimeType)) {
                    options.mimeType = 'audio/ogg';
                    if (!MediaRecorder.isTypeSupported(options.mimeType)) {
                        delete options.mimeType;
                    }
                }
            }

            const mediaRecorder = new MediaRecorder(stream, options);
            mediaRecorderRef.current = mediaRecorder;
            audioChunksRef.current = [];

            // Handle data available
            mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    audioChunksRef.current.push(event.data);
                }
            };

            // Handle recording stop
            mediaRecorder.onstop = () => {
                const blob = new Blob(audioChunksRef.current, {
                    type: mediaRecorder.mimeType || 'audio/webm'
                });
                setAudioBlob(blob);
                setAudioUrl(URL.createObjectURL(blob));

                // Stop all tracks
                if (streamRef.current) {
                    streamRef.current.getTracks().forEach(track => track.stop());
                }

                setStatus('Recording complete. Click "Analyze" to get feedback.');
            };

            // Start recording
            mediaRecorder.start();
            setIsRecording(true);
            setRecordingTime(0);
            setStatus('Recording... (max 8 seconds)');

            // Auto-stop after 8 seconds
            timerRef.current = setInterval(() => {
                setRecordingTime((prev) => {
                    const newTime = prev + 1;
                    if (newTime >= 8) {
                        stopRecording();
                    }
                    return newTime;
                });
            }, 1000);

            console.log('Recording started');

        } catch (err) {
            console.error('Recording error:', err);
            let errorMessage = 'Failed to start recording. ';

            if (err.name === 'NotAllowedError') {
                errorMessage += 'Microphone permission denied. Please allow microphone access.';
            } else if (err.name === 'NotFoundError') {
                errorMessage += 'No microphone found. Please connect a microphone.';
            } else if (err.name === 'NotReadableError') {
                errorMessage += 'Microphone is already in use by another application.';
            } else {
                errorMessage += err.message;
            }

            setError(errorMessage);
            setStatus('Error: ' + errorMessage);
        }
    };

    // Stop recording
    const stopRecording = () => {
        if (mediaRecorderRef.current && isRecording) {
            mediaRecorderRef.current.stop();
            setIsRecording(false);

            if (timerRef.current) {
                clearInterval(timerRef.current);
            }

            console.log('Recording stopped');
        }
    };

    // Analyze pronunciation
    const analyzePronunciation = async () => {
        if (!audioBlob) {
            setError('No recording available');
            return;
        }

        setIsAnalyzing(true);
        setError(null);
        setStatus('Analyzing your pronunciation...');

        try {
            // Prepare form data
            const formData = new FormData();

            // Get file extension from mime type
            let extension = 'webm';
            if (audioBlob.type.includes('mp4')) extension = 'mp4';
            else if (audioBlob.type.includes('ogg')) extension = 'ogg';

            formData.append('audio', audioBlob, `recording.${extension}`);
            formData.append('target_sentence', targetSentence);

            console.log('Sending audio for analysis...');
            console.log('Target sentence:', targetSentence);

            // Send to backend
            const response = await fetch('/api/analyze', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Analysis failed');
            }

            if (data.success) {
                console.log('Analysis results:', data.analysis);
                setResults({
                    analysis: data.analysis,
                    feedback: data.feedback,
                    timestamp: new Date().toISOString()
                });
                setStatus('Analysis complete!');

                // Reload history and stats
                loadHistory();
                loadStats();
            } else {
                throw new Error('Analysis failed');
            }

        } catch (err) {
            console.error('Analysis error:', err);
            setError(err.message || 'Failed to analyze pronunciation');
            setStatus('Error during analysis');
        } finally {
            setIsAnalyzing(false);
        }
    };

    // Handle sentence selection
    const handleSentenceSelect = (e) => {
        const value = e.target.value;
        if (value === 'custom') {
            setTargetSentence(customSentence);
        } else {
            setTargetSentence(value);
        }
    };

    // Handle custom sentence input
    const handleCustomSentenceChange = (e) => {
        const value = e.target.value;
        setCustomSentence(value);
        setTargetSentence(value);
    };

    // Get word color based on confidence
    const getWordColor = (confidence) => {
        if (confidence >= 0.8) return 'text-green-400';
        if (confidence >= 0.6) return 'text-yellow-400';
        return 'text-red-400';
    };

    // Get word quality label
    const getWordQuality = (confidence) => {
        if (confidence >= 0.8) return 'Excellent';
        if (confidence >= 0.6) return 'Good';
        return 'Needs Work';
    };

    // Get feedback icon
    const getFeedbackIcon = (type) => {
        switch (type) {
            case 'success':
                return 'check-circle';
            case 'warning':
                return 'alert-circle';
            case 'tip':
                return 'lightbulb';
            case 'advice':
                return 'info';
            default:
                return 'info';
        }
    };

    // Get feedback color
    const getFeedbackColor = (type) => {
        switch (type) {
            case 'success':
                return 'border-green-500 bg-green-900/20';
            case 'warning':
                return 'border-yellow-500 bg-yellow-900/20';
            case 'tip':
                return 'border-blue-500 bg-blue-900/20';
            case 'advice':
                return 'border-purple-500 bg-purple-900/20';
            default:
                return 'border-slate-600 bg-slate-800/50';
        }
    };

    return (
        <div className="gradient-bg min-h-screen p-4 md:p-8">
            <div className="max-w-7xl mx-auto">
                {/* Header */}
                <header className="text-center mb-8">
                    <h1 className="text-4xl md:text-5xl font-bold gradient-text mb-2">
                        Pronunciation Mirror
                    </h1>
                    <p className="text-slate-300 text-lg">
                        Telaffuz Aynası - Offline English Pronunciation Feedback
                    </p>
                    <div className="flex items-center justify-center gap-2 mt-4">
                        <div className="w-3 h-3 bg-green-400 rounded-full"></div>
                        <span className="text-slate-400 text-sm">{status}</span>
                    </div>
                </header>

                {/* Main Content */}
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    {/* Left Column - Main Interface */}
                    <div className="lg:col-span-2 space-y-6">
                        {/* Target Sentence Selection */}
                        <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
                            <h2 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                                <i data-lucide="target" className="w-5 h-5"></i>
                                Target Sentence
                            </h2>

                            <select
                                className="w-full bg-slate-700 text-white rounded-lg px-4 py-3 mb-3 border border-slate-600 focus:outline-none focus:border-blue-500"
                                onChange={handleSentenceSelect}
                                disabled={isRecording || isAnalyzing}
                            >
                                {SAMPLE_SENTENCES.map((sentence, index) => (
                                    <option key={index} value={sentence}>
                                        {sentence}
                                    </option>
                                ))}
                                <option value="custom">Custom Sentence...</option>
                            </select>

                            <input
                                type="text"
                                placeholder="Enter your own sentence..."
                                className="w-full bg-slate-700 text-white rounded-lg px-4 py-3 border border-slate-600 focus:outline-none focus:border-blue-500"
                                value={customSentence}
                                onChange={handleCustomSentenceChange}
                                disabled={isRecording || isAnalyzing}
                            />

                            <div className="mt-4 p-4 bg-slate-900 rounded-lg border border-slate-600">
                                <p className="text-white text-lg font-medium">
                                    {targetSentence}
                                </p>
                            </div>
                        </div>

                        {/* Recording Panel */}
                        <div className="bg-slate-800 rounded-lg p-8 border border-slate-700">
                            <h2 className="text-xl font-semibold text-white mb-6 flex items-center gap-2">
                                <i data-lucide="mic" className="w-5 h-5"></i>
                                Recording
                            </h2>

                            <div className="flex flex-col items-center">
                                {/* Microphone Button */}
                                <button
                                    className={`w-32 h-32 rounded-full flex items-center justify-center transition-all ${
                                        isRecording
                                            ? 'bg-red-500 pulse-animation'
                                            : 'bg-blue-500 hover:bg-blue-600'
                                    } ${isAnalyzing ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
                                    onClick={isRecording ? stopRecording : startRecording}
                                    disabled={isAnalyzing}
                                >
                                    <i
                                        data-lucide={isRecording ? 'square' : 'mic'}
                                        className="w-16 h-16 text-white"
                                    ></i>
                                </button>

                                {/* Recording Timer */}
                                {isRecording && (
                                    <div className="mt-4 text-white text-xl font-semibold">
                                        {recordingTime}s / 8s
                                    </div>
                                )}

                                {/* Waveform Animation */}
                                {isRecording && (
                                    <div className="flex items-center gap-1 mt-6 h-16">
                                        {[...Array(20)].map((_, i) => (
                                            <div
                                                key={i}
                                                className="w-1 bg-blue-400 wave-bar"
                                                style={{
                                                    animationDelay: `${i * 0.05}s`,
                                                    height: `${20 + (i % 5) * 10}%`
                                                }}
                                            ></div>
                                        ))}
                                    </div>
                                )}

                                {/* Status Message */}
                                <p className="mt-6 text-slate-300 text-center">
                                    {isRecording
                                        ? 'Recording... Click to stop'
                                        : audioBlob
                                        ? 'Recording ready for analysis'
                                        : 'Click to start recording'}
                                </p>

                                {/* Audio Playback and Analyze Buttons */}
                                {audioBlob && !isRecording && (
                                    <div className="flex gap-4 mt-6">
                                        <audio
                                            src={audioUrl}
                                            controls
                                            className="bg-slate-700 rounded-lg"
                                        />
                                        <button
                                            className="bg-green-500 hover:bg-green-600 text-white px-6 py-3 rounded-lg font-semibold transition-all flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                                            onClick={analyzePronunciation}
                                            disabled={isAnalyzing}
                                        >
                                            {isAnalyzing ? (
                                                <>
                                                    <i data-lucide="loader" className="w-5 h-5 animate-spin"></i>
                                                    Analyzing...
                                                </>
                                            ) : (
                                                <>
                                                    <i data-lucide="play-circle" className="w-5 h-5"></i>
                                                    Analyze
                                                </>
                                            )}
                                        </button>
                                    </div>
                                )}
                            </div>
                        </div>

                        {/* Error Display */}
                        {error && (
                            <div className="bg-red-900/30 border border-red-500 rounded-lg p-4">
                                <div className="flex items-center gap-2 text-red-400">
                                    <i data-lucide="alert-circle" className="w-5 h-5"></i>
                                    <span className="font-semibold">Error:</span>
                                </div>
                                <p className="text-red-300 mt-2">{error}</p>
                            </div>
                        )}

                        {/* Results Panel */}
                        {results && (
                            <div className="space-y-6">
                                {/* Score Display */}
                                <div className="bg-slate-800 rounded-lg p-8 border border-slate-700 text-center">
                                    <h2 className="text-2xl font-semibold text-white mb-4">
                                        Your Score
                                    </h2>
                                    <div className="text-6xl font-bold gradient-text mb-2">
                                        {results.analysis.score.toFixed(0)}%
                                    </div>
                                    <p className="text-slate-400">
                                        Word Error Rate: {(results.analysis.wer * 100).toFixed(1)}%
                                    </p>
                                </div>

                                {/* Recognized Text */}
                                <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
                                    <h3 className="text-lg font-semibold text-white mb-3 flex items-center gap-2">
                                        <i data-lucide="message-square" className="w-5 h-5"></i>
                                        What We Heard
                                    </h3>
                                    <p className="text-slate-300 text-lg">
                                        {results.analysis.recognized_text || '(No speech detected)'}
                                    </p>
                                </div>

                                {/* Word-by-Word Analysis */}
                                {results.analysis.recognized_words &&
                                    results.analysis.recognized_words.length > 0 && (
                                        <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
                                            <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                                                <i data-lucide="bar-chart" className="w-5 h-5"></i>
                                                Word Analysis
                                            </h3>
                                            <div className="flex flex-wrap gap-3">
                                                {results.analysis.recognized_words.map((word, index) => (
                                                    <div
                                                        key={index}
                                                        className="group relative"
                                                        title={`${(word.confidence * 100).toFixed(0)}% confidence - ${getWordQuality(word.confidence)}`}
                                                    >
                                                        <span
                                                            className={`text-lg font-medium px-3 py-2 rounded-lg bg-slate-700 ${getWordColor(
                                                                word.confidence
                                                            )} cursor-pointer hover:scale-105 transition-all`}
                                                        >
                                                            {word.word}
                                                        </span>
                                                        {/* Tooltip */}
                                                        <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 hidden group-hover:block bg-slate-900 text-white text-sm rounded-lg px-3 py-2 whitespace-nowrap border border-slate-700 z-10">
                                                            <div className="font-semibold">
                                                                {(word.confidence * 100).toFixed(0)}% confidence
                                                            </div>
                                                            <div className="text-slate-400">
                                                                {getWordQuality(word.confidence)}
                                                            </div>
                                                        </div>
                                                    </div>
                                                ))}
                                            </div>

                                            {/* Legend */}
                                            <div className="flex gap-6 mt-6 text-sm">
                                                <div className="flex items-center gap-2">
                                                    <div className="w-3 h-3 bg-green-400 rounded"></div>
                                                    <span className="text-slate-400">Excellent (80%+)</span>
                                                </div>
                                                <div className="flex items-center gap-2">
                                                    <div className="w-3 h-3 bg-yellow-400 rounded"></div>
                                                    <span className="text-slate-400">Good (60-80%)</span>
                                                </div>
                                                <div className="flex items-center gap-2">
                                                    <div className="w-3 h-3 bg-red-400 rounded"></div>
                                                    <span className="text-slate-400">Needs Work (&lt;60%)</span>
                                                </div>
                                            </div>
                                        </div>
                                    )}

                                {/* Feedback Section */}
                                {results.feedback && results.feedback.length > 0 && (
                                    <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
                                        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                                            <i data-lucide="message-circle" className="w-5 h-5"></i>
                                            Pronunciation Tips
                                        </h3>
                                        <div className="space-y-3">
                                            {results.feedback.map((item, index) => (
                                                <div
                                                    key={index}
                                                    className={`p-4 rounded-lg border ${getFeedbackColor(
                                                        item.type
                                                    )}`}
                                                >
                                                    <div className="flex items-start gap-3">
                                                        <i
                                                            data-lucide={getFeedbackIcon(item.type)}
                                                            className="w-5 h-5 flex-shrink-0 mt-0.5"
                                                        ></i>
                                                        <p className="text-slate-200">{item.message}</p>
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>
                        )}
                    </div>

                    {/* Right Column - Sidebar */}
                    <div className="space-y-6">
                        {/* Progress Card */}
                        {stats && (
                            <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
                                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                                    <i data-lucide="trending-up" className="w-5 h-5"></i>
                                    Your Progress
                                </h3>
                                <div className="space-y-4">
                                    <div>
                                        <div className="text-3xl font-bold gradient-text">
                                            {stats.average_score.toFixed(0)}%
                                        </div>
                                        <div className="text-slate-400 text-sm">Average Score</div>
                                    </div>
                                    <div className="grid grid-cols-2 gap-4">
                                        <div>
                                            <div className="text-2xl font-semibold text-white">
                                                {stats.total_sessions}
                                            </div>
                                            <div className="text-slate-400 text-xs">Total Sessions</div>
                                        </div>
                                        <div>
                                            <div className="text-2xl font-semibold text-white">
                                                {stats.best_score.toFixed(0)}%
                                            </div>
                                            <div className="text-slate-400 text-xs">Best Score</div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Recent Sessions */}
                        {history && history.length > 0 && (
                            <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
                                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                                    <i data-lucide="clock" className="w-5 h-5"></i>
                                    Recent Sessions
                                </h3>
                                <div className="space-y-3 max-h-96 overflow-y-auto">
                                    {history.map((session, index) => (
                                        <div
                                            key={session.id}
                                            className="p-3 bg-slate-900 rounded-lg border border-slate-700"
                                        >
                                            <div className="flex justify-between items-start mb-2">
                                                <span className="text-slate-400 text-xs">
                                                    {new Date(session.timestamp).toLocaleString()}
                                                </span>
                                                <span className="text-white font-semibold">
                                                    {session.score.toFixed(0)}%
                                                </span>
                                            </div>
                                            <p className="text-slate-300 text-sm truncate">
                                                {session.target_sentence}
                                            </p>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Info Card */}
                        <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
                            <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                                <i data-lucide="info" className="w-5 h-5"></i>
                                About
                            </h3>
                            <div className="space-y-3 text-slate-300 text-sm">
                                <div className="flex items-center gap-2 text-green-400">
                                    <i data-lucide="check-circle" className="w-4 h-4"></i>
                                    <span className="font-semibold">100% Offline</span>
                                </div>
                                <p>
                                    All speech recognition happens locally on your device. No data is
                                    sent to external servers.
                                </p>
                                <div className="pt-3 border-t border-slate-700">
                                    <p className="text-xs text-slate-400">
                                        Powered by Vosk speech recognition
                                    </p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Footer */}
                <footer className="text-center text-slate-400 text-sm mt-12">
                    <p>Pronunciation Mirror - Offline English Pronunciation Feedback</p>
                    <p className="mt-1">Built with React, Flask, and Vosk</p>
                </footer>
            </div>
        </div>
    );
}

// Render app
const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
