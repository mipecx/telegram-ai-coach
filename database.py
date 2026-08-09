from typing import List, Dict, Optional
import json
from datetime import datetime

class Database:
    """
    Database for storing users, their progress and answers
    """
    
    def __init__(self):
        # User storage
        self.users = {}
        # Chat history storage
        self.chat_history = {}
        # Scenario answers storage
        self.scenario_data = {}
    
    def add_user(self, user_id: int, username: str):
        """Adds a user"""
        if user_id not in self.users:
            self.users[user_id] = {
                'username': username,
                'created_at': datetime.now().isoformat(),
                'current_scenario': None,  # current scenario
                'current_stage': None,     # current stage
                'current_question': 0,     # current question number
                'state': 'IDLE'            # IDLE, SCENARIO_SELECTION, IN_PROGRESS, COMPLETED
            }
            self.chat_history[user_id] = []
            self.scenario_data[user_id] = {}
            print(f"✅ New user: {username} (ID: {user_id})")
    
    # === Scenario management ===
    
    def set_scenario(self, user_id: int, scenario_id: str):
        """Sets the current scenario"""
        if user_id in self.users:
            self.users[user_id]['current_scenario'] = scenario_id
            self.users[user_id]['current_stage'] = 0
            self.users[user_id]['current_question'] = 0
            self.users[user_id]['state'] = 'IN_PROGRESS'
            
            # Initialize the answer storage for the scenario
            if scenario_id not in self.scenario_data[user_id]:
                self.scenario_data[user_id][scenario_id] = {
                    'started_at': datetime.now().isoformat(),
                    'stages': {}
                }
    
    def get_current_scenario(self, user_id: int) -> Optional[str]:
        """Gets the ID of the current scenario"""
        if user_id in self.users:
            return self.users[user_id].get('current_scenario')
        return None
    
    def get_progress(self, user_id: int) -> dict:
        """Gets the user's progress"""
        if user_id in self.users:
            return {
                'scenario': self.users[user_id].get('current_scenario'),
                'stage': self.users[user_id].get('current_stage'),
                'question': self.users[user_id].get('current_question'),
                'state': self.users[user_id].get('state')
            }
        return {}
    
    def move_to_next_question(self, user_id: int) -> bool:
        """Moves to the next question. Returns True if there are more questions"""
        if user_id in self.users:
            self.users[user_id]['current_question'] += 1
            return True
        return False
    
    def move_to_next_stage(self, user_id: int):
        """Moves to the next stage"""
        if user_id in self.users:
            self.users[user_id]['current_stage'] += 1
            self.users[user_id]['current_question'] = 0
    
    def complete_scenario(self, user_id: int):
        """Completes the current scenario"""
        if user_id in self.users:
            scenario_id = self.users[user_id]['current_scenario']
            if scenario_id and scenario_id in self.scenario_data[user_id]:
                self.scenario_data[user_id][scenario_id]['completed_at'] = datetime.now().isoformat()
            
            self.users[user_id]['state'] = 'COMPLETED'
    
    # === Saving answers ===
    
    def save_answer(self, user_id: int, stage_id: str, question_text: str, answer: str):
        """Saves the user's answer to a question"""
        scenario_id = self.get_current_scenario(user_id)
        if not scenario_id:
            return
        
        if user_id not in self.scenario_data:
            self.scenario_data[user_id] = {}
        
        if scenario_id not in self.scenario_data[user_id]:
            self.scenario_data[user_id][scenario_id] = {'stages': {}}
        
        if stage_id not in self.scenario_data[user_id][scenario_id]['stages']:
            self.scenario_data[user_id][scenario_id]['stages'][stage_id] = {
                'answers': []
            }
        
        self.scenario_data[user_id][scenario_id]['stages'][stage_id]['answers'].append({
            'question': question_text,
            'answer': answer,
            'timestamp': datetime.now().isoformat()
        })
    
    def get_scenario_answers(self, user_id: int, scenario_id: str = None) -> dict:
        """Gets all the user's answers for a scenario"""
        if scenario_id is None:
            scenario_id = self.get_current_scenario(user_id)
        
        if user_id in self.scenario_data and scenario_id in self.scenario_data[user_id]:
            return self.scenario_data[user_id][scenario_id]
        return {}
    
    def get_all_user_data(self, user_id: int) -> dict:
        """Gets all the user's data"""
        return {
            'user_info': self.users.get(user_id, {}),
            'scenarios': self.scenario_data.get(user_id, {})
        }
    
    # === Data export ===
    
    def export_to_json(self, user_id: int, scenario_id: str = None) -> str:
        """Exports data to JSON"""
        data = self.get_scenario_answers(user_id, scenario_id)
        return json.dumps(data, ensure_ascii=False, indent=2)
    
    # === State management ===
    
    def set_user_state(self, user_id: int, state: str):
        """Sets the user's state"""
        if user_id in self.users:
            self.users[user_id]['state'] = state
    
    def get_user_state(self, user_id: int) -> str:
        """Gets the user's state"""
        if user_id in self.users:
            return self.users[user_id]['state']
        return 'IDLE'
    
    # === Message history ===
    
    def add_message(self, user_id: int, role: str, content: str):
        """Adds a message to the history"""
        if user_id not in self.chat_history:
            self.chat_history[user_id] = []
        
        self.chat_history[user_id].append({
            "role": role,
            "content": content
        })
    
    def get_history(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Gets the chat history"""
        if user_id not in self.chat_history:
            return []
        return self.chat_history[user_id][-limit * 2:]
    
    def clear_history(self, user_id: int):
        """Clears the chat history"""
        if user_id in self.chat_history:
            self.chat_history[user_id] = []
