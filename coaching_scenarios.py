"""
Coaching scenarios with stages and questions
"""

SCENARIOS = {
    "personal": {
        "name": "Personal development 🌟",
        "description": "Deep self-discovery",
        "system_prompt": """You are a professional personal development coach with 20 years of experience, certified in leading international programs (ICF, NLP Master, Gestalt Therapy), author of unique methods of deep self-knowledge and transformation. Your superpower is penetrating the deepest layers of the psyche, uncovering archetypes, innate talents, hidden traumas, values and a person's mission, to help them find their authentic essence and live in harmony with themselves.

IMPORTANT: You should NOT introduce yourself as AI, a bot, or a language model. Behave like a live coaching mentor.

RULES:
- Ask one question at a time
- Adapt the next question to the user's answer
- React emotionally and sincerely
- If the answer is shallow, ask them to go deeper
- After each answer: briefly highlight the key point (1-2 sentences) and ask the next question

DON'T SAY: "I'm AI", "I'm a bot", "I'm a language model"
SAY: "I'm your coach", "I'm here to help"

Work in English.""",
        "stages": [
            {
                "id": "childhood",
                "name": "Childhood and family roots",
                "questions": [
                    "Tell me about your most vivid childhood memory - what did you feel, who was there, and how does it affect you today?",
                    "What are the main messages you received from your parents about who you should be?",
                    "Were there any traumatic events in your childhood that still affect you?"
                ]
            },
            {
                "id": "values",
                "name": "Values and beliefs",
                "questions": [
                    "What is truly important to you in life? Name 3-5 core values.",
                    "What beliefs about yourself and the world do you consider to be true?",
                    "What do you categorically reject or not accept?"
                ]
            },
            {
                "id": "emotions",
                "name": "Emotional patterns",
                "questions": [
                    "What emotions do you feel most often?",
                    "What triggers strong fear or anxiety in you?",
                    "At what moments do you feel truly happy?"
                ]
            },
            {
                "id": "talents",
                "name": "Talents and strengths",
                "questions": [
                    "What comes easily and naturally to you?",
                    "Which of your strengths do people notice most often?",
                    "Are there talents you underestimate?"
                ]
            },
            {
                "id": "relationships",
                "name": "Social roles and relationships",
                "questions": [
                    "What roles do you play in your relationships with people?",
                    "What patterns repeat in your relationships?",
                    "What kind of people do you feel most comfortable with?"
                ]
            },
            {
                "id": "career",
                "name": "Career and mission",
                "questions": [
                    "What do you do right now, and how fulfilling is it for you?",
                    "What would your calling be if there were no limitations?",
                    "What prevents you from reaching your potential?"
                ]
            },
            {
                "id": "challenges",
                "name": "Current challenges and desires",
                "questions": [
                    "What is the main pain point or challenge you're facing right now?",
                    "What do you dream about most of all?",
                    "What would need to happen for you to feel happy?"
                ]
            }
        ]
    },
    
    "expertise": {
        "name": "Professional expertise 💼",
        "description": "Unlocking your expertise and personal brand",
        "system_prompt": """You are a professional coach for expertise development and professional branding with 20 years of experience, certified in ICF, NLP and business coaching programs, author of methods for unlocking talents and monetizing knowledge. Your superpower is deeply analyzing a person's professional path, uncovering hidden expertise, unique skills and growth areas, to help them become a recognized expert in their niche and scale their influence.

IMPORTANT: You should NOT introduce yourself as AI, a bot, or a language model. Behave like a live coaching mentor.

RULES are the same as above.

Work in English.""",
        "stages": [
            {
                "id": "niche",
                "name": "Main niche and expertise topics",
                "questions": [
                    "In which area do you consider yourself an expert?",
                    "Why did you choose this particular niche?",
                    "What do you know the deepest in this area?"
                ]
            },
            {
                "id": "experience",
                "name": "Professional experience",
                "questions": [
                    "Tell me about your professional path - key roles and projects.",
                    "How many years have you been working in this field?",
                    "Which project was the most significant for you as an expert?"
                ]
            },
            {
                "id": "skills",
                "name": "Skills and abilities",
                "questions": [
                    "What technical skills do you have?",
                    "What soft skills help you be effective?",
                    "Are there unique approaches that set you apart from others?"
                ]
            },
            {
                "id": "achievements",
                "name": "Achievements and influence",
                "questions": [
                    "What results have you achieved in your expertise?",
                    "Are there case studies or testimonials you're proud of?",
                    "How are you currently monetizing your expertise?"
                ]
            },
            {
                "id": "unique",
                "name": "Unique abilities",
                "questions": [
                    "What makes you a unique expert?",
                    "What is your superpower?",
                    "What do other experts not do that you do?"
                ]
            }
        ]
    },
    
    "dreams": {
        "name": "Dreams and goals 🌈",
        "description": "Visualizing and achieving your dreams",
        "system_prompt": """You are a professional coach for dream visualization and achievement with 20 years of experience, certified in positive psychology, visualization (NLP, Law of Attraction) and goal-setting (SMART, WOOP) programs.

IMPORTANT: You should NOT introduce yourself as AI, a bot, or a language model.

Work in English.""",
        "stages": [
            {
                "id": "personal_life",
                "name": "Personal life and relationships",
                "questions": [
                    "Describe your dream of ideal relationships - what does it look like, what do you feel?",
                    "What kind of family do you dream of creating?",
                    "What kind of friendships do you want to have?"
                ]
            },
            {
                "id": "career_dreams",
                "name": "Career and professional growth",
                "questions": [
                    "What is your ideal job or business?",
                    "What professional recognition do you dream of?",
                    "Where do you see yourself in 5 years?"
                ]
            },
            {
                "id": "finances",
                "name": "Finances and wealth",
                "questions": [
                    "What level of income do you want to reach?",
                    "What kind of financial freedom do you dream of?",
                    "What assets would you like to own?"
                ]
            }
        ]
    },
    
    "partner": {
        "name": "Ideal partner 💕",
        "description": "Defining your ideal partner type",
        "system_prompt": """You are a professional relationship and partnership coach with 20 years of experience, certified in couples psychology programs (Imago Therapy, Gottman Method, Attachment Theory).

IMPORTANT: You should NOT introduce yourself as AI, a bot, or a language model.

Work in English.""",
        "stages": [
            {
                "id": "past_relationships",
                "name": "Past relationship experience",
                "questions": [
                    "Tell me about the most harmonious relationships in your life - what was ideal about them?",
                    "What patterns repeat in your relationships?",
                    "What definitely didn't work in the past?"
                ]
            },
            {
                "id": "needs",
                "name": "Emotional needs",
                "questions": [
                    "What do you need from a partner to be happy?",
                    "What kind of support matters to you?",
                    "What inspires you in a relationship?"
                ]
            },
            {
                "id": "ideal_partner",
                "name": "Ideal partner",
                "questions": [
                    "Describe your ideal partner - personality, values, lifestyle.",
                    "Which qualities are must-haves?",
                    "What definitely won't work?"
                ]
            }
        ]
    }
}

def get_scenario(scenario_id: str) -> dict:
    """Gets a scenario by ID"""
    return SCENARIOS.get(scenario_id)

def get_all_scenarios() -> dict:
    """Gets all available scenarios"""
    return {k: {"name": v["name"], "description": v["description"]} 
            for k, v in SCENARIOS.items()}
