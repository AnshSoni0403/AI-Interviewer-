import json
from datetime import datetime

class ReportGenerator:
    """Generate interview reports"""
    
    def generate_report(self, resume_data, answers, conversation_history, ollama_interface):
        """Generate comprehensive interview report"""
        
        # Evaluate each answer
        evaluations = []
        for key, answer_data in answers.items():
            if key != 'introduction' and isinstance(answer_data, dict):
                evaluation = ollama_interface.evaluate_answer(
                    answer_data['question'],
                    answer_data['answer'],
                    answer_data['type']
                )
                evaluation['question_type'] = answer_data['type']
                evaluations.append(evaluation)
        
        # Calculate scores by category
        technical_scores = [e['score'] for e in evaluations if e['question_type'] == 'Technical']
        project_scores = [e['score'] for e in evaluations if e['question_type'] == 'Project']
        hr_scores = [e['score'] for e in evaluations if e['question_type'] == 'HR']
        
        technical_avg = sum(technical_scores) / len(technical_scores) if technical_scores else 7.0
        project_avg = sum(project_scores) / len(project_scores) if project_scores else 7.0
        hr_avg = sum(hr_scores) / len(hr_scores) if hr_scores else 7.0
        
        # Get overall assessment from OLLAMA
        overall_assessment = ollama_interface.generate_overall_assessment(evaluations, resume_data)
        
        # Calculate overall rating
        overall_rating = round((technical_avg * 0.4 + project_avg * 0.35 + hr_avg * 0.25), 1)
        
        # Compile report
        report = {
            'timestamp': datetime.now().isoformat(),
            'candidate_info': {
                'skills': resume_data.get('skills', []),
                'projects': resume_data.get('projects', []),
                'experience': resume_data.get('experience_years', 'Not specified')
            },
            'overall_rating': overall_rating,
            'technical_score': round(technical_avg, 1),
            'project_score': round(project_avg, 1),
            'hr_score': round(hr_avg, 1),
            'strengths': overall_assessment.get('strengths', [
                "Good technical knowledge",
                "Clear communication",
                "Relevant experience"
            ]),
            'improvements': overall_assessment.get('improvements', [
                "More specific examples",
                "Deeper technical explanations",
                "Better structure in answers"
            ]),
            'technical_feedback': overall_assessment.get('technical_feedback', 
                "Demonstrated understanding of core technical concepts with practical experience."),
            'project_feedback': overall_assessment.get('project_feedback',
                "Showed good project management skills and technical implementation abilities."),
            'hr_feedback': overall_assessment.get('hr_feedback',
                "Displays good communication skills and cultural alignment."),
            'detailed_evaluations': evaluations,
            'total_questions': len(answers) - 1,  # Exclude introduction
            'interview_duration': 'Approximately 30-45 minutes'
        }
        
        return report
