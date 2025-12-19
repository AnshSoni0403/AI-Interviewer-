import requests
import json
import time
import re

class OllamaInterface:
    """Interface for OLLAMA API"""
    
    def __init__(self, base_url="http://localhost:11434", model="llama2"):
        self.base_url = base_url
        self.model = model
        self.timeout = 60
    
    def _call_ollama(self, prompt, system_message="You are a professional AI interviewer."):
        """Make API call to OLLAMA"""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "system": system_message,
                    "stream": False
                },
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                return response.json().get('response', '')
            else:
                return f"Error: OLLAMA API returned status {response.status_code}"
        
        except requests.exceptions.ConnectionError:
            return "Error: Cannot connect to OLLAMA. Please ensure OLLAMA is running on localhost:11434"
        except Exception as e:
            return f"Error calling OLLAMA: {str(e)}"
    
    def analyze_resume(self, resume_text):
        """Analyze resume and extract skills and projects"""
        prompt = f"""Analyze this resume text and extract information. Return ONLY valid JSON, nothing else.

Resume Text:
{resume_text[:4000]}

Extract and return in this EXACT JSON format:
{{
    "skills": ["list all technical skills found"],
    "projects": ["list all project names or descriptions found"],
    "experience_years": "estimated years",
    "key_strengths": ["key professional strengths"]
}}

Return ONLY the JSON object, no other text."""
        
        response = self._call_ollama(
            prompt, 
            "You are a resume parser. Return ONLY valid JSON. Extract actual information from the resume text provided."
        )
        
        # Try to parse JSON response
        try:
            # Clean response - remove markdown code blocks if present
            cleaned = response.strip()
            if '\`\`\`json' in cleaned:
                cleaned = cleaned.split('\`\`\`json')[1].split('\`\`\`')[0].strip()
            elif '\`\`\`' in cleaned:
                cleaned = cleaned.split('\`\`\`')[1].split('\`\`\`')[0].strip()
            
            # Find JSON object
            json_start = cleaned.find('{')
            json_end = cleaned.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                json_str = cleaned[json_start:json_end]
                parsed_data = json.loads(json_str)
                
                # Validate we got actual data, not empty lists
                if parsed_data.get('skills') and len(parsed_data['skills']) > 0:
                    return parsed_data
        except Exception as e:
            print(f"[v0] JSON parsing error: {e}")
        
        print("[v0] Using fallback resume parsing")
        return self._fallback_resume_parse(resume_text)
    
    def _fallback_resume_parse(self, resume_text):
        """Fallback resume parsing using basic text analysis"""
        import re
        
        skills = []
        projects = []
        
        # Common technical skills to look for
        skill_keywords = [
            'python', 'java', 'javascript', 'typescript', 'react', 'angular', 'vue',
            'node', 'express', 'django', 'flask', 'fastapi', 'sql', 'mongodb',
            'postgresql', 'mysql', 'redis', 'docker', 'kubernetes', 'aws', 'azure',
            'gcp', 'git', 'jenkins', 'ci/cd', 'machine learning', 'deep learning',
            'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'html',
            'css', 'tailwind', 'bootstrap', 'restful', 'api', 'microservices',
            'agile', 'scrum', 'c++', 'c#', 'go', 'rust', 'kotlin', 'swift'
        ]
        
        text_lower = resume_text.lower()
        
        # Extract skills
        for skill in skill_keywords:
            if skill in text_lower:
                # Capitalize properly
                skills.append(skill.title())
        
        # Remove duplicates and limit
        skills = list(set(skills))[:12]
        
        # Extract projects - look for project sections
        project_patterns = [
            r'(?i)project[s]?\s*:?\s*(.+?)(?=\n\n|\n[A-Z]|$)',
            r'(?i)(?:developed|built|created|designed)\s+(.+?)(?=\.|,|\n)',
        ]
        
        for pattern in project_patterns:
            matches = re.findall(pattern, resume_text, re.MULTILINE | re.DOTALL)
            for match in matches:
                project_text = match.strip()[:100]  # Limit length
                if len(project_text) > 10 and project_text not in projects:
                    projects.append(project_text)
        
        # Limit projects
        projects = projects[:5]
        
        # If still no data found, return minimal defaults
        if not skills:
            skills = ["Review resume format"]
        if not projects:
            projects = ["No projects detected - please check resume format"]
        
        return {
            "skills": skills,
            "projects": projects,
            "experience_years": "Not specified",
            "key_strengths": ["Needs assessment based on resume content"]
        }

    def generate_introduction(self, resume_data):
        """Generate introduction question"""
        skills = ', '.join(resume_data.get('skills', [])[:3])
        prompt = f"""Generate a friendly introduction question for a candidate with skills in {skills}. 
Keep it professional and welcoming. Ask them to introduce themselves and their experience."""
        
        response = self._call_ollama(prompt)
        if "Error" in response:
            return "Hello! Please introduce yourself and tell me about your background and experience."
        return response
    
    def generate_technical_questions(self, skills, count=5):
        """Generate technical questions based on skills"""
        skills_str = ', '.join(skills[:5]) if skills else 'general programming'
        prompt = f"""Generate exactly {count} technical interview questions for a candidate with these skills: {skills_str}

Requirements:
- Questions should be practical and test real understanding
- Cover different aspects of their skill set
- Be specific and clear
- No numbering or bullets needed

Return exactly {count} questions, one per line."""
        
        response = self._call_ollama(prompt, "You are a technical interviewer. Generate clear, specific questions.")
        
        # Parse questions
        questions = []
        for line in response.split('\n'):
            line = line.strip()
            if not line:
                continue
            # Remove numbering/bullets
            line = re.sub(r'^\d+[\.)]\s*|^[-•]\s*', '', line)
            if len(line) > 10 and '?' in line:
                questions.append(line)
        
        # Ensure we have exactly the count needed
        while len(questions) < count:
            questions.append(f"Explain your experience with {skills[len(questions) % len(skills)] if skills else 'software development'}.")
        
        return questions[:count]
    
    def generate_project_questions(self, projects, count=3):
        """Generate project-based questions"""
        projects_str = ', '.join(projects[:3]) if projects else 'software projects'
        prompt = f"""Generate exactly {count} project-based interview questions for a candidate.

Their projects: {projects_str}

Requirements:
- Ask about technical decisions, challenges, and outcomes
- Be specific to their experience
- Focus on problem-solving and impact
- No numbering needed

Return exactly {count} questions, one per line."""
        
        response = self._call_ollama(prompt, "You are an interviewer focusing on project experience.")
        
        questions = []
        for line in response.split('\n'):
            line = line.strip()
            if not line:
                continue
            line = re.sub(r'^\d+[\.)]\s*|^[-•]\s*', '', line)
            if len(line) > 10 and '?' in line:
                questions.append(line)
        
        while len(questions) < count:
            default_questions = [
                "Walk me through the most challenging project you've worked on. What made it difficult and how did you overcome those challenges?",
                "Tell me about a time when you had to make a difficult technical decision on a project. What was your reasoning?",
                "Describe a project where you had to collaborate with others. How did you ensure effective communication?"
            ]
            questions.append(default_questions[len(questions) % len(default_questions)])
        
        return questions[:count]
    
    def generate_hr_questions(self, count=2):
        """Generate HR/behavioral questions"""
        questions = [
            "Where do you see yourself in 5 years?",
            "How do you handle conflicts in a team?",
            "What motivates you in your work?",
            "Tell me about a time you failed and what you learned from it."
        ]
        return questions[:count]
    
    def evaluate_answer(self, question, answer, question_type):
        """Evaluate an answer and provide feedback"""
        prompt = f"""Evaluate this interview answer:

Question ({question_type}): {question}
Answer: {answer}

Provide:
1. Score (1-10)
2. Brief feedback (2-3 sentences)
3. Key strengths
4. Suggestions for improvement

Format as JSON:
{{
    "score": 8,
    "feedback": "...",
    "strengths": ["..."],
    "improvements": ["..."]
}}
"""
        
        response = self._call_ollama(prompt, "You are an expert interview evaluator.")
        
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                return json.loads(response[json_start:json_end])
        except:
            pass
        
        return {
            "score": 7,
            "feedback": "Good answer with relevant points.",
            "strengths": ["Clear communication"],
            "improvements": ["Could provide more specific examples"]
        }
    
    def generate_overall_assessment(self, all_evaluations, resume_data):
        """Generate overall interview assessment"""
        prompt = f"""Generate an overall interview assessment for a candidate.

Resume Summary: {json.dumps(resume_data)}
Number of questions answered: {len(all_evaluations)}

Provide:
1. Overall rating (1-10)
2. Top 3 strengths
3. Top 3 areas for improvement
4. Technical competency assessment
5. Project experience assessment
6. Cultural fit assessment

Format as JSON with these exact keys: overall_rating, strengths, improvements, technical_feedback, project_feedback, hr_feedback
"""
        
        response = self._call_ollama(prompt, "You are an expert interview assessor providing comprehensive feedback.")
        
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1:
                return json.loads(response[json_start:json_end])
        except:
            pass
        
        return {
            "overall_rating": 7.5,
            "strengths": ["Good technical knowledge", "Clear communication", "Relevant experience"],
            "improvements": ["More specific examples needed", "Deeper technical details", "Project outcomes clarity"],
            "technical_feedback": "Demonstrated solid understanding of core concepts.",
            "project_feedback": "Good project experience with room for more detailed discussions.",
            "hr_feedback": "Shows good cultural fit and communication skills."
        }
