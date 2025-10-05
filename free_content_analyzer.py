"""
Free Content Analyzer
Uses only open-source models and local processing
No external APIs required
"""

import re
import json
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

# Free alternatives - no API keys needed
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

class FreeContentAnalyzer:
    """
    Free Content Analyzer
    Uses only open-source models and local processing
    """
    
    def __init__(self):
        """Initialize the free content analyzer"""
        self.models = {}
        self._initialize_components()
        
        # Analysis statistics
        self.stats = {
            'total_analyses': 0,
            'local_analyses': 0,
            'traditional_analyses': 0,
            'processing_time': 0
        }
    
    def _initialize_components(self):
        """Initialize analysis components"""
        print("Initializing Free Content Analyzer...")
        
        # Initialize sentiment analysis pipeline
        if TRANSFORMERS_AVAILABLE:
            try:
                self.models['sentiment_pipeline'] = pipeline(
                    "sentiment-analysis",
                    model="cardiffnlp/twitter-roberta-base-sentiment-latest"
                )
                print("✅ Free sentiment analysis model loaded")
            except Exception as e:
                print(f"⚠️ Sentiment analysis model failed: {e}")
                self.models['sentiment_pipeline'] = None
        else:
            self.models['sentiment_pipeline'] = None
        
        # Initialize text classification
        if TRANSFORMERS_AVAILABLE:
            try:
                self.models['text_classifier'] = pipeline(
                    "zero-shot-classification",
                    model="facebook/bart-large-mnli"
                )
                print("✅ Free text classifier loaded")
            except Exception as e:
                print(f"⚠️ Text classifier failed: {e}")
                self.models['text_classifier'] = None
        else:
            self.models['text_classifier'] = None
        
        # Initialize sentence transformer
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self.models['sentence_transformer'] = SentenceTransformer('all-MiniLM-L6-v2')
                print("✅ Free sentence transformer loaded")
            except Exception as e:
                print(f"⚠️ Sentence transformer failed: {e}")
                self.models['sentence_transformer'] = None
        else:
            self.models['sentence_transformer'] = None
        
        # Traditional analysis patterns
        self.analysis_patterns = {
            'financial_terms': [
                'revenue', 'profit', 'loss', 'income', 'expense', 'budget',
                'investment', 'cost', 'price', 'value', 'worth', 'earnings'
            ],
            'personal_terms': [
                'employee', 'staff', 'worker', 'personnel', 'individual',
                'citizen', 'resident', 'customer', 'client', 'user'
            ],
            'sensitive_terms': [
                'confidential', 'secret', 'private', 'restricted', 'classified',
                'internal', 'proprietary', 'sensitive', 'personal'
            ],
            'compliance_terms': [
                'gdpr', 'ccpa', 'hipaa', 'sox', 'pci', 'compliance',
                'regulation', 'policy', 'procedure', 'audit'
            ]
        }
        
        print("✅ Free Content Analyzer initialized")
    
    def analyze_content_free(self, text: str) -> Dict:
        """
        Free content analysis using local models only
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with analysis results
        """
        if not text:
            return {"error": "No text provided"}
        
        start_time = datetime.now()
        analysis_results = {}
        
        # Traditional analysis
        traditional_analysis = self._analyze_traditional(text)
        analysis_results.update(traditional_analysis)
        self.stats['traditional_analyses'] += 1
        
        # Free sentiment analysis
        sentiment_analysis = self._analyze_sentiment_free(text)
        analysis_results.update(sentiment_analysis)
        
        # Free text classification
        classification_analysis = self._analyze_classification_free(text)
        analysis_results.update(classification_analysis)
        
        # Semantic analysis
        semantic_analysis = self._analyze_semantic_free(text)
        analysis_results.update(semantic_analysis)
        
        # Update statistics
        self.stats['total_analyses'] += 1
        self.stats['local_analyses'] += 1
        self.stats['processing_time'] = (datetime.now() - start_time).total_seconds()
        
        return analysis_results
    
    def _analyze_traditional(self, text: str) -> Dict:
        """Traditional content analysis using patterns and rules"""
        analysis = {
            'word_count': len(text.split()),
            'character_count': len(text),
            'sentence_count': len(re.split(r'[.!?]+', text)),
            'paragraph_count': len(text.split('\n\n')),
            'financial_mentions': 0,
            'personal_mentions': 0,
            'sensitive_mentions': 0,
            'compliance_mentions': 0,
            'processing_method': 'free_local_models',
            'api_required': False,
            'cost': 0.0
        }
        
        text_lower = text.lower()
        
        # Count pattern matches
        for category, terms in self.analysis_patterns.items():
            count = sum(1 for term in terms if term in text_lower)
            analysis[f'{category}_mentions'] = count
        
        # Calculate readability score (simplified)
        words = text.split()
        sentences = re.split(r'[.!?]+', text)
        if len(sentences) > 0 and len(words) > 0:
            avg_words_per_sentence = len(words) / len(sentences)
            analysis['readability_score'] = max(0, min(100, 100 - avg_words_per_sentence * 2))
        else:
            analysis['readability_score'] = 0
        
        return analysis
    
    def _analyze_sentiment_free(self, text: str) -> Dict:
        """Analyze sentiment using free transformer models"""
        if not self.models.get('sentiment_pipeline'):
            # Fallback to pattern-based sentiment
            return self._analyze_sentiment_patterns(text)
        
        try:
            # Split text into chunks if too long
            max_length = 512
            if len(text) > max_length:
                chunks = [text[i:i+max_length] for i in range(0, len(text), max_length)]
                results = []
                for chunk in chunks:
                    result = self.models['sentiment_pipeline'](chunk)
                    results.append(result)
                
                # Aggregate results
                if results:
                    # Take the most confident result
                    best_result = max(results, key=lambda x: x[0]['score'])
                    sentiment = best_result[0]['label']
                    score = best_result[0]['score']
                else:
                    sentiment = "unknown"
                    score = 0.0
            else:
                result = self.models['sentiment_pipeline'](text)
                sentiment = result[0]['label']
                score = result[0]['score']
            
            return {
                "sentiment": sentiment,
                "sentiment_score": score,
                "method": "free_transformer"
            }
            
        except Exception as e:
            return self._analyze_sentiment_patterns(text)
    
    def _analyze_sentiment_patterns(self, text: str) -> Dict:
        """Pattern-based sentiment analysis fallback"""
        positive_words = [
            'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic',
            'outstanding', 'superb', 'brilliant', 'perfect', 'awesome'
        ]
        negative_words = [
            'bad', 'terrible', 'awful', 'horrible', 'disappointing', 'poor',
            'worst', 'disgusting', 'hate', 'dislike', 'angry'
        ]
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            sentiment = "POSITIVE"
            score = min(0.9, 0.5 + (positive_count - negative_count) * 0.1)
        elif negative_count > positive_count:
            sentiment = "NEGATIVE"
            score = min(0.9, 0.5 + (negative_count - positive_count) * 0.1)
        else:
            sentiment = "NEUTRAL"
            score = 0.5
        
        return {
            "sentiment": sentiment,
            "sentiment_score": score,
            "method": "pattern_based"
        }
    
    def _analyze_classification_free(self, text: str) -> Dict:
        """Free text classification using local models"""
        if not self.models.get('text_classifier'):
            return self._classify_content_patterns(text)
        
        try:
            # Define content categories
            categories = [
                "HR document", "Financial document", "Medical document", 
                "Legal document", "Technical document", "Personal document"
            ]
            
            result = self.models['text_classifier'](text, categories)
            
            return {
                "content_type": result['labels'][0],
                "content_confidence": result['scores'][0],
                "all_categories": dict(zip(result['labels'], result['scores'])),
                "method": "free_transformer"
            }
            
        except Exception as e:
            return self._classify_content_patterns(text)
    
    def _classify_content_patterns(self, text: str) -> Dict:
        """Pattern-based content classification fallback"""
        text_lower = text.lower()
        
        # HR document indicators
        hr_indicators = ['employee', 'staff', 'worker', 'personnel', 'hr', 'human resources']
        hr_score = sum(1 for indicator in hr_indicators if indicator in text_lower)
        
        # Financial document indicators
        financial_indicators = ['revenue', 'profit', 'loss', 'budget', 'financial', 'money']
        financial_score = sum(1 for indicator in financial_indicators if indicator in text_lower)
        
        # Medical document indicators
        medical_indicators = ['patient', 'medical', 'health', 'doctor', 'treatment', 'diagnosis']
        medical_score = sum(1 for indicator in medical_indicators if indicator in text_lower)
        
        # Legal document indicators
        legal_indicators = ['legal', 'law', 'court', 'attorney', 'contract', 'agreement']
        legal_score = sum(1 for indicator in legal_indicators if indicator in text_lower)
        
        # Determine content type
        scores = {
            'HR document': hr_score,
            'Financial document': financial_score,
            'Medical document': medical_score,
            'Legal document': legal_score
        }
        
        content_type = max(scores, key=scores.get)
        confidence = min(0.9, scores[content_type] * 0.2)
        
        return {
            "content_type": content_type,
            "content_confidence": confidence,
            "method": "pattern_based"
        }
    
    def _analyze_semantic_free(self, text: str) -> Dict:
        """Free semantic analysis using sentence transformers"""
        if not self.models.get('sentence_transformer'):
            return {"semantic_analysis": "not_available"}
        
        try:
            # Split text into sentences
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if s.strip()]
            
            if not sentences:
                return {"semantic_analysis": "no_sentences"}
            
            # Get sentence embeddings
            embeddings = self.models['sentence_transformer'].encode(sentences)
            
            # Calculate semantic similarity between sentences
            similarities = []
            for i in range(len(embeddings)):
                for j in range(i + 1, len(embeddings)):
                    similarity = torch.cosine_similarity(
                        torch.tensor(embeddings[i]).unsqueeze(0),
                        torch.tensor(embeddings[j]).unsqueeze(0)
                    ).item()
                    similarities.append(similarity)
            
            avg_similarity = sum(similarities) / len(similarities) if similarities else 0
            
            # Determine content coherence
            if avg_similarity > 0.7:
                coherence = "high"
            elif avg_similarity > 0.4:
                coherence = "medium"
            else:
                coherence = "low"
            
            return {
                "semantic_coherence": coherence,
                "avg_similarity": avg_similarity,
                "sentence_count": len(sentences),
                "method": "free_sentence_transformer"
            }
            
        except Exception as e:
            return {"semantic_analysis": f"error: {str(e)}"}
    
    def generate_summary_free(self, text: str, max_length: int = 200) -> str:
        """Generate free summary using extractive methods"""
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return "No content to summarize."
        
        # Simple extractive summarization
        # Take first few sentences that fit within max_length
        summary_sentences = []
        current_length = 0
        
        for sentence in sentences:
            if current_length + len(sentence) <= max_length:
                summary_sentences.append(sentence)
                current_length += len(sentence)
            else:
                break
        
        if not summary_sentences:
            # If no sentences fit, take the first sentence
            summary_sentences = [sentences[0][:max_length]]
        
        return '. '.join(summary_sentences) + '.'
    
    def extract_key_insights_free(self, text: str) -> List[str]:
        """Extract key insights using pattern matching"""
        insights = []
        
        # Look for important patterns
        patterns = {
            'numbers': r'\b\d+(?:\.\d+)?\b',
            'percentages': r'\b\d+(?:\.\d+)?%\b',
            'dates': r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},?\s+\d{4}\b',
            'amounts': r'\$\d+(?:,\d{3})*(?:\.\d{2})?\b',
            'emails': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        }
        
        for pattern_name, pattern in patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                insights.append(f"Found {len(matches)} {pattern_name}: {', '.join(matches[:3])}")
        
        # Look for key phrases
        key_phrases = [
            'important', 'significant', 'critical', 'urgent', 'priority',
            'recommendation', 'conclusion', 'summary', 'key finding'
        ]
        
        text_lower = text.lower()
        for phrase in key_phrases:
            if phrase in text_lower:
                # Find sentences containing the phrase
                sentences = re.split(r'[.!?]+', text)
                for sentence in sentences:
                    if phrase in sentence.lower():
                        insights.append(f"Key insight: {sentence.strip()[:100]}...")
                        break
        
        return insights[:5]  # Return top 5 insights
    
    def assess_privacy_risk_free(self, text: str) -> Dict:
        """Assess privacy risk using pattern matching"""
        risk_factors = []
        risk_score = 0
        
        # Check for PII patterns
        pii_patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'(\+?91[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b'
        }
        
        for pii_type, pattern in pii_patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                risk_factors.append(f"Found {len(matches)} {pii_type} instances")
                risk_score += len(matches) * 2
        
        # Check for sensitive keywords
        sensitive_keywords = [
            'confidential', 'secret', 'private', 'restricted', 'classified',
            'personal', 'sensitive', 'internal', 'proprietary'
        ]
        
        text_lower = text.lower()
        for keyword in sensitive_keywords:
            if keyword in text_lower:
                risk_factors.append(f"Contains sensitive keyword: {keyword}")
                risk_score += 1
        
        # Determine risk level
        if risk_score >= 10:
            risk_level = "High"
        elif risk_score >= 5:
            risk_level = "Medium"
        elif risk_score >= 1:
            risk_level = "Low"
        else:
            risk_level = "Minimal"
        
        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "risk_factors": risk_factors,
            "method": "pattern_based"
        }
    
    def get_analysis_summary(self) -> Dict:
        """Get analysis statistics and summary"""
        return {
            'total_analyses': self.stats['total_analyses'],
            'local_analyses': self.stats['local_analyses'],
            'traditional_analyses': self.stats['traditional_analyses'],
            'avg_processing_time': self.stats['processing_time'] / max(1, self.stats['total_analyses']),
            'api_required': False,
            'cost': 0.0,
            'models_available': {
                'sentiment': self.models.get('sentiment_pipeline') is not None,
                'classification': self.models.get('text_classifier') is not None,
                'sentence_transformer': self.models.get('sentence_transformer') is not None
            }
        }


# Example usage and testing
if __name__ == "__main__":
    # Initialize free content analyzer
    analyzer = FreeContentAnalyzer()
    
    # Test text
    test_text = """
    Employee Performance Review - Q3 2024
    
    Employee: John Smith (ID: 12345)
    Department: Engineering
    Manager: Sarah Johnson
    
    Performance Summary:
    John has shown excellent performance this quarter, completing all assigned tasks on time.
    He has demonstrated strong technical skills and leadership qualities.
    
    Key Achievements:
    - Led the development of the new authentication system
    - Mentored 3 junior developers
    - Reduced system downtime by 25%
    
    Areas for Improvement:
    - Better documentation practices
    - More proactive communication
    
    Overall Rating: Exceeds Expectations
    """
    
    # Analyze content
    analysis = analyzer.analyze_content_free(test_text)
    
    print("=== Free Content Analysis Results ===")
    print(f"Analysis: {json.dumps(analysis, indent=2)}")
    
    # Generate summary
    summary = analyzer.generate_summary_free(test_text)
    print(f"\nSummary: {summary}")
    
    # Extract insights
    insights = analyzer.extract_key_insights_free(test_text)
    print(f"\nKey Insights: {insights}")
    
    # Assess privacy risk
    risk_assessment = analyzer.assess_privacy_risk_free(test_text)
    print(f"\nRisk Assessment: {json.dumps(risk_assessment, indent=2)}")
    
    # Get analysis summary
    stats = analyzer.get_analysis_summary()
    print(f"\nAnalysis Stats: {json.dumps(stats, indent=2)}")
