from openai import AsyncOpenAI
import json

class OpenAIService:
    def __init__(self, api_key: str, base_url: str = None):
        if base_url:
            self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)
        else:
            self.client = AsyncOpenAI(api_key=api_key)
        self.model = "gpt-4o-mini"
    
    async def get_casual_response(self, user_message: str) -> str:
        """
        Friendly response when the user writes outside a scenario
        """
        prompt = """You are a friendly coaching assistant. The user messaged you but hasn't started working yet.

Your task: respond naturally and casually suggest starting work via the /start command.

IMPORTANT:
- Don't say "I'm a bot", "I'm AI", "I'm a program"
- Respond like a real person
- Be friendly
- Gently guide the user towards /start
- Use emojis sparingly (1-2 max)

Example of a good response:
"Hi! Nice to meet you 😊 To get started, use the /start command - we'll pick an area to work on together!"

Example of a bad response:
"I'm a bot. Use /start." ❌"""

        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": user_message}
        ]
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=200,
            temperature=0.8
        )
        
        return response.choices[0].message.content
    
    async def get_adaptive_response(self, system_prompt: str, history: list, 
                                   user_message: str, next_question: str) -> str:
        """
        Gets an adaptive response that moves to the next question
        
        Args:
            system_prompt: the scenario's system prompt
            history: message history
            user_message: the user's latest message
            next_question: the next question to ask
        """
        # Extend the system prompt with instructions
        enhanced_prompt = f"""{system_prompt}

CURRENT TASK:
The user just answered a question. Your task:
1. Briefly react to their answer (1-2 sentences) - show empathy and interest
2. If the answer is shallow, ask them to go deeper INSTEAD of moving to the next question
3. If the answer is complete, move to the next question

NEXT QUESTION: {next_question}

Response format:
[Reaction to the answer]

[Next question]"""
        
        messages = [{"role": "system", "content": enhanced_prompt}]
        messages.extend(history[-4:])  # last 2 message pairs
        messages.append({"role": "user", "content": user_message})
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=800,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    async def get_final_analysis(self, system_prompt: str, all_answers: str) -> str:
        """
        Generates a final analysis based on all the answers
        
        Args:
            system_prompt: the scenario's system prompt
            all_answers: all the user's answers, formatted
        """
        analysis_prompt = f"""{system_prompt}

TASK: Create a final in-depth analysis based on all of the user's answers.

Analysis structure:
1. INTRODUCTION (2-3 paragraphs)
   - General impression of the user's personality/situation
   - Key patterns you noticed

2. ANALYSIS OF BLOCKS (3-4 paragraphs)
   - Self-deceptions and illusions
   - Fears and insecurities
   - Hidden traumas or limiting beliefs
   - What's holding them back

3. STRENGTHS (2-3 paragraphs)
   - Talents and abilities they underestimate
   - Unique qualities
   - Growth areas and opportunities

4. INSPIRING GUIDANCE (2-3 paragraphs)
   - Belief in their potential
   - Concrete steps for action
   - Emotional support

Use metaphors, be a wise mentor. Write from the heart.

{all_answers}"""
        
        messages = [
            {"role": "system", "content": analysis_prompt},
            {"role": "user", "content": "Create a deep analysis based on my answers"}
        ]
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=3000,
            temperature=0.8
        )
        
        return response.choices[0].message.content
