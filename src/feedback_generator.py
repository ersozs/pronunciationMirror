"""
Feedback generator for Turkish learners
Provides specific pronunciation tips based on common challenges
"""

from typing import Dict, List, Any
import re


class FeedbackGenerator:
    """Generate pronunciation feedback tailored for Turkish learners"""

    # Confidence threshold for problematic words
    CONFIDENCE_THRESHOLD = 0.7

    # Common problematic sounds for Turkish learners
    PROBLEMATIC_PATTERNS = {
        'th': {
            'pattern': r'\b\w*th\w*\b',
            'tip': 'İpucu: "th" sesi için dilinizi dişlerinizin arasına yerleştirin. (Place tongue between teeth)',
            'examples': ['the', 'think', 'this', 'weather', 'three']
        },
        'w': {
            'pattern': r'\b\w*w\w*\b',
            'tip': 'İpucu: "w" sesi için dudaklarınızı yuvarlak yapın, dişlerinize değmeyin. (Round lips, don\'t touch teeth)',
            'examples': ['we', 'will', 'work', 'weather', 'went', 'with']
        },
        'short_i': {
            'pattern': r'\b(is|it|this|with|will|think)\b',
            'tip': 'İpucu: Kısa "i" (/ɪ/) ve uzun "i" (/iː/) seslerini ayırt edin. "is" kelimesinde kısa "i" kullanılır. (Distinguish short /ɪ/ from long /iː/)',
            'examples': ['is', 'it', 'this', 'with', 'will']
        },
        'r': {
            'pattern': r'\b\w*r\w*\b',
            'tip': 'İpucu: İngilizce "r" sesi dilini geri doğru kıvırarak yapılır, Türkçe gibi yuvarlanmaz. (Curl tongue back, don\'t roll)',
            'examples': ['right', 'work', 'three', 'arrive', 'friend', 'market']
        },
        'v': {
            'pattern': r'\b\w*v\w*\b',
            'tip': 'İpucu: "v" sesi için üst dişlerinizi alt dudağınıza dokundurun. (Touch upper teeth to lower lip)',
            'examples': ['arrive', 'beautiful']
        }
    }

    def __init__(self):
        """Initialize feedback generator"""
        pass

    def generate_feedback(
        self,
        analysis_result: Dict[str, Any],
        target_sentence: str
    ) -> List[Dict[str, Any]]:
        """
        Generate pronunciation feedback based on analysis results

        Args:
            analysis_result: Speech analysis output
            target_sentence: Original target sentence

        Returns:
            List of feedback items with type and message
        """
        feedback = []

        # Extract data
        score = analysis_result.get('score', 0)
        wer = analysis_result.get('wer', 1.0)
        recognized_words = analysis_result.get('recognized_words', [])

        # Overall performance feedback
        if score >= 90:
            feedback.append({
                'type': 'success',
                'message': 'Mükemmel! Telaffuzunuz çok iyi. (Excellent! Your pronunciation is very good.)'
            })
        elif score >= 75:
            feedback.append({
                'type': 'success',
                'message': 'Harika iş! Telaffuzunuz oldukça iyi. (Great job! Your pronunciation is quite good.)'
            })
        elif score >= 60:
            feedback.append({
                'type': 'warning',
                'message': 'İyi, ama geliştirilmesi gereken yerler var. (Good, but there\'s room for improvement.)'
            })
        else:
            feedback.append({
                'type': 'warning',
                'message': 'Pratik yapmaya devam edin. Zamana ihtiyacınız var. (Keep practicing. You need more time.)'
            })

        # Analyze problematic words
        problematic_words = self._identify_problematic_words(recognized_words)

        # Generate specific tips for problematic patterns
        pattern_feedback = self._generate_pattern_feedback(
            problematic_words,
            target_sentence
        )

        feedback.extend(pattern_feedback)

        # Add general encouragement
        if len(problematic_words) > 0:
            feedback.append({
                'type': 'advice',
                'message': f'{len(problematic_words)} kelimede zorlandınız. Bunlara odaklanın. (You struggled with {len(problematic_words)} words. Focus on these.)'
            })

        # Add practice tip
        if score < 90:
            feedback.append({
                'type': 'tip',
                'message': 'İpucu: Her kelimeyi yavaşça söyleyin ve net telaffuz edin. (Tip: Pronounce each word slowly and clearly.)'
            })

        return feedback

    def _identify_problematic_words(
        self,
        recognized_words: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Identify words with low confidence scores

        Args:
            recognized_words: List of word analysis results

        Returns:
            List of problematic words
        """
        problematic = []

        for word_data in recognized_words:
            confidence = word_data.get('confidence', 0)

            if confidence < self.CONFIDENCE_THRESHOLD:
                problematic.append(word_data)

        return problematic

    def _generate_pattern_feedback(
        self,
        problematic_words: List[Dict[str, Any]],
        target_sentence: str
    ) -> List[Dict[str, Any]]:
        """
        Generate feedback for specific pronunciation patterns

        Args:
            problematic_words: Words with low confidence
            target_sentence: Target sentence to check for patterns

        Returns:
            List of pattern-specific feedback
        """
        feedback = []
        patterns_found = set()

        # Normalize target sentence for pattern matching
        target_lower = target_sentence.lower()

        # Check each problematic word against patterns
        for word_data in problematic_words:
            word = word_data['word'].lower()

            for pattern_name, pattern_info in self.PROBLEMATIC_PATTERNS.items():
                # Check if word matches pattern
                if re.search(pattern_info['pattern'], word):
                    if pattern_name not in patterns_found:
                        feedback.append({
                            'type': 'tip',
                            'message': pattern_info['tip']
                        })
                        patterns_found.add(pattern_name)

        # Check for patterns in target sentence even if not in problematic words
        # This provides proactive tips
        if 'th' not in patterns_found:
            if re.search(self.PROBLEMATIC_PATTERNS['th']['pattern'], target_lower):
                # Don't add if already perfect
                pass

        return feedback

    def get_word_feedback(self, word: str, confidence: float) -> Dict[str, Any]:
        """
        Get specific feedback for a single word

        Args:
            word: The word to analyze
            confidence: Confidence score (0-1)

        Returns:
            Feedback dictionary with category and tip
        """
        word_lower = word.lower()

        # Determine quality level
        if confidence >= 0.8:
            quality = 'excellent'
            message = 'Mükemmel! (Excellent!)'
            color = 'green'
        elif confidence >= 0.6:
            quality = 'good'
            message = 'İyi! (Good!)'
            color = 'yellow'
        else:
            quality = 'needs_work'
            message = 'Geliştirilmeli (Needs Work)'
            color = 'red'

        # Check for specific patterns
        tip = None
        for pattern_name, pattern_info in self.PROBLEMATIC_PATTERNS.items():
            if re.search(pattern_info['pattern'], word_lower):
                tip = pattern_info['tip']
                break

        return {
            'quality': quality,
            'message': message,
            'color': color,
            'tip': tip,
            'confidence': confidence
        }

    def get_practice_suggestions(
        self,
        analysis_result: Dict[str, Any]
    ) -> List[str]:
        """
        Generate practice suggestions based on performance

        Args:
            analysis_result: Analysis results

        Returns:
            List of practice suggestions
        """
        suggestions = []

        score = analysis_result.get('score', 0)
        recognized_words = analysis_result.get('recognized_words', [])

        # Find problematic sound patterns
        problematic_patterns = set()

        for word_data in recognized_words:
            if word_data.get('confidence', 0) < self.CONFIDENCE_THRESHOLD:
                word = word_data['word'].lower()

                for pattern_name, pattern_info in self.PROBLEMATIC_PATTERNS.items():
                    if re.search(pattern_info['pattern'], word):
                        problematic_patterns.add(pattern_name)

        # Generate suggestions based on patterns
        if 'th' in problematic_patterns:
            suggestions.append("Practice 'th' sounds: the, think, weather")

        if 'w' in problematic_patterns:
            suggestions.append("Practice 'w' sounds: we, will, work")

        if 'r' in problematic_patterns:
            suggestions.append("Practice English 'r': right, arrive, friend")

        if 'short_i' in problematic_patterns:
            suggestions.append("Practice short 'i': is, it, this, with")

        # General suggestions
        if score < 70:
            suggestions.append("Speak more slowly and clearly")
            suggestions.append("Record yourself and compare with native speakers")

        if len(suggestions) == 0:
            suggestions.append("Try more complex sentences to challenge yourself!")

        return suggestions
