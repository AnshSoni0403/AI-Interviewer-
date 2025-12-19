class InterviewManager:
    """Manage interview flow and questions"""
    
    def __init__(self):
        self.questions = {
            'technical': [],
            'project': [],
            'hr': []
        }
    
    def generate_questions(self, resume_data, ollama_interface):
        """Generate all interview questions"""
        skills = resume_data.get('skills', [])
        projects = resume_data.get('projects', [])
        
        # Generate technical questions (5)
        self.questions['technical'] = ollama_interface.generate_technical_questions(skills, count=5)
        
        # Generate project questions (3)
        self.questions['project'] = ollama_interface.generate_project_questions(projects, count=3)
        
        # Generate HR questions (2)
        self.questions['hr'] = ollama_interface.generate_hr_questions(count=2)
        
        return self.questions
    
    def get_all_questions(self):
        """Get all questions as a flat list"""
        all_q = []
        for q_type, questions in self.questions.items():
            for q in questions:
                all_q.append({'type': q_type, 'question': q})
        return all_q
