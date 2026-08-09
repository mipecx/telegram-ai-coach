from aiogram import Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from openai_service import OpenAIService
from coaching_scenarios import get_scenario, get_all_scenarios, SCENARIOS

def register_handlers(dp: Dispatcher, db, openai_api_key: str):
    openai_service = OpenAIService(openai_api_key)
    
    @dp.message(Command("start"))
    async def cmd_start(message: types.Message):
        user_id = message.from_user.id
        username = message.from_user.username or message.from_user.first_name
        
        db.add_user(user_id, username)
        
        await message.answer(
            "Hello! 👋 I'm your personal coach.\n\n"
            "Choose an area we should work on 👇",
            reply_markup=get_scenarios_keyboard()
        )
    
    @dp.callback_query(F.data.startswith("scenario_"))
    async def handle_scenario_selection(callback: CallbackQuery):
        """Handle scenario selection"""
        user_id = callback.from_user.id
        scenario_id = callback.data.replace("scenario_", "")
        
        scenario = get_scenario(scenario_id)
        if not scenario:
            await callback.answer("Scenario selection error")
            return
        
        # Set the scenario
        db.set_scenario(user_id, scenario_id)
        db.clear_history(user_id)
        
        # Create the start button
        start_button = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="▶️ Start the survey", callback_data="start_survey")]
        ])
        
        await callback.message.edit_text(
            f"<b>Great! Let's get started:</b> {scenario['name']}\n\n"
            f"<i>{scenario['description']}</i>\n\n"
            "I'll be asking you questions. Answer them thoroughly and honestly.\n\n"
            "Press the button below when you're ready to start! 👇",
            parse_mode="HTML",
            reply_markup=start_button
        )
        await callback.answer()
    
    @dp.callback_query(F.data == "start_survey")
    async def handle_start_survey(callback: CallbackQuery):
        """Start the survey"""
        user_id = callback.from_user.id
        progress = db.get_progress(user_id)
        scenario_id = progress['scenario']
        scenario = get_scenario(scenario_id)
        
        first_stage = scenario['stages'][0]
        first_question = first_stage['questions'][0]
        
        db.add_message(user_id, "assistant", first_question)
        
        await callback.message.edit_text(
            f"<b>📝 {first_stage['name']}</b>\n\n{first_question}",
            parse_mode="HTML"
        )
        await callback.answer()
    
    @dp.message(Command("status"))
    async def cmd_status(message: types.Message):
        """Show current progress"""
        user_id = message.from_user.id
        progress = db.get_progress(user_id)
        
        if not progress.get('scenario'):
            await message.answer("You don't have an active scenario. Use /start")
            return
        
        scenario = get_scenario(progress['scenario'])
        current_stage_idx = progress.get('stage', 0)
        current_question_idx = progress.get('question', 0)
        
        if current_stage_idx < len(scenario['stages']):
            stage = scenario['stages'][current_stage_idx]
            total_questions = len(stage['questions'])
            
            status_text = (
                f"📊 <b>Your progress:</b>\n\n"
                f"<b>Scenario:</b> {scenario['name']}\n"
                f"<b>Stage:</b> {stage['name']}\n"
                f"<b>Question:</b> {current_question_idx + 1}/{total_questions}\n"
                f"<b>Total stages:</b> {current_stage_idx + 1}/{len(scenario['stages'])}"
            )
        else:
            status_text = "✅ You've completed all the stages! Use /result to get your analysis."
        
        await message.answer(status_text, parse_mode="HTML")
    
    @dp.message(Command("result"))
    async def cmd_result(message: types.Message):
        """Get the final analysis"""
        user_id = message.from_user.id
        progress = db.get_progress(user_id)
        
        if progress.get('state') != 'COMPLETED':
            await message.answer(
                "You haven't completed the scenario yet 😊\n\n"
                "Keep answering the questions, we're almost there!"
            )
            return
        
        await message.answer("⏳ Preparing your final analysis... This may take a minute ☕")
        
        try:
            # Get all the answers
            scenario_id = progress.get('scenario')
            all_answers = db.get_scenario_answers(user_id, scenario_id)
            
            # Build the data for analysis
            analysis_data = format_answers_for_analysis(all_answers)
            
            # Get the final analysis from the AI
            scenario = get_scenario(scenario_id)
            analysis = await openai_service.get_final_analysis(
                scenario['system_prompt'],
                analysis_data
            )
            
            # Format for Telegram HTML
            formatted_analysis = format_for_telegram(analysis)
            
            # Send the result in parts (Telegram limit is 4096 characters)
            await send_long_message(message, formatted_analysis, parse_mode="HTML")
            
            # Offer to start over
            await message.answer(
                "✨ <b>I hope that was helpful!</b>\n\n"
                "Want to work on another area? Use /start",
                parse_mode="HTML"
            )
            
        except Exception as e:
            await message.answer(f"An error occurred while generating the analysis 😔\n\n{str(e)}")
            print(f"Analysis error: {e}")
    
    @dp.message(Command("export"))
    async def cmd_export(message: types.Message):
        """Export data to JSON"""
        user_id = message.from_user.id
        scenario_id = db.get_current_scenario(user_id)
        
        if not scenario_id:
            await message.answer("No data to export")
            return
        
        json_data = db.export_to_json(user_id, scenario_id)
        
        # Send as a file
        file = types.BufferedInputFile(
            json_data.encode('utf-8'),
            filename=f"coaching_{scenario_id}_{user_id}.json"
        )
        await message.answer_document(file, caption="📄 Your answers in JSON format")
    
    @dp.message(Command("reset"))
    async def cmd_reset(message: types.Message):
        """Restart the scenario"""
        user_id = message.from_user.id
        db.set_user_state(user_id, 'IDLE')
        db.clear_history(user_id)
        
        await message.answer(
            "Let's start over! 🔄\n\nChoose a scenario 👇",
            reply_markup=get_scenarios_keyboard()
        )
    
    @dp.message(F.text)
    async def handle_message(message: types.Message):
        """Main message handler"""
        user_id = message.from_user.id
        user_message = message.text
        
        progress = db.get_progress(user_id)
        state = progress.get('state')
        
        # If the user hasn't chosen a scenario - smart AI response
        if state == 'IDLE' or not progress.get('scenario'):
            try:
                # Get a natural response from the AI
                casual_response = await openai_service.get_casual_response(user_message)
                await message.answer(casual_response, parse_mode="HTML")
            except:
                await message.answer(
                    "Hello! 👋 Let's start by choosing an area.\n\n"
                    "Use the /start command to pick what we'll work on!"
                )
            return
        
        # Validate the answer
        validation_result = validate_answer(user_message)
        if not validation_result['valid']:
            await message.answer(
                f"⚠️ {validation_result['message']}\n\n"
                "Please answer more thoroughly and to the point 🙏",
                parse_mode="HTML"
            )
            return
        
        await message.bot.send_chat_action(message.chat.id, "typing")
        
        scenario_id = progress['scenario']
        scenario = get_scenario(scenario_id)
        current_stage_idx = progress['stage']
        current_question_idx = progress['question']
        
        # Check if the scenario has ended
        if current_stage_idx >= len(scenario['stages']):
            db.complete_scenario(user_id)
            await message.answer(
                "🎉 <b>Congratulations! You've answered all the questions!</b>\n\n"
                "Use the /result command to get your final analysis ✨",
                parse_mode="HTML"
            )
            return
        
        current_stage = scenario['stages'][current_stage_idx]
        stage_questions = current_stage['questions']
        
        # Save the user's answer to the CURRENT question
        if current_question_idx < len(stage_questions):
            current_question = stage_questions[current_question_idx]
            db.save_answer(user_id, current_stage['id'], current_question, user_message)
            db.add_message(user_id, "user", user_message)
        
        try:
            # Get the history context
            history = db.get_history(user_id, limit=5)
            
            # Move to the next question
            db.move_to_next_question(user_id)
            next_question_idx = db.get_progress(user_id)['question']
            
            if next_question_idx < len(stage_questions):
                # There are more questions in this stage
                next_question = stage_questions[next_question_idx]
                
                # Get an adaptive AI response (reaction + next question)
                response = await openai_service.get_adaptive_response(
                    system_prompt=scenario['system_prompt'],
                    history=history,
                    user_message=user_message,
                    next_question=next_question
                )
                
                db.add_message(user_id, "assistant", response)
                await message.answer(response, parse_mode="HTML")
                
            else:
                # Stage completed, move to the next one
                db.move_to_next_stage(user_id)
                new_stage_idx = db.get_progress(user_id)['stage']
                
                if new_stage_idx < len(scenario['stages']):
                    # There is a next stage
                    next_stage = scenario['stages'][new_stage_idx]
                    first_question = next_stage['questions'][0]
                    
                    transition = (
                        f"✅ <b>Great job!</b> Moving on to the next stage.\n\n"
                        f"<b>📝 {next_stage['name']}</b>\n\n{first_question}"
                    )
                    db.add_message(user_id, "assistant", transition)
                    await message.answer(transition, parse_mode="HTML")
                else:
                    # All stages completed
                    db.complete_scenario(user_id)
                    await message.answer(
                        "🎉 <b>Amazing! You've answered all the questions!</b>\n\n"
                        "Now use /result to get your full analysis ✨",
                        parse_mode="HTML"
                    )
        
        except Exception as e:
            await message.answer("Something went wrong 😔 Try again.")
            print(f"Error: {e}")

