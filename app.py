"""
Pronunciation Mirror - Flask Backend Server
Offline English pronunciation feedback application for Turkish learners
"""

import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import logging

# Import custom modules
from src.speech_processor import SpeechProcessor
from src.feedback_generator import FeedbackGenerator
from src.database import Database


# Initialize Flask app
app = Flask(__name__, static_folder='static')
CORS(app)  # Enable CORS for all routes

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'webm', 'wav', 'mp3', 'mp4', 'ogg', 'flac', 'm4a'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize components
try:
    speech_processor = SpeechProcessor()
    feedback_generator = FeedbackGenerator()
    database = Database()
    logger.info("All components initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize components: {e}")
    speech_processor = None
    feedback_generator = None
    database = None


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve the main application page"""
    return send_from_directory('static', 'index.html')


@app.route('/static/<path:path>')
def serve_static(path):
    """Serve static files"""
    return send_from_directory('static', path)


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    status = {
        'status': 'healthy',
        'speech_processor': speech_processor is not None,
        'feedback_generator': feedback_generator is not None,
        'database': database is not None
    }

    if all([speech_processor, feedback_generator, database]):
        return jsonify(status), 200
    else:
        return jsonify(status), 503


@app.route('/api/analyze', methods=['POST'])
def analyze_pronunciation():
    """
    Analyze pronunciation from uploaded audio file

    Expected form data:
        - audio: Audio file
        - target_sentence: Expected sentence text

    Returns:
        JSON with pronunciation analysis and feedback
    """
    try:
        # Check if components are initialized
        if not all([speech_processor, feedback_generator, database]):
            return jsonify({
                'error': 'Server not properly initialized. Please check if Vosk model is installed.'
            }), 503

        # Validate request
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400

        if 'target_sentence' not in request.form:
            return jsonify({'error': 'No target sentence provided'}), 400

        audio_file = request.files['audio']
        target_sentence = request.form['target_sentence']

        if audio_file.filename == '':
            return jsonify({'error': 'Empty filename'}), 400

        if not target_sentence.strip():
            return jsonify({'error': 'Target sentence is empty'}), 400

        # Save uploaded file
        filename = secure_filename(audio_file.filename)
        if not filename:
            filename = 'audio.webm'

        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        audio_file.save(filepath)

        logger.info(f"Processing audio file: {filepath}")
        logger.info(f"Target sentence: {target_sentence}")

        # Process audio
        try:
            analysis_result = speech_processor.process_audio(
                filepath,
                target_sentence
            )
        except Exception as e:
            logger.error(f"Speech processing error: {e}")
            # Clean up file
            speech_processor.cleanup(filepath)
            return jsonify({
                'error': f'Speech processing failed: {str(e)}'
            }), 500

        # Generate feedback
        try:
            feedback = feedback_generator.generate_feedback(
                analysis_result,
                target_sentence
            )
        except Exception as e:
            logger.error(f"Feedback generation error: {e}")
            feedback = []

        # Save to database
        try:
            session_data = {
                'target_sentence': target_sentence,
                'recognized_text': analysis_result['recognized_text'],
                'wer': analysis_result['wer'],
                'score': analysis_result['score'],
                'word_count': analysis_result['word_count'],
                'recognized_words': analysis_result['recognized_words']
            }
            session_id = database.save_session(session_data)
            logger.info(f"Session saved with ID: {session_id}")
        except Exception as e:
            logger.error(f"Database save error: {e}")
            # Continue even if database save fails

        # Clean up uploaded file
        speech_processor.cleanup(filepath)

        # Prepare response
        response = {
            'success': True,
            'analysis': analysis_result,
            'feedback': feedback,
            'timestamp': None  # Will be set by frontend
        }

        return jsonify(response), 200

    except Exception as e:
        logger.error(f"Unexpected error in analyze_pronunciation: {e}")
        return jsonify({
            'error': f'Unexpected error: {str(e)}'
        }), 500


@app.route('/api/history', methods=['GET'])
def get_history():
    """
    Get recent practice sessions

    Query parameters:
        - limit: Number of sessions to return (default: 10)

    Returns:
        JSON array of recent sessions
    """
    try:
        if not database:
            return jsonify({'error': 'Database not initialized'}), 503

        limit = request.args.get('limit', 10, type=int)

        # Limit to reasonable range
        limit = max(1, min(limit, 100))

        history = database.get_history(limit)

        return jsonify({
            'success': True,
            'history': history
        }), 200

    except Exception as e:
        logger.error(f"Error fetching history: {e}")
        return jsonify({
            'error': f'Failed to fetch history: {str(e)}'
        }), 500


@app.route('/api/stats', methods=['GET'])
def get_statistics():
    """
    Get user statistics

    Returns:
        JSON with statistics
    """
    try:
        if not database:
            return jsonify({'error': 'Database not initialized'}), 503

        stats = database.get_statistics()

        return jsonify({
            'success': True,
            'stats': stats
        }), 200

    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        return jsonify({
            'error': f'Failed to fetch statistics: {str(e)}'
        }), 500


@app.route('/api/session/<int:session_id>', methods=['GET'])
def get_session_detail(session_id):
    """
    Get detailed information about a specific session

    Args:
        session_id: Session ID

    Returns:
        JSON with session details
    """
    try:
        if not database:
            return jsonify({'error': 'Database not initialized'}), 503

        session = database.get_session_detail(session_id)

        if session:
            return jsonify({
                'success': True,
                'session': session
            }), 200
        else:
            return jsonify({
                'error': 'Session not found'
            }), 404

    except Exception as e:
        logger.error(f"Error fetching session detail: {e}")
        return jsonify({
            'error': f'Failed to fetch session: {str(e)}'
        }), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    return jsonify({
        'error': 'File too large. Maximum size is 16MB.'
    }), 413


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    # Check if model exists
    model_path = 'models/vosk-en-us'
    if not os.path.exists(model_path):
        logger.warning("=" * 60)
        logger.warning("WARNING: Vosk model not found!")
        logger.warning(f"Please download a model to: {model_path}")
        logger.warning("Visit: https://alphacephei.com/vosk/models")
        logger.warning("=" * 60)

    # Run Flask app
    logger.info("Starting Pronunciation Mirror server...")
    logger.info("Access the application at: http://localhost:5000")

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )
