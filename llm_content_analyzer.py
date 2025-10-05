"""
LLM-Enhanced Content Analyzer
Provides intelligent content analysis using Large Language Models
"""

import json
import re
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

# Try to import LLM libraries
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

class LLMContentAnalyzer:
    """
    LLM-Enhanced Content Analyzer
    Provides intelligent content analysis, summarization, and insights
    """
    
    def __init__(self, openai_api_key: str = None, model_name: str = "gpt-3.5-turbo"):
        """Initialize the LLM content analyzer"""
        self.openai_api_key = openai_api_key
        self.model_name = model_name
        
        # Initialize components
        self._initialize_components()
        
        # Analysis statistics
        self.stats = {
            'total_analyses': 0,
            'llm_analyses': 0,
            'traditional_analyses': 0,
            'processing_time': 0
        }
    
    def _initialize_components(self):
        """Initialize analysis components"""
        # Initialize OpenAI if available
        if OPENAI_AVAILABLE and self.openai_api_key:
            openai.api_key = self.openai_api_key
            self.openai_available = True
        else:
            self.openai_available = False
        
        # Initialize sentiment analysis pipeline
        if TRANSFORMERS_AVAILABLE:
            try:
                self.sentiment_pipeline = pipeline(
                    "sentiment-analysis",
                    model="cardiffnlp/twitter-roberta-base-sentiment-latest"
                )
            except Exception as e:
                print(f"⚠️ Sentiment analysis model failed to load: {e}")
                self.sentiment_pipeline = None
        else:
            self.sentiment_pipeline = None
        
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
    
    def analyze_content_with_llm(self, text: str) -> Dict:
        """
        Comprehensive content analysis using LLM
        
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
        
        # LLM analysis if available
        if self.openai_available:
            llm_analysis = self._analyze_with_llm(text)
            analysis_results.update(llm_analysis)
            self.stats['llm_analyses'] += 1
        
        # Sentiment analysis
        sentiment_analysis = self._analyze_sentiment(text)
        analysis_results.update(sentiment_analysis)
        
        # Update statistics
        self.stats['total_analyses'] += 1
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
            'compliance_mentions': 0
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
    
    def _analyze_with_llm(self, text: str) -> Dict:
        """LLM-powered content analysis"""
        if not self.openai_available:
            return {}
        
        try:
            prompt = f"""
            Analyze the following text for content insights and provide a comprehensive analysis:
            
            Text: {text}
            
            Provide analysis on:
            1. Content type and purpose
            2. Key topics and themes
            3. Privacy and security concerns
            4. Compliance requirements (GDPR, CCPA, HIPAA, etc.)
            5. Risk assessment (Low/Medium/High)
            6. Recommendations for data protection
            7. Content summary (without revealing sensitive details)
            8. Language complexity and readability
            9. Potential legal or regulatory issues
            10. Data classification level (Public/Internal/Confidential/Restricted)
            
            Return as JSON with keys: content_type, topics, privacy_concerns, compliance_requirements, 
            risk_level, recommendations, summary, readability, legal_issues, classification_level
            """
            
            response = openai.ChatCompletion.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are an expert content analyst specializing in privacy, security, and compliance. Analyze text comprehensively and provide detailed insights."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.1
            )
            
            # Parse LLM response
            llm_response = response.choices[0].message.content.strip()
            
            # Try to extract JSON from response
            try:
                json_start = llm_response.find('{')
                json_end = llm_response.rfind('}') + 1
                if json_start != -1 and json_end != -1:
                    json_str = llm_response[json_start:json_end]
                    return json.loads(json_str)
            except (json.JSONDecodeError, KeyError):
                pass
            
            # Fallback: return raw response
            return {"llm_analysis": llm_response}
            
        except Exception as e:
            return {"error": f"LLM analysis failed: {str(e)}"}
    
    def _analyze_sentiment(self, text: str) -> Dict:
        """Analyze sentiment using transformer models"""
        if not self.sentiment_pipeline:
            return {"sentiment": "unknown", "sentiment_score": 0.0}
        
        try:
            # Split text into chunks if too long
            max_length = 512
            if len(text) > max_length:
                chunks = [text[i:i+max_length] for i in range(0, len(text), max_length)]
                results = []
                for chunk in chunks:
                    result = self.sentiment_pipeline(chunk)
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
                result = self.sentiment_pipeline(text)
                sentiment = result[0]['label']
                score = result[0]['score']
            
            return {
                "sentiment": sentiment,
                "sentiment_score": score
            }
            
        except Exception as e:
            return {"sentiment": "unknown", "sentiment_score": 0.0, "error": str(e)}
    
    def generate_summary(self, text: str, max_length: int = 200) -> str:
        """Generate intelligent summary using LLM"""
        if not self.openai_available:
            # Fallback to simple summary
            sentences = re.split(r'[.!?]+', text)
            return '. '.join(sentences[:3]) + '.'
        
        try:
            prompt = f"""
            Generate a concise summary of the following text, focusing on key information while avoiding any sensitive or personal details:
            
            Text: {text}
            
            Requirements:
            - Maximum {max_length} characters
            - Focus on main topics and key information
            - Avoid revealing personal names, addresses, or sensitive data
            - Maintain professional tone
            - Highlight important points only
            
            Return only the summary text, no additional formatting.
            """
            
            response = openai.ChatCompletion.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are an expert content summarizer. Create concise, professional summaries while protecting sensitive information."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.1
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            # Fallback to simple summary
            sentences = re.split(r'[.!?]+', text)
            return '. '.join(sentences[:3]) + '.'
    
    def extract_key_insights(self, text: str) -> List[str]:
        """Extract key insights from content"""
        if not self.openai_available:
            return ["LLM analysis not available"]
        
        try:
            prompt = f"""
            Extract the 5 most important insights from the following text:
            
            Text: {text}
            
            Focus on:
            - Key findings or conclusions
            - Important data points or statistics
            - Critical information for decision-making
            - Potential risks or concerns
            - Notable trends or patterns
            
            Return as a JSON array of strings, each insight being a concise bullet point.
            """
            
            response = openai.ChatCompletion.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are an expert analyst. Extract key insights from content while maintaining confidentiality."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.1
            )
            
            # Parse response
            llm_response = response.choices[0].message.content.strip()
            
            # Try to extract JSON array
            try:
                json_start = llm_response.find('[')
                json_end = llm_response.rfind(']') + 1
                if json_start != -1 and json_end != -1:
                    json_str = llm_response[json_start:json_end]
                    return json.loads(json_str)
            except (json.JSONDecodeError, KeyError):
                pass
            
            # Fallback: split by lines
            return [line.strip() for line in llm_response.split('\n') if line.strip()]
            
        except Exception as e:
            return [f"Error extracting insights: {str(e)}"]
    
    def assess_privacy_risk(self, text: str) -> Dict:
        """Assess privacy risk level of content"""
        if not self.openai_available:
            return {"risk_level": "unknown", "risk_factors": []}
        
        try:
            prompt = f"""
            Assess the privacy risk level of the following text:
            
            Text: {text}
            
            Evaluate:
            1. Risk level (Low/Medium/High/Critical)
            2. Specific risk factors present
            3. Types of sensitive data identified
            4. Potential compliance violations
            5. Recommended mitigation strategies
            
            Return as JSON with keys: risk_level, risk_factors, sensitive_data_types, 
            compliance_violations, mitigation_strategies
            """
            
            response = openai.ChatCompletion.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a privacy and security expert. Assess content for privacy risks and compliance issues."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.1
            )
            
            # Parse response
            llm_response = response.choices[0].message.content.strip()
            
            # Try to extract JSON
            try:
                json_start = llm_response.find('{')
                json_end = llm_response.rfind('}') + 1
                if json_start != -1 and json_end != -1:
                    json_str = llm_response[json_start:json_end]
                    return json.loads(json_str)
            except (json.JSONDecodeError, KeyError):
                pass
            
            # Fallback
            return {"risk_level": "unknown", "risk_factors": [llm_response]}
            
        except Exception as e:
            return {"risk_level": "unknown", "risk_factors": [f"Assessment failed: {str(e)}"]}
    
    def get_analysis_summary(self) -> Dict:
        """Get analysis statistics and summary"""
        return {
            'total_analyses': self.stats['total_analyses'],
            'llm_analyses': self.stats['llm_analyses'],
            'traditional_analyses': self.stats['traditional_analyses'],
            'avg_processing_time': self.stats['processing_time'] / max(1, self.stats['total_analyses']),
            'llm_available': self.openai_available,
            'sentiment_available': self.sentiment_pipeline is not None
        }


# Example usage and testing
if __name__ == "__main__":
    # Initialize LLM content analyzer
    analyzer = LLMContentAnalyzer()
    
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
    analysis = analyzer.analyze_content_with_llm(test_text)
    
    print("=== LLM Content Analysis Results ===")
    print(f"Analysis: {json.dumps(analysis, indent=2)}")
    
    # Generate summary
    summary = analyzer.generate_summary(test_text)
    print(f"\nSummary: {summary}")
    
    # Extract insights
    insights = analyzer.extract_key_insights(test_text)
    print(f"\nKey Insights: {insights}")
    
    # Assess privacy risk
    risk_assessment = analyzer.assess_privacy_risk(test_text)
    print(f"\nRisk Assessment: {json.dumps(risk_assessment, indent=2)}")
    
    # Get analysis summary
    stats = analyzer.get_analysis_summary()
    print(f"\nAnalysis Stats: {json.dumps(stats, indent=2)}")