# === Helper functions ===

def get_scenarios_keyboard() -> InlineKeyboardMarkup:
    """Scenario selection keyboard"""
    scenarios = get_all_scenarios()
    buttons = []
    
    for scenario_id, info in scenarios.items():
        buttons.append([
            InlineKeyboardButton(
                text=info['name'],
                callback_data=f"scenario_{scenario_id}"
            )
        ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Main menu"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 New scenario", callback_data="new_scenario")],
        [InlineKeyboardButton(text="📊 My progress", callback_data="show_status")]
    ])

def format_answers_for_analysis(answers_data: dict) -> str:
    """Formats the answers for analysis"""
    text = "USER ANSWERS:\n\n"
    
    for stage_id, stage_data in answers_data.get('stages', {}).items():
        text += f"=== {stage_id.upper()} ===\n\n"
        for qa in stage_data.get('answers', []):
            text += f"Question: {qa['question']}\n"
            text += f"Answer: {qa['answer']}\n\n"
    
    return text

def validate_answer(text: str) -> dict:
    """
    Validates the user's answer
    
    Returns:
        dict: {'valid': bool, 'message': str}
    """
    # Minimum answer length
    if len(text.strip()) < 10:
        return {
            'valid': False,
            'message': 'Your answer is too short. Tell me more!'
        }
    
    # Check for profanity and inappropriate content
    bad_words = ['fuck', 'shit', 'bitch', 'cunt', 'dick', 'asshole', 'motherfucker', 'bastard']
    text_lower = text.lower()
    if any(word in text_lower for word in bad_words):
        return {
            'valid': False,
            'message': 'Please use respectful language in your answers.'
        }
    
    # Check for spam or nonsense
    unique_words = set(text.split())
    if len(text.split()) > 5 and len(unique_words) / len(text.split()) < 0.3:
        return {
            'valid': False,
            'message': 'Looks like repetitive text. Write a meaningful answer.'
        }
    
    # Check for one-word answers
    one_word_answers = ['yes', 'no', 'idk', "i don't know", 'nothing', 'fine', 'ok', 'okay']
    if text_lower.strip() in one_word_answers:
        return {
            'valid': False,
            'message': 'Too short! Expand your answer and tell me more.'
        }
    
    return {'valid': True, 'message': ''}

def format_for_telegram(text: str) -> str:
    """
    Formats text for Telegram HTML
    Replaces markdown with HTML tags
    """
    # Remove markdown headings and replace with bold text
    import re
    
    # Headings ### -> <b>text</b>
    text = re.sub(r'###\s+(.+?)(\n|$)', r'<b>\1</b>\n\n', text)
    text = re.sub(r'##\s+(.+?)(\n|$)', r'<b>\1</b>\n\n', text)
    text = re.sub(r'#\s+(.+?)(\n|$)', r'<b>\1</b>\n\n', text)
    
    # Bold text **text** -> <b>text</b>
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    
    # Italic *text* -> <i>text</i>
    text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
    
    # Remove markdown lists and make them simple
    text = re.sub(r'^\s*[-*]\s+', '• ', text, flags=re.MULTILINE)
    
    # Numbered lists
    text = re.sub(r'^\s*\d+\.\s+', '• ', text, flags=re.MULTILINE)
    
    return text

async def send_long_message(message: types.Message, text: str, chunk_size: int = 4000, parse_mode: str = None):
    """Sends a long message in parts"""
    for i in range(0, len(text), chunk_size):
        chunk = text[i:i + chunk_size]
        await message.answer(chunk, parse_mode=parse_mode)
