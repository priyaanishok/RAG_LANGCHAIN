"""
Service for analyzing and refining user story quality.
"""
from typing import List
from models import (
    UserStoryInput, 
    QualityScore, 
    StoryQualityAnalysis, 
    RefinedStory,
    QualityAnalysisResponse
)
import logging
import re

logger = logging.getLogger(__name__)


class StoryQualityService:
    """Service for analyzing and improving user story quality."""
    
    def __init__(self):
        self.user_story_patterns = [
            r"as a .+, i want .+, so that",
            r"as a .+, i want .+",
            r"as an? .+, i .+"
        ]
    
    def analyze_title_quality(self, summary: str) -> QualityScore:
        """Analyze the quality of the story title/summary."""
        score = 50.0
        feedback_parts = []
        suggestions = []
        
        # Check length
        if len(summary) < 10:
            score -= 20
            feedback_parts.append("Title is too short")
            suggestions.append("Expand the title to be more descriptive (10-80 characters)")
        elif len(summary) > 100:
            score -= 10
            feedback_parts.append("Title is too long")
            suggestions.append("Shorten the title to be more concise")
        else:
            score += 20
            feedback_parts.append("Good length")
        
        # Check for clarity
        if summary.strip():
            score += 10
            if summary[0].isupper():
                score += 10
                feedback_parts.append("Proper capitalization")
        
        # Check for specificity
        vague_words = ['thing', 'stuff', 'something', 'anything']
        if any(word in summary.lower() for word in vague_words):
            score -= 15
            suggestions.append("Replace vague terms with specific descriptions")
        else:
            score += 10
        
        # Check for action words
        action_words = ['create', 'view', 'update', 'delete', 'manage', 'add', 'remove', 'search', 'filter', 'register', 'login']
        if any(word in summary.lower() for word in action_words):
            score += 10
            feedback_parts.append("Contains clear action word")
        
        feedback = "; ".join(feedback_parts) if feedback_parts else "Review needed"
        return QualityScore(score=min(100, max(0, score)), feedback=feedback, suggestions=suggestions)
    
    def analyze_description_quality(self, text: str) -> QualityScore:
        """Analyze the quality of the story description."""
        score = 50.0
        feedback_parts = []
        suggestions = []
        
        if not text or len(text.strip()) == 0:
            return QualityScore(
                score=0,
                feedback="No description provided",
                suggestions=["Add a detailed description using 'As a [user], I want [feature], so that [benefit]' format"]
            )
        
        # Check length
        if len(text) < 20:
            score -= 20
            feedback_parts.append("Description is too brief")
            suggestions.append("Provide more context and details (aim for 50-300 characters)")
        elif len(text) > 500:
            score -= 10
            feedback_parts.append("Description may be too detailed")
            suggestions.append("Consider moving some details to acceptance criteria")
        else:
            score += 20
            feedback_parts.append("Appropriate length")
        
        # Check for user story format
        matches_format = any(re.search(pattern, text.lower()) for pattern in self.user_story_patterns)
        if matches_format:
            score += 30
            feedback_parts.append("Follows user story format")
        else:
            score -= 10
            suggestions.append("Use standard format: 'As a [role], I want [feature], so that [benefit]'")
        
        # Check for benefit/value
        benefit_indicators = ['so that', 'in order to', 'to enable', 'benefit', 'value']
        if any(indicator in text.lower() for indicator in benefit_indicators):
            score += 10
            feedback_parts.append("Includes user benefit")
        else:
            suggestions.append("Add the business value or user benefit")
        
        feedback = "; ".join(feedback_parts) if feedback_parts else "Needs improvement"
        return QualityScore(score=min(100, max(0, score)), feedback=feedback, suggestions=suggestions)
    
    def analyze_acceptance_criteria_quality(self, criteria: str) -> QualityScore:
        """Analyze the quality of acceptance criteria."""
        score = 50.0
        feedback_parts = []
        suggestions = []
        
        if not criteria or len(criteria.strip()) == 0:
            return QualityScore(
                score=20,
                feedback="No acceptance criteria provided",
                suggestions=[
                    "Add specific, testable acceptance criteria",
                    "Use Given-When-Then format for each criterion",
                    "Include at least 2-3 criteria covering happy and edge cases"
                ]
            )
        
        # Check for multiple criteria
        criterion_count = len([c for c in criteria.split('\n') if c.strip()]) if '\n' in criteria else len([c for c in criteria.split(';') if c.strip()])
        
        if criterion_count == 0:
            criterion_count = 1
        
        if criterion_count >= 2:
            score += 20
            feedback_parts.append(f"Has {criterion_count} criteria")
        else:
            score -= 10
            suggestions.append("Add at least 2-3 acceptance criteria")
        
        # Check for testability keywords
        testable_keywords = ['given', 'when', 'then', 'should', 'must', 'can', 'will']
        if any(keyword in criteria.lower() for keyword in testable_keywords):
            score += 20
            feedback_parts.append("Uses testable language")
        else:
            suggestions.append("Use testable keywords like 'Given', 'When', 'Then', 'should', 'must'")
        
        # Check for specificity
        if len(criteria) > 30:
            score += 10
            feedback_parts.append("Sufficiently detailed")
        else:
            suggestions.append("Provide more specific details for each criterion")
        
        # Check for measurability
        measurable_terms = ['less than', 'more than', 'within', 'at least', 'maximum', 'minimum', 'seconds', 'minutes']
        if any(term in criteria.lower() for term in measurable_terms):
            score += 10
            feedback_parts.append("Includes measurable criteria")
        
        feedback = "; ".join(feedback_parts) if feedback_parts else "Needs more detail"
        return QualityScore(score=min(100, max(0, score)), feedback=feedback, suggestions=suggestions)
    
    def analyze_clarity(self, story: UserStoryInput) -> QualityScore:
        """Analyze overall clarity of the story."""
        score = 70.0
        feedback_parts = []
        suggestions = []
        
        # Check for ambiguous terms
        ambiguous_terms = ['maybe', 'possibly', 'might', 'could', 'should probably', 'etc', 'and so on']
        full_text = f"{story.summary} {story.text or ''} {story.acceptanceCriteria or ''}"
        
        ambiguous_count = sum(1 for term in ambiguous_terms if term in full_text.lower())
        if ambiguous_count > 0:
            score -= ambiguous_count * 10
            feedback_parts.append(f"Contains {ambiguous_count} ambiguous term(s)")
            suggestions.append("Remove ambiguous terms and be specific")
        else:
            score += 15
            feedback_parts.append("Clear and unambiguous")
        
        # Check for technical jargon without context
        if story.text and len(story.text) > 0:
            score += 15
            feedback_parts.append("Has descriptive text")
        
        feedback = "; ".join(feedback_parts) if feedback_parts else "Generally clear"
        return QualityScore(score=min(100, max(0, score)), feedback=feedback, suggestions=suggestions)
    
    def analyze_completeness(self, story: UserStoryInput) -> QualityScore:
        """Analyze completeness of the story."""
        score = 0.0
        feedback_parts = []
        suggestions = []
        
        # Check each component
        if story.summary and len(story.summary.strip()) > 0:
            score += 25
            feedback_parts.append("Has title")
        else:
            suggestions.append("Add a clear title/summary")
        
        if story.text and len(story.text.strip()) > 0:
            score += 25
            feedback_parts.append("Has description")
        else:
            suggestions.append("Add a detailed description")
        
        if story.acceptanceCriteria and len(story.acceptanceCriteria.strip()) > 0:
            score += 30
            feedback_parts.append("Has acceptance criteria")
        else:
            suggestions.append("Add acceptance criteria")
        
        if story.projectName and len(story.projectName.strip()) > 0:
            score += 10
            feedback_parts.append("Has project context")
        
        if story.priority and len(story.priority.strip()) > 0:
            score += 10
            feedback_parts.append("Has priority")
        
        feedback = "; ".join(feedback_parts) if feedback_parts else "Missing key components"
        return QualityScore(score=min(100, max(0, score)), feedback=feedback, suggestions=suggestions)
    
    def identify_strengths_weaknesses(self, story: UserStoryInput, scores: dict) -> tuple:
        """Identify overall strengths and weaknesses."""
        strengths = []
        weaknesses = []
        
        # Check scores
        if scores['title'] >= 70:
            strengths.append("Well-written title")
        elif scores['title'] < 50:
            weaknesses.append("Title needs improvement")
        
        if scores['description'] >= 70:
            strengths.append("Clear and comprehensive description")
        elif scores['description'] < 50:
            weaknesses.append("Description lacks detail or structure")
        
        if scores['acceptance_criteria'] >= 70:
            strengths.append("Well-defined acceptance criteria")
        elif scores['acceptance_criteria'] < 50:
            weaknesses.append("Acceptance criteria need more detail")
        
        if scores['clarity'] >= 80:
            strengths.append("Unambiguous and clear language")
        elif scores['clarity'] < 60:
            weaknesses.append("Contains ambiguous or vague language")
        
        if scores['completeness'] >= 80:
            strengths.append("Complete story with all key components")
        elif scores['completeness'] < 60:
            weaknesses.append("Missing important story components")
        
        return strengths, weaknesses
    
    def refine_story(self, story: UserStoryInput, analysis: StoryQualityAnalysis) -> RefinedStory:
        """Generate a refined version of the story based on analysis."""
        improvements = []
        
        # Refine title
        refined_summary = story.summary
        if analysis.title_quality.score < 70:
            # Capitalize properly
            refined_summary = refined_summary.strip()
            if refined_summary and not refined_summary[0].isupper():
                refined_summary = refined_summary[0].upper() + refined_summary[1:]
            
            # Add action word if missing
            action_words = ['create', 'view', 'update', 'delete', 'manage', 'add', 'remove']
            if not any(word in refined_summary.lower() for word in action_words):
                if story.text and 'want to' in story.text.lower():
                    # Try to extract action from description
                    pass
            
            if refined_summary != story.summary:
                improvements.append("Improved title capitalization and clarity")
        
        # Refine description
        refined_text = story.text or ""
        if analysis.description_quality.score < 70:
            if not refined_text:
                # Generate basic template
                refined_text = f"As a user, I want to {refined_summary.lower()}, so that I can achieve my goals."
                improvements.append("Added standard user story format")
            elif not any(re.search(pattern, refined_text.lower()) for pattern in self.user_story_patterns):
                # Add user story format
                if not refined_text.lower().startswith('as a'):
                    refined_text = f"As a user, I want to {refined_text.lower()}"
                    improvements.append("Applied user story template format")
            
            # Add benefit if missing
            if 'so that' not in refined_text.lower() and 'in order to' not in refined_text.lower():
                refined_text += ", so that the desired outcome can be achieved"
                improvements.append("Added business value statement")
        
        # Refine acceptance criteria
        refined_criteria = story.acceptanceCriteria or ""
        if analysis.acceptance_criteria_quality.score < 70:
            if not refined_criteria:
                refined_criteria = f"""Given the user is on the {refined_summary.lower()} page
When the user performs the required action
Then the system should respond appropriately
And the result should be visible to the user"""
                improvements.append("Added template acceptance criteria with Given-When-Then format")
            else:
                # Ensure proper formatting
                if '\n' not in refined_criteria and ';' in refined_criteria:
                    refined_criteria = '\n'.join(c.strip() for c in refined_criteria.split(';') if c.strip())
                    improvements.append("Formatted acceptance criteria with line breaks")
                
                # Add Given-When-Then if missing
                if 'given' not in refined_criteria.lower() or 'when' not in refined_criteria.lower():
                    improvements.append("Consider reformatting criteria with Given-When-Then structure")
        
        # Generate refinement notes
        notes_parts = []
        if analysis.overall_score < 50:
            notes_parts.append("Significant improvements recommended for quality.")
        elif analysis.overall_score < 70:
            notes_parts.append("Moderate improvements suggested for better clarity.")
        else:
            notes_parts.append("Minor refinements to enhance the story.")
        
        if improvements:
            notes_parts.append(f"Applied {len(improvements)} improvement(s).")
        
        refinement_notes = " ".join(notes_parts)
        
        return RefinedStory(
            original_summary=story.summary,
            refined_summary=refined_summary,
            original_text=story.text,
            refined_text=refined_text,
            original_acceptance_criteria=story.acceptanceCriteria,
            refined_acceptance_criteria=refined_criteria,
            improvements_made=improvements,
            refinement_notes=refinement_notes
        )
    
    def analyze_story(self, story: UserStoryInput) -> QualityAnalysisResponse:
        """Perform complete quality analysis and refinement."""
        logger.info(f"Analyzing story quality: {story.summary}")
        
        # Analyze each aspect
        title_quality = self.analyze_title_quality(story.summary)
        description_quality = self.analyze_description_quality(story.text or "")
        acceptance_quality = self.analyze_acceptance_criteria_quality(story.acceptanceCriteria or "")
        clarity = self.analyze_clarity(story)
        completeness = self.analyze_completeness(story)
        
        # Calculate overall score (weighted average)
        overall_score = (
            title_quality.score * 0.15 +
            description_quality.score * 0.25 +
            acceptance_quality.score * 0.30 +
            clarity.score * 0.15 +
            completeness.score * 0.15
        )
        
        # Get strengths and weaknesses
        scores = {
            'title': title_quality.score,
            'description': description_quality.score,
            'acceptance_criteria': acceptance_quality.score,
            'clarity': clarity.score,
            'completeness': completeness.score
        }
        strengths, weaknesses = self.identify_strengths_weaknesses(story, scores)
        
        # Create analysis
        analysis = StoryQualityAnalysis(
            overall_score=round(overall_score, 1),
            title_quality=title_quality,
            description_quality=description_quality,
            acceptance_criteria_quality=acceptance_quality,
            clarity_score=clarity,
            completeness_score=completeness,
            strengths=strengths,
            weaknesses=weaknesses
        )
        
        # Generate refined story
        refined_story = self.refine_story(story, analysis)
        
        logger.info(f"Analysis complete. Overall score: {overall_score:.1f}/100")
        
        return QualityAnalysisResponse(
            analysis=analysis,
            refined_story=refined_story
        )


# Global instance
quality_service = StoryQualityService()
